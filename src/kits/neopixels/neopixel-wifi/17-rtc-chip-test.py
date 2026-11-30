# Lab 17: Which RTC Chip Is It?
# Both common RTC chips answer at I2C address 0x68, and both keep time in
# the same first seven registers, so lab 02 can't tell them apart. But
# they have different numbers of registers, and that gives them away:
#
#   DS3231   19 registers (0x00-0x12): time, two alarms, control, status,
#            an "aging" trim and a thermometer. Accurate to 2 parts per
#            million (about 1 minute a year), because it measures its own
#            temperature and corrects its crystal for it.
#   DS1307   64 registers (0x00-0x3F): time, one control register, and 56
#            bytes of spare memory. No thermometer and no correction, so
#            it typically drifts 1-5 seconds a day.
#
# When you read registers one after another, the chip moves to the next
# register by itself, and after its LAST register it wraps around to
# register 0x00. So read 70 registers in a row and look for where the
# seconds, minutes and hours come round again:
#
#   after 19 registers  -> DS3231
#   after 64 registers  -> DS1307
#
# Then the DS3231's own features are checked: is the thermometer reading
# a sensible room temperature, and do the always-zero bits read zero?
#
# This lab only READS the chip -- it never changes the time or a setting.
#
# Registers can't tell a genuine DS3231 from a fake that copies its
# registers, or from the less accurate DS3231M (2.5 times the drift).
# Lab 18 measures how accurate the chip really is.

NAME = "17-rtc-chip-test.py"
VERSION = "1.1"
print("{} v{}".format(NAME, VERSION))

import time
import config
import ext_rtc

rtc = ext_rtc.ExternalRTC()
if not rtc.present():
    print("FAIL -- no RTC at {}. Run lab 02.".format(hex(config.RTC_I2C_ADDRESS)))
    raise SystemExit
i2c, address = rtc.i2c, rtc.address


def hexes(data):
    return " ".join("{:02x}".format(b) for b in data)


# ---- 1. find where the registers wrap around ------------------------------
# If the seconds tick over in the middle of a read, the copies won't
# match; read again (a 72-byte read takes about 7 ms).
COUNT = 72              # enough to see the DS1307 wrap at 64, plus 7 + 1
period = None
for attempt in range(5):
    raw = i2c.readfrom_mem(address, 0x00, COUNT)
    for p in (19, 64):
        # The time registers (seconds, minutes, hours, day, date, month,
        # year) must repeat exactly at the wrap point.
        if raw[p:p + 7] == raw[0:7]:
            period = p
            break
    if period is not None:
        break
    time.sleep_ms(50)

print()
print("First 24 registers read in one go:")
print("  0x00: " + hexes(raw[0:8]))
print("  0x08: " + hexes(raw[8:16]))
print("  0x10: " + hexes(raw[16:24]))
if period is None:
    print("The time registers never came round again in a {}-register read.".format(COUNT))
else:
    print("The time registers came round again after {} registers.".format(period))

# ---- 2. check the chip's own features --------------------------------------
print()
if period == 19:
    control, status, aging = raw[0x0E], raw[0x0F], raw[0x10]
    temp_whole = raw[0x11] - 256 if raw[0x11] & 0x80 else raw[0x11]
    temp_c = temp_whole + (raw[0x12] >> 6) * 0.25
    aging_signed = aging - 256 if aging & 0x80 else aging

    checks = (
        ("thermometer reads a room temperature (-10 to 50 C)", -10 <= temp_c <= 50),
        ("thermometer's unused low bits are zero", raw[0x12] & 0x3F == 0),
        ("status register's unused bits are zero", status & 0x70 == 0),
        ("seconds register's top bit is zero", raw[0] & 0x80 == 0),
    )
    passed = 0
    for text, ok in checks:
        print("  {}  {}".format("ok  " if ok else "ODD ", text))
        passed += ok

    print()
    print("temperature : {:.2f} C ({:.1f} F)".format(temp_c, temp_c * 9 / 5 + 32))
    print("aging trim  : {} (0 is the factory setting; each step is about 0.1 ppm)".format(
        aging_signed))
    print("oscillator  : {}".format(
        "STOPPED at some point since it was set (OSF flag) -- check the coin cell"
        if status & 0x80 else "has run without stopping since it was set"))
    print("32 kHz out  : {}".format("on" if status & 0x08 else "off"))
    print("control reg : 0x{:02x} (0x1c is the power-up default)".format(control))
    print()
    if passed == len(checks):
        print("PASS -- this is a DS3231 (or a chip that copies it exactly).")
        print("Run lab 18 to measure whether it is as accurate as a real one.")
    else:
        print("This looks like a DS3231 from its 19 registers, but {} check(s)".format(
            len(checks) - passed))
        print("came out odd -- it may be a copy. Run lab 18 to measure its accuracy.")

elif period == 64:
    control = raw[0x07]
    halted = raw[0] & 0x80
    print("  {}  control register's unused bits are zero".format(
        "ok  " if control & 0x6C == 0 else "ODD "))
    print("  {}  clock is running (clock-halt bit clear)".format(
        "ok  " if not halted else "ODD "))
    print("  no thermometer (lab 14 shows a meaningless number on this chip)")
    print()
    print("PASS -- this is a DS1307. It works, but expect it to drift a few")
    print("seconds a day; the clock's daily internet sync corrects that.")
    print("Run lab 18 to measure exactly how much.")

    # The Pico can't measure the RTC's supply voltage, so this is a
    # warning to check by hand, not a test result.
    print()
    print("CHECK THE POWER WIRE: a DS1307 needs 5V on its VCC pin (4.5 to 5.5V).")
    print("  On the Pico's 3.3V pin it is running outside its rating. Worse, a")
    print("  DS1307 switches to its coin cell -- and stops answering on I2C --")
    print("  whenever VCC is below 1.25 x the cell's voltage. A good CR2032")
    print("  (3.0V) makes that 3.75V, so on 3.3V a DS1307 with a good cell")
    print("  should NOT answer at all. If yours answers on 3.3V, its cell is")
    print("  probably weak (below about 2.6V) and may not keep the time while")
    print("  the clock is unplugged. Test it: unplug for a few minutes, then")
    print("  run lab 15 -- or measure the cell with a multimeter.")
    print("  The fix: a DS3231 module (it runs on 2.3 to 5.5V and needs no")
    print("  code changes), or power the DS1307 from 5V and move its I2C")
    print("  pull-up resistors to 3.3V -- the Pico's pins can't take 5V.")

else:
    print("FAIL -- this chip wraps at neither 19 (DS3231) nor 64 (DS1307)")
    print("registers. It may be a different RTC (a PCF8523 or DS3232, say) --")
    print("look at the markings on the chip with a magnifying glass.")
