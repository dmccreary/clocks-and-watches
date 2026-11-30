# Lab 15: Clock from the RTC Only (no WiFi)
# Reads the time from the battery-backed RTC and shows it, with the colon
# blinking once a second. It never uses WiFi.
#
# Use it to test the RTC's coin cell:
#   1. Run lab 09 to set the RTC.
#   2. Unplug the clock for a few minutes.
#   3. Plug it back in and run this lab. The time should still be right.
#      If it shows 2000-01-01 or a time far off, replace the coin cell.

NAME = "15-rtc-clock-no-wifi.py"
VERSION = "1.0"
print("{} v{}".format(NAME, VERSION))

import time
import ext_rtc
import digits

rtc = ext_rtc.ExternalRTC()
if not rtc.present():
    print("FAIL -- no RTC found. Run lab 02.")
    raise SystemExit

t = rtc.datetime()
print("RTC time:", ext_rtc.format_time(t))
if t[0] < 2025:
    print("  The RTC has not been set -- run lab 09 first.")
if rtc.oscillator_stopped():
    print("  NOTE: the DS3231 says its clock stopped -- check the coin cell.")

display = digits.Display()
display.clear()
last_second = -1
while True:
    t = rtc.datetime()
    if t[5] != last_second:
        last_second = t[5]
        display.show_time(t[3], t[4], colon=(t[5] % 2 == 0))
        if t[5] == 0:
            print(ext_rtc.format_time(t))
    time.sleep_ms(100)
