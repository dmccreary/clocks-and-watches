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
# This is a template: look for "ADD YOUR OWN" below for places to add
# features, such as remote control over WiFi.

NAME = "20-main-template.py"
VERSION = "1.0"
print("{} v{}".format(NAME, VERSION))

import time
import config
import digits
import ext_rtc
import wifi_time

SYNCING_COLON = (0, 0, 30)
FAILED_COLON = (30, 0, 0)
RETRY_MINUTES = 15            # after a failed sync, try again this soon
NIGHTLY_SYNC = (3, 1)         # (hour, minute) of the nightly sync

display = digits.Display()
display.clear()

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


def sync():
    """Set the RTC and the Pico's clock from the internet."""
    global last_sync_ok, last_sync_ticks
    display.set_colon(True, SYNCING_COLON)
    display.write()

    last_sync_ticks = time.ticks_ms()
    last_sync_ok = False
    wlan = wifi_time.connect(verbose=False)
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
sync()

# ---- main loop ------------------------------------------------------------
# ticks_ms() wraps around after about 12 days; ticks_diff() handles that,
# so the "minutes since last sync" stays right forever.
last_second = -1
while True:
    t = now()
    if t[5] != last_second:
        last_second = t[5]
        display.colon_color = config.COLON_COLOR if last_sync_ok else FAILED_COLON
        display.show_time(t[3], t[4], colon=(t[5] % 2 == 0))

        if t[5] == 0:
            print(ext_rtc.format_time(t))

        # ADD YOUR OWN once-a-second features here, for example:
        #   - change DIGIT_COLOR at night to dim the clock
        #   - chime on the hour

        if sync_due(t):
            sync()

    # ADD YOUR OWN fast-polling features here, for example checking for
    # commands from a web page or phone over WiFi. Keep this loop quick:
    # the display only updates when it gets back to the top.
    time.sleep_ms(50)
