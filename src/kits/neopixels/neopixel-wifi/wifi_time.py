# wifi_time.py -- get the time from the internet.
#
#   1. connect to WiFi using the network in secrets.py
#   2. ask an NTP (Network Time Protocol) server for the time, in UTC
#   3. shift it to your time zone using TIMEZONE_OFFSET in config.py,
#      plus one hour during US daylight saving time if USE_US_DST is True
#
#     import wifi_time
#     wlan = wifi_time.connect()
#     local = wifi_time.get_local_time()   # a time.localtime()-style tuple
#     wifi_time.disconnect(wlan)

import time
import network
import ntptime
import config


def connect(timeout_s=15, tries=3, verbose=True):
    """Join the WiFi network in secrets.py. Returns the WLAN object, or
    None if secrets.py is missing or the network never answers."""
    try:
        import secrets
    except ImportError:
        print("No secrets.py found -- copy secrets-template.py to secrets.py")
        return None

    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if wlan.isconnected():
        return wlan

    for attempt in range(1, tries + 1):
        if verbose:
            print("Joining '{}' (try {} of {})".format(secrets.wifi_ssid, attempt, tries))
        wlan.connect(secrets.wifi_ssid, secrets.wifi_pass)
        start = time.ticks_ms()
        while not wlan.isconnected():
            # A negative status means this try has already failed.
            if wlan.status() < 0:
                break
            if time.ticks_diff(time.ticks_ms(), start) > timeout_s * 1000:
                break
            time.sleep_ms(250)

        if wlan.isconnected():
            if verbose:
                print("Connected, IP address", wlan.ifconfig()[0])
            return wlan

        if verbose:
            print("  failed, status", wlan.status())
        # Switching the radio off and on again often fixes a failed try.
        wlan.disconnect()
        wlan.active(False)
        time.sleep(1)
        wlan.active(True)
        time.sleep(1)

    wlan.active(False)
    return None


def disconnect(wlan):
    """Turn the radio off -- the clock doesn't need it between syncs."""
    if wlan is not None:
        wlan.disconnect()
        wlan.active(False)


def get_utc_seconds(tries=3):
    """Seconds since the epoch, in UTC, from the NTP server. None on failure.
    Needs a WiFi connection."""
    ntptime.host = config.NTP_HOST
    for attempt in range(tries):
        try:
            return ntptime.time()
        except OSError as error:
            print("  NTP try {} failed: {}".format(attempt + 1, error))
            time.sleep(2)
    return None


def _sunday_on_or_after(year, month, day):
    """Day of the month of the first Sunday on or after year-month-day.
    localtime()[6] is the weekday: Monday is 0, Sunday is 6."""
    weekday = time.localtime(time.mktime((year, month, day, 0, 0, 0, 0, 0)))[6]
    return day + (6 - weekday) % 7


def is_us_dst(utc_seconds):
    """True if US daylight saving time is in effect at this UTC moment.
    DST starts at 2:00 AM standard time on the second Sunday in March and
    ends at 2:00 AM daylight time on the first Sunday in November."""
    year = time.gmtime(utc_seconds)[0]
    start = time.mktime((year, 3, _sunday_on_or_after(year, 3, 8), 2, 0, 0, 0, 0))
    end = time.mktime((year, 11, _sunday_on_or_after(year, 11, 1), 2, 0, 0, 0, 0))
    # Convert both edges from local clock time to UTC.
    start -= config.TIMEZONE_OFFSET
    end -= config.TIMEZONE_OFFSET + 3600
    return start <= utc_seconds < end


def utc_offset_seconds(utc_seconds):
    """Seconds to add to UTC to get local time at this moment."""
    offset = config.TIMEZONE_OFFSET
    if config.USE_US_DST and is_us_dst(utc_seconds):
        offset += 3600
    return offset


def to_local(utc_seconds):
    """A time.localtime()-style tuple of local time:
    (year, month, day, hour, minute, second, weekday, yearday)."""
    return time.gmtime(utc_seconds + utc_offset_seconds(utc_seconds))


def get_local_time():
    """Local time from the internet, or None. Needs a WiFi connection."""
    utc = get_utc_seconds()
    if utc is None:
        return None
    return to_local(utc)
