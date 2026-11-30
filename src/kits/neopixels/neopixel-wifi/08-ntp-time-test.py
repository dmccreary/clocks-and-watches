# Lab 08: Get the Time from the Internet
# Joins WiFi, asks an NTP (Network Time Protocol) time server for the
# time, and prints it three ways:
#
#   UTC          the time at the Prime Meridian -- what NTP always sends
#   offset       TIMEZONE_OFFSET from config.py, plus 1 hour during
#                US daylight saving time if USE_US_DST is True
#   local time   UTC + offset -- what the clock will show
#
# This lab does NOT change the RTC. Lab 09 does that.

NAME = "08-ntp-time-test.py"
VERSION = "1.0"
print("{} v{}".format(NAME, VERSION))

import time
import config
import wifi_time

DAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")


def show(label, t):
    print("{:<11}: {:04d}-{:02d}-{:02d} {:02d}:{:02d}:{:02d} {}".format(
        label, t[0], t[1], t[2], t[3], t[4], t[5], DAYS[t[6]]))


wlan = wifi_time.connect()
if wlan is None:
    print("FAIL -- no WiFi. Run lab 07 to find out why.")
    raise SystemExit

print("asking     :", config.NTP_HOST)
start = time.ticks_ms()
utc = wifi_time.get_utc_seconds()
took = time.ticks_diff(time.ticks_ms(), start)
wifi_time.disconnect(wlan)

if utc is None:
    print("FAIL -- the time server did not answer. Try another NTP_HOST,")
    print("        such as time.google.com, in config.py.")
    raise SystemExit

print("answered in {} ms".format(took))
offset = wifi_time.utc_offset_seconds(utc)
dst = config.USE_US_DST and wifi_time.is_us_dst(utc)
show("UTC", time.gmtime(utc))
print("offset     : {:+.1f} hours ({}{})".format(
    offset / 3600, "standard time" if not dst else "daylight saving time",
    "" if config.USE_US_DST else ", DST off in config.py"))
local = wifi_time.to_local(utc)
show("local time", local)
print()
print("PASS -- got the time from {}. Does the local time match your watch?".format(
    config.NTP_HOST))
