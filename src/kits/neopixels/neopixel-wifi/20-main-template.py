# Lab 20: Main Clock Template
# The complete WiFi clock. Copy it to main.py on the Pico and it starts by
# itself whenever the clock is plugged in:
#
#   1. Show the time from the battery-backed RTC straight away, so the
#      clock is right even before (or without) WiFi.
#   2. Get the time from the internet, convert it to local time with
#      TIMEZONE_OFFSET and USE_US_DST from config.py, and store it in the
#      RTC (and the Pico's own clock).
#   3. Every second: read the RTC, show the time, blink the colon.
#   4. Re-sync from the internet every SYNC_INTERVAL_HOURS, and every
#      night at 3:01 AM so the clock follows the daylight saving change
#      (which happens at 2:00 AM).
#
# The colon tells you how the last sync went:
#   blue    syncing right now
#   red     the last sync failed -- the RTC is still keeping time, but it
#           hasn't been checked against the internet
#   normal  synced
#
# At start-up, as soon as WiFi connects, the clock shows the signal
# strength in dBm (66 means -66 dBm) for 3 seconds, colored by how good it
# is (the codes come from lab 07):
#   green   excellent-signal or strong-signal
#   yellow  good-signal or medium-signal
#   red     poor-signal or no-signal (all digits red: WiFi didn't connect)
#
# Press Button 1 (blue, on the back) to turn rainbow mode on or off: the
# digits fill with a rainbow that flows along the strip. RAINBOW_LEVEL and
# RAINBOW_SPEED in config.py set its brightness and speed, and
# RAINBOW_ON_START sets whether the clock starts in rainbow mode.
#
# This is a template: look for "ADD YOUR OWN" below for places to add
# features, such as remote control over WiFi.

NAME = "20-main-template.py"
VERSION = "1.3"
print("{} v{}".format(NAME, VERSION))

import time
from machine import Pin
import config
import digits
import ext_rtc
import wifi_time

SYNCING_COLON = (0, 0, 30)
FAILED_COLON = (30, 0, 0)
RETRY_MINUTES = 15            # after a failed sync, try again this soon
NIGHTLY_SYNC = (3, 1)         # (hour, minute) of the nightly sync

# Start-up signal colors, by the signal codes in wifi_time.py
GREEN = (0, 30, 0)
YELLOW = (30, 20, 0)
RED = (30, 0, 0)
SIGNAL_COLORS = {
    "excellent-signal": GREEN, "strong-signal": GREEN,
    "good-signal": YELLOW, "medium-signal": YELLOW,
    "poor-signal": RED, "no-signal": RED,
}
SIGNAL_SHOW_SECONDS = 3

display = digits.Display()
display.clear()

rainbow_button = Pin(config.BUTTON1_PIN, Pin.IN, Pin.PULL_UP)

# ---- the RTC ------------------------------------------------------------
rtc = ext_rtc.ExternalRTC()
have_rtc = rtc.present()
if have_rtc:
    t = rtc.copy_to_pico()      # so time.localtime() agrees with the RTC
    print("RTC time:", ext_rtc.format_time(t))
else:
    # Keep going without it: the Pico's own clock works until the power
    # goes off, and WiFi sets it at every start.
    print("No RTC at {} -- using the Pico's clock only".format(
        hex(config.RTC_I2C_ADDRESS)))


def now():
    """Local time (year, month, day, hour, minute, second, weekday)."""
    if have_rtc:
        try:
            return rtc.datetime()
        except OSError:
            pass                # a loose wire -- fall back to the Pico
    return time.localtime()[:7]


# ---- syncing from the internet ------------------------------------------
last_sync_ok = False
last_sync_ticks = None        # time.ticks_ms() of the last attempt


def show_signal(wlan):
    """Show the WiFi signal strength on the clock, colored green, yellow or
    red by its rating. With no connection (wlan is None), light every
    segment red."""
    if wlan is None:
        print("signal: no-signal (WiFi did not connect)")
        display.set_hour_tens(True, RED)
        for start in digits.DIGIT_STARTS:
            display.set_digit(start, 8, RED)
        display.set_colon(True, RED)
        display.write()
    else:
        # Average three readings -- a single one jumps around.
        readings = []
        for _ in range(3):
            readings.append(wlan.status("rssi"))
            time.sleep_ms(200)
        rssi = round(sum(readings) / len(readings))
        code = wifi_time.signal_rating(rssi)[0]
        print("signal: {} dBm {} {}".format(rssi, wifi_time.signal_bars(rssi), code))
        display.show_number(abs(rssi), SIGNAL_COLORS[code])
    time.sleep(SIGNAL_SHOW_SECONDS)


def sync(startup=False):
    """Set the RTC and the Pico's clock from the internet. At start-up,
    also show how strong the WiFi signal is."""
    global last_sync_ok, last_sync_ticks
    display.set_colon(True, SYNCING_COLON)
    display.write()

    last_sync_ticks = time.ticks_ms()
    last_sync_ok = False
    wlan = wifi_time.connect(verbose=False)
    if startup:
        show_signal(wlan)
    if wlan is None:
        print("sync: no WiFi")
        return
    utc = wifi_time.get_utc_seconds()
    wifi_time.disconnect(wlan)
    if utc is None:
        print("sync: no answer from", config.NTP_HOST)
        return

    local = wifi_time.to_local(utc)
    if have_rtc:
        old = now()
        rtc.datetime(local)
        rtc.copy_to_pico()
        drift = time.mktime(old[:6] + (0, 0)) - time.mktime(local[:6] + (0, 0))
        print("sync: RTC was {} s {}".format(abs(drift), "fast" if drift > 0 else "slow"))
    else:
        time_tuple = (local[0], local[1], local[2], local[6], local[3], local[4], local[5], 0)
        from machine import RTC
        RTC().datetime(time_tuple)
    last_sync_ok = True
    print("sync: set to", ext_rtc.format_time(local))


def sync_due(t):
    if last_sync_ticks is None:
        return True
    minutes = time.ticks_diff(time.ticks_ms(), last_sync_ticks) // 60_000
    if not last_sync_ok:
        return minutes >= RETRY_MINUTES
    if (t[3], t[4]) == NIGHTLY_SYNC and minutes > 2:
        return True
    return minutes >= config.SYNC_INTERVAL_HOURS * 60


# Show the RTC's time before the (slow) first sync.
t = now()
display.show_time(t[3], t[4])
sync(startup=True)

# ---- rainbow mode --------------------------------------------------------
rainbow_mode = config.RAINBOW_ON_START
rainbow_offset = 0
button_was_down = False


def rainbow_button_pressed():
    """True once each time Button 1 goes down (not again until it is
    released), so holding it doesn't flip the mode back and forth."""
    global button_was_down
    down = rainbow_button.value() == 0
    if down and not button_was_down:
        time.sleep_ms(20)               # debounce: let the contacts settle
        down = rainbow_button.value() == 0
    pressed = down and not button_was_down
    button_was_down = down
    return pressed


def draw(t):
    """Show time t in the plain colors, or in the flowing rainbow."""
    global rainbow_offset
    colon_on = t[5] % 2 == 0
    display.colon_color = config.COLON_COLOR if last_sync_ok else FAILED_COLON
    if not rainbow_mode:
        display.show_time(t[3], t[4], colon=colon_on)
        return
    display.show_time(t[3], t[4], colon=colon_on, write=False)
    # A red "sync failed" colon stays red so you can still see it.
    skip = () if last_sync_ok else digits.COLON_PIXELS
    display.rainbow(rainbow_offset, config.RAINBOW_LEVEL, skip)
    rainbow_offset = (rainbow_offset + config.RAINBOW_SPEED) % 255


# ---- main loop ------------------------------------------------------------
# ticks_ms() wraps around after about 12 days; ticks_diff() handles that,
# so the "minutes since last sync" stays right forever.
last_second = -1
while True:
    if rainbow_button_pressed():
        rainbow_mode = not rainbow_mode
        print("rainbow mode", "on" if rainbow_mode else "off")
        last_second = -1                # redraw right away

    t = now()
    new_second = t[5] != last_second
    # Plain mode only redraws once a second; the rainbow redraws every
    # pass through the loop so its colors keep flowing.
    if new_second or rainbow_mode:
        draw(t)

    if new_second:
        last_second = t[5]
        if t[5] == 0:
            print(ext_rtc.format_time(t))

        # ADD YOUR OWN once-a-second features here, for example:
        #   - change DIGIT_COLOR at night to dim the clock
        #   - chime on the hour
        #   - use Button 2 (config.BUTTON2_PIN) for a mode of your own

        if sync_due(t):
            sync()

    # ADD YOUR OWN fast-polling features here, for example checking for
    # commands from a web page or phone over WiFi. Keep this loop quick:
    # the display only updates when it gets back to the top.
    time.sleep_ms(20 if rainbow_mode else 50)
