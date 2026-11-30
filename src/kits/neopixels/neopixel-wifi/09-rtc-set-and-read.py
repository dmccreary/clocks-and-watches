# Lab 09: Set the RTC and Read It Back
# Gets the local time from the internet (using TIMEZONE_OFFSET and
# USE_US_DST from config.py), stores it in the battery-backed RTC, then
# reads it back to check that it was stored correctly and is ticking.
#
#   1. Is the RTC on the I2C bus?
#   2. Get the local time from the internet
#   3. What time does the RTC hold now, and how far off is it? Then
#      write the internet's local time into the RTC
#   4. Read it back right away -- it must match to within a second
#   5. Wait 5 seconds and read again -- it must have advanced 5 seconds
#
# After this lab, unplug the clock for a minute, plug it back in and run
# lab 15. The RTC's coin cell should have kept the time.

NAME = "09-rtc-set-and-read.py"
VERSION = "1.0"
print("{} v{}".format(NAME, VERSION))

import time
import config
import ext_rtc
import wifi_time

failures = []


def seconds_of(t):
    """A datetime() tuple as seconds since the epoch, for comparing."""
    return time.mktime((t[0], t[1], t[2], t[3], t[4], t[5], 0, 0))


# ---- 1. find the RTC ---------------------------------------------------
rtc = ext_rtc.ExternalRTC()
if not rtc.present():
    print("FAIL -- no RTC at {} on I2C bus {}. Run lab 02.".format(
        hex(config.RTC_I2C_ADDRESS), config.RTC_I2C_BUS))
    raise SystemExit
print("RTC found at", hex(config.RTC_I2C_ADDRESS))

# ---- 2. get the time from the internet ------------------------------
wlan = wifi_time.connect()
if wlan is None:
    print("FAIL -- no WiFi. Run lab 07.")
    raise SystemExit
utc = wifi_time.get_utc_seconds()
got_at = time.ticks_ms()            # when the answer arrived
wifi_time.disconnect(wlan)
if utc is None:
    print("FAIL -- the time server did not answer. Run lab 08.")
    raise SystemExit


def local_now():
    """Local time right now: the NTP answer plus the seconds since it came."""
    elapsed = (time.ticks_diff(time.ticks_ms(), got_at) + 500) // 1000
    return wifi_time.to_local(utc + elapsed)


# ---- 3. what the RTC holds now, then store the internet time ------------
before = rtc.datetime()
local = local_now()
print("RTC before :", ext_rtc.format_time(before))
if rtc.oscillator_stopped():
    print("  NOTE: the DS3231 says its clock stopped at some point -- the")
    print("        time above can't be trusted (flat coin cell?)")
print("offset     : {:+.1f} hours from UTC".format(wifi_time.utc_offset_seconds(utc) / 3600))
print("internet   :", ext_rtc.format_time(local))
if before[0] >= 2025:
    drift = seconds_of(before) - seconds_of(local)
    print("the RTC was {} seconds {}".format(abs(drift), "fast" if drift > 0 else "slow"))

rtc.datetime(local)
print("stored in the RTC")

# ---- 4. read it back -------------------------------------------------------
after = rtc.datetime()
print("RTC after  :", ext_rtc.format_time(after))
diff = seconds_of(after) - seconds_of(local)
if abs(diff) <= 1:
    print("  ok: read back the time that was written")
else:
    failures.append("read back a time {} seconds different from what was written".format(diff))
if after[6] != local[6]:
    failures.append("weekday read back as {} but {} was written".format(
        ext_rtc.DAY_NAMES[after[6]], ext_rtc.DAY_NAMES[local[6]]))

# ---- 5. is it ticking? -----------------------------------------------------
print("waiting 5 seconds ...")
time.sleep(5)
later = rtc.datetime()
print("RTC +5 s   :", ext_rtc.format_time(later))
step = seconds_of(later) - seconds_of(after)
if 4 <= step <= 6:
    print("  ok: advanced {} seconds".format(step))
else:
    failures.append("advanced {} seconds in 5 seconds -- the crystal may not be running".format(step))

# Also set the Pico's own clock, so time.localtime() agrees with the RTC.
rtc.copy_to_pico()
print("Pico clock :", ext_rtc.format_time(time.localtime()))

print()
if failures:
    print("FAIL:")
    for f in failures:
        print("  -", f)
else:
    print("PASS -- the RTC stored the local time and is keeping it.")
