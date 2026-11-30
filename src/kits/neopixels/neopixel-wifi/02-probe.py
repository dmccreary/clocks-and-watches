# Lab 02: Hardware Probe
# Checks the parts of this kit that software can check and prints a
# PASS / FAIL report to the Thonny shell:
#
#   1. Board and firmware   which board, MicroPython version, CPU speed
#   2. Kit files            is config.py (and friends) on the board?
#   3. I2C bus              which devices answer on the RTC's I2C bus
#   4. Real-time clock      is the RTC at its address, and is it ticking?
#   5. NeoPixel strip       flashes pixel 0 red, green, then blue
#
# The probe PASSES only if the RTC answers at the address in config.py
# AND its seconds advance. Nothing here changes any setting or the time,
# so it is always safe to run.

NAME = "02-probe.py"
VERSION = "1.0"
print("{} v{}".format(NAME, VERSION))

import gc
import os
import sys
import time
import machine
from machine import Pin, I2C

failures = []


def fail(message):
    failures.append(message)
    print("  FAIL:", message)


def heading(title):
    print()
    print("=" * 50)
    print(title)
    print("=" * 50)


def exists(path):
    try:
        os.stat(path)
        return True
    except OSError:
        return False


# ---------------------------------------------------------------------
heading("1. Board and firmware")
# ---------------------------------------------------------------------
print("board      :", sys.implementation._machine)
print("MicroPython:", os.uname().release)
print("CPU clock  : {} MHz".format(machine.freq() // 1_000_000))
gc.collect()
print("free RAM   : {:,} bytes".format(gc.mem_free()))
if "Pico W" not in sys.implementation._machine and "Pico 2 W" not in sys.implementation._machine:
    print("  NOTE: this does not look like a Pico W -- WiFi labs need one")

# ---------------------------------------------------------------------
heading("2. Kit files")
# ---------------------------------------------------------------------
for path, purpose in (("config.py", "pin numbers and settings"),
                      ("secrets.py", "your WiFi name and password"),
                      ("ext_rtc.py", "reads and sets the RTC"),
                      ("digits.py", "draws numbers on the strip"),
                      ("wifi_time.py", "gets the time from the internet")):
    if exists(path):
        print("  ok      {:<14} {}".format(path, purpose))
    else:
        print("  MISSING {:<14} {}".format(path, purpose))

if not exists("config.py"):
    fail("config.py is not on the board -- run upload-code.sh")
    raise SystemExit
import config

# ---------------------------------------------------------------------
heading("3. I2C bus")
# ---------------------------------------------------------------------
print("bus {}  SDA GP{}  SCL GP{}".format(
    config.RTC_I2C_BUS, config.RTC_I2C_SDA_PIN, config.RTC_I2C_SCL_PIN))
i2c = None
found = []
try:
    i2c = I2C(config.RTC_I2C_BUS, sda=Pin(config.RTC_I2C_SDA_PIN),
              scl=Pin(config.RTC_I2C_SCL_PIN), freq=100_000)
    found = i2c.scan()
    print("devices    :", [hex(a) for a in found] if found else "none")
except Exception as error:
    # A wrong bus number for these pins raises ValueError here.
    fail("could not start I2C bus {}: {}".format(config.RTC_I2C_BUS, error))

# ---------------------------------------------------------------------
heading("4. Real-time clock")
# ---------------------------------------------------------------------
rtc_ok = False
if config.RTC_I2C_ADDRESS in found:
    print("RTC address: {} -- found".format(hex(config.RTC_I2C_ADDRESS)))
    # Read the seconds register twice, 1.2 seconds apart. If the
    # crystal is running the value must change.
    def read_seconds():
        raw = i2c.readfrom_mem(config.RTC_I2C_ADDRESS, 0x00, 1)[0]
        return ((raw >> 4) & 0x07) * 10 + (raw & 0x0F), raw & 0x80
    s1, halt = read_seconds()
    time.sleep(1.2)
    s2, _ = read_seconds()
    print("seconds    : {} then {}".format(s1, s2))
    if s1 != s2:
        print("ticking    : yes")
        rtc_ok = True
    else:
        if halt:
            fail("the RTC is halted (DS1307 clock-halt bit set) -- run lab 09 to set it")
        else:
            fail("the RTC answered but its seconds did not change -- "
                 "check the crystal and the coin cell")
    if exists("ext_rtc.py"):
        import ext_rtc
        rtc = ext_rtc.ExternalRTC(i2c)
        t = rtc.datetime()
        print("RTC time   :", ext_rtc.format_time(t))
        if t[0] < 2025:
            print("  NOTE: the RTC has not been set yet -- lab 09 sets it")
else:
    fail("no device at the RTC address {} -- check VCC, GND, SDA (GP{}) "
         "and SCL (GP{})".format(hex(config.RTC_I2C_ADDRESS),
                                 config.RTC_I2C_SDA_PIN, config.RTC_I2C_SCL_PIN))
    if found:
        print("  (something else answered at {} -- is RTC_I2C_ADDRESS right?)".format(
            [hex(a) for a in found]))

# ---------------------------------------------------------------------
heading("5. NeoPixel strip")
# ---------------------------------------------------------------------
from neopixel import NeoPixel
strip = NeoPixel(Pin(config.NEOPIXEL_PIN), config.NUMBER_PIXELS)
strip.fill((0, 0, 0))
print("data pin   : GP{}, {} pixels".format(config.NEOPIXEL_PIN, config.NUMBER_PIXELS))
print("watch pixel 0 (right end of the clock): red, green, blue, three times")
for _ in range(3):
    for color in ((40, 0, 0), (0, 40, 0), (0, 0, 40)):
        strip[0] = color
        strip.write()
        time.sleep(0.3)
strip[0] = (0, 0, 0)
strip.write()
print("  (the Pico can't see the LED -- if pixel 0 stayed dark, check the")
print("   strip's 5V, GND and DIN wires, and that DIN goes to GP{})".format(
    config.NEOPIXEL_PIN))

# ---------------------------------------------------------------------
heading("Summary")
# ---------------------------------------------------------------------
if rtc_ok and not failures:
    print("PASS -- the RTC is on the I2C bus at {} and is ticking.".format(
        hex(config.RTC_I2C_ADDRESS)))
else:
    print("FAIL -- {} problem(s):".format(len(failures)))
    for message in failures:
        print("  -", message)
