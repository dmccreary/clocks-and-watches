# Lab 18: How Accurate Is the RTC?
# Measures how fast or slow the RTC really runs, by comparing it with
# internet time every 10 minutes for an hour.
#
# RTC accuracy is measured in "ppm" -- parts per million. 1 ppm fast means
# the clock gains one second in a million seconds (11.6 days):
#
#   rating              ppm         per day     per month  what it means
#   ------------------  ----------  ----------  ---------  -------------------------
#   ds3231-accuracy     up to 3.5   0.3 s       9 s        a genuine DS3231
#   ds3231m-accuracy    3.5 to 7    0.6 s       18 s       a DS3231M, or a good copy
#   crystal-accuracy    7 to 30     0.6-2.6 s   1 minute   a DS1307, or a fake DS3231
#   poor-accuracy       over 30     over 2.6 s  minutes    a cheap or damaged crystal
#
# (A genuine DS3231 is rated 2 ppm; the extra 1.5 ppm allows for how
# precisely this lab can measure in an hour.)
#
# How it measures so precisely: the RTC only shows whole seconds, but the
# exact moment its seconds count goes up is the start of a second. The lab
# watches for that moment, and compares it with internet time, which the
# time server gives to a millionth of a second. The answer comes back over
# WiFi, which takes a few milliseconds each way; the lab asks five times
# and keeps the fastest answer, because the fastest is the most exact.
#
# Run lab 09 first so the RTC is roughly right. Leave the clock alone
# while this runs -- warming it up (in sunlight, say) changes the answer
# for an ordinary crystal, which is exactly what a DS3231 corrects for.

NAME = "18-rtc-accuracy-test.py"
VERSION = "1.1"
print("{} v{}".format(NAME, VERSION))

import time
import socket
import struct
import config
import digits
import ext_rtc
import wifi_time

MINUTES = 60              # total test length -- longer is more precise
EVERY_MINUTES = 10        # how often to measure
SAMPLES = 5               # NTP questions per measurement; keep the fastest

# NTP counts seconds from 1900; MicroPython counts from 1970 (or 2000 on
# some boards). This is the difference, the same way ntptime works it out.
NTP_DELTA = 3155673600 if time.gmtime(0)[0] == 2000 else 2208988800

# (most ppm, code, color)
RATINGS = (
    (3.5, "ds3231-accuracy", (0, 30, 0)),
    (7.0, "ds3231m-accuracy", (30, 20, 0)),
    (30.0, "crystal-accuracy", (30, 8, 0)),
    (1e9, "poor-accuracy", (30, 0, 0)),
)

rtc = ext_rtc.ExternalRTC()
if not rtc.present():
    print("FAIL -- no RTC found. Run lab 02.")
    raise SystemExit
display = digits.Display(color=(0, 0, 20))
display.clear()


def ntp_now_us(address):
    """Ask the time server once. Returns (utc_us, ticks_us, round_trip_us):
    the UTC time in microseconds at the moment ticks_us was taken, and how
    long the answer took to come back -- or None if no answer came.

    All times are kept as whole microseconds: the Pico's floating-point
    numbers have only about 7 digits, far too few for the time of day in
    microseconds (16 digits)."""
    request = bytearray(48)
    request[0] = 0x1B                    # "I'm a client, NTP version 3"
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.settimeout(2)
    try:
        sent = time.ticks_us()
        s.sendto(request, address)
        reply = s.recv(48)
        received = time.ticks_us()
    except OSError:
        return None
    finally:
        s.close()
    # Bytes 40-47: the server's clock when it sent the answer, as whole
    # seconds and a fraction counted in 1/4,294,967,296ths of a second.
    seconds, fraction = struct.unpack("!II", reply[40:48])
    round_trip = time.ticks_diff(received, sent)
    # The answer was sent about half-way through the round trip.
    utc_us = ((seconds - NTP_DELTA) * 1_000_000 + (fraction * 1_000_000 >> 32)
              + round_trip // 2)
    return utc_us, received, round_trip


def wait_for_rtc_tick():
    """Wait for the RTC's seconds to go up. Returns (rtc_time, ticks_us):
    the RTC's new time and the moment it changed -- the exact start of
    that second, by the RTC's reckoning."""
    first = i2c.readfrom_mem(addr, 0, 1)[0]
    deadline = time.ticks_add(time.ticks_ms(), 2000)
    while time.ticks_diff(deadline, time.ticks_ms()) > 0:
        if i2c.readfrom_mem(addr, 0, 1)[0] != first:
            ticks = time.ticks_us()
            return rtc.datetime(), ticks
    raise OSError("the RTC's seconds did not change for 2 seconds")


def measure(address):
    """How far ahead of true time the RTC is, in microseconds (negative =
    behind), and the round trip of the NTP answer it is based on."""
    best = None
    for _ in range(SAMPLES):
        answer = ntp_now_us(address)
        if answer is None:
            continue
        utc_us, ntp_ticks, round_trip = answer
        rtc_time, tick_ticks = wait_for_rtc_tick()
        # True UTC at the moment the RTC's second began. The two
        # moments are less than 2 seconds apart, so ticks_diff is safe.
        true_us = utc_us + time.ticks_diff(tick_ticks, ntp_ticks)
        # The RTC holds LOCAL time; turn it into UTC seconds.
        rtc_local = time.mktime((rtc_time[0], rtc_time[1], rtc_time[2],
                                 rtc_time[3], rtc_time[4], rtc_time[5], 0, 0))
        rtc_utc = rtc_local - wifi_time.utc_offset_seconds(true_us // 1_000_000)
        ahead_us = rtc_utc * 1_000_000 - true_us
        if best is None or round_trip < best[1]:
            best = (ahead_us, round_trip, true_us)
        time.sleep_ms(200)
    return best


def connect():
    wlan = wifi_time.connect(verbose=False)
    if wlan is None:
        print("FAIL -- no WiFi. Run lab 07.")
        raise SystemExit
    return wlan


def fit_ppm(points):
    """The slope of a straight line through (seconds, microseconds ahead)
    -- how many microseconds the RTC gains per second, which is ppm."""
    n = len(points)
    mean_t = sum(p[0] for p in points) / n
    mean_a = sum(p[1] for p in points) / n
    top = sum((p[0] - mean_t) * (p[1] - mean_a) for p in points)
    bottom = sum((p[0] - mean_t) ** 2 for p in points)
    return top / bottom


i2c, addr = rtc.i2c, rtc.address
wlan = connect()
address = socket.getaddrinfo(config.NTP_HOST, 123)[0][-1]
print("time server : {} ({})".format(config.NTP_HOST, address[0]))
print("test length : {} minutes, measuring every {} minutes".format(MINUTES, EVERY_MINUTES))
print()
print("  min   RTC ahead by    answer took   ppm so far")
print("  ---   ------------    -----------   ----------")

points = []             # (seconds since the first measurement, change in microseconds ahead)
round_trips = []
start_us = None
first_ahead_us = None
for step in range(MINUTES // EVERY_MINUTES + 1):
    if not wlan.isconnected():
        wlan = connect()
    result = measure(address)
    if result is None:
        print("  {:>3}   (no answer from the time server -- skipped)".format(
            step * EVERY_MINUTES))
    else:
        ahead_us, round_trip, true_us = result
        if start_us is None:
            start_us, first_ahead_us = true_us, ahead_us
        elapsed_s = (true_us - start_us) // 1_000_000
        # Store the CHANGE since the first measurement, as a whole number.
        # The fit below uses floating point, and the Pico's floats can't
        # hold a big number (an RTC hours off) to the microsecond.
        points.append((elapsed_s, ahead_us - first_ahead_us))
        round_trips.append(round_trip)
        so_far = "{:+.2f}".format(fit_ppm(points)) if len(points) > 1 else "--"
        print("  {:>3}   {:>+9.1f} ms    {:>7.1f} ms    {:>8}".format(
            elapsed_s // 60, ahead_us / 1000, round_trip / 1000, so_far))
        if step == 0 and abs(ahead_us) > 2_000_000:
            print("        (the RTC is more than 2 s off -- fine for this test, but")
            print("         run lab 09 afterwards to set it right)")

    if step < MINUTES // EVERY_MINUTES:
        # Count down the minutes on the clock while waiting.
        for minutes_left in range(EVERY_MINUTES, 0, -1):
            display.show_number(MINUTES - step * EVERY_MINUTES - (EVERY_MINUTES - minutes_left))
            time.sleep(60)

wifi_time.disconnect(wlan)

print()
if len(points) < 2 or points[-1][0] < 600:
    print("FAIL -- not enough measurements to work out the accuracy.")
    raise SystemExit

ppm = fit_ppm(points)
span_s = points[-1][0]
# How precise the answer is. Assuming the answer was sent half-way
# through the round trip is off by the same amount every time (the path
# to the server doesn't change), so it cancels out of the slope. What
# doesn't cancel is how much the round trip CHANGES from one measurement
# to the next, and how far the points scatter from the straight line.
# Allow at least 1 ms for those, then spread the error over the test.
fit_line = [(t, ppm * t) for t, _ in points]
mean_gap = sum(a - f for (_, a), (_, f) in zip(points, fit_line)) / len(points)
scatter_us = (sum((a - f - mean_gap) ** 2 for (_, a), (_, f) in zip(points, fit_line))
              / len(points)) ** 0.5
per_point_us = max((max(round_trips) - min(round_trips)) / 2, scatter_us, 1000)
uncertainty_ppm = 2 * per_point_us / span_s
for limit, code, color in RATINGS:
    if abs(ppm) <= limit:
        break

print("The RTC runs {} by {:.2f} ppm (give or take {:.1f} ppm).".format(
    "fast" if ppm > 0 else "slow", abs(ppm), uncertainty_ppm))
print("  that is {:.2f} seconds a day, {:.0f} seconds a month, {:.1f} minutes a year".format(
    abs(ppm) * 86400 / 1e6, abs(ppm) * 86400 * 30 / 1e6, abs(ppm) * 86400 * 365 / 1e6 / 60))
print("rating: {}".format(code))
if code == "ds3231-accuracy":
    print("PASS -- as accurate as a genuine DS3231.")
elif code == "ds3231m-accuracy":
    print("PASS -- good, but not quite a genuine DS3231's 2 ppm: probably a DS3231M")
    print("        or a good copy. The clock's daily sync keeps it right.")
else:
    print("This RTC drifts like an ordinary crystal: a DS1307, or a fake DS3231.")
    print("The clock still works -- the daily internet sync corrects it -- but")
    print("without WiFi it would be about {:.0f} seconds off after a month.".format(
        abs(ppm) * 86400 * 30 / 1e6))
if uncertainty_ppm > 1.5:
    print("NOTE: the WiFi answer times varied, or the test was short, so this")
    print("      is less precise than usual. Run it longer (MINUTES = 120) for")
    print("      a sharper answer.")

# Show the result on the clock: ppm x 10 (so 1.8 ppm shows as 18), in
# green, yellow, orange or red for the four ratings.
display.show_number(round(abs(ppm) * 10), color)
