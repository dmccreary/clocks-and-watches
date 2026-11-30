# ext_rtc.py -- read and write the battery-backed real-time clock (RTC)
# on the I2C bus.
#
# The Pico W has its own RTC, but it forgets the time whenever the power
# goes off. The external RTC module has a coin-cell battery, so it keeps
# counting while the clock is unplugged. At power-up we read it, and when
# WiFi is available we correct it from the internet.
#
# This works with both common modules at address 0x68:
#   DS3231  -- very accurate (a few seconds a month), has a thermometer
#   DS1307  -- less accurate, no thermometer
# Their first seven registers (seconds through year) are laid out the
# same way, and that is all this module needs to keep time.
#
# The chip stores every number as BCD ("binary coded decimal"): each
# decimal digit gets its own four bits, so 59 is stored as 0x59.
#
#     import ext_rtc
#     rtc = ext_rtc.ExternalRTC()
#     print(rtc.datetime())   # (year, month, day, hour, minute, second, weekday)

import time
from machine import I2C, Pin, RTC
import config

# Register addresses
REG_SECONDS = 0x00
REG_CONTROL = 0x0E      # DS3231 only
REG_STATUS = 0x0F       # DS3231 only
REG_TEMP = 0x11         # DS3231 only

DAY_NAMES = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday",
             "Saturday", "Sunday")


def bcd_to_dec(value):
    return (value >> 4) * 10 + (value & 0x0F)


def dec_to_bcd(value):
    return ((value // 10) << 4) | (value % 10)


def make_i2c():
    """The I2C bus the RTC is on, using the pins in config.py."""
    return I2C(config.RTC_I2C_BUS,
               sda=Pin(config.RTC_I2C_SDA_PIN),
               scl=Pin(config.RTC_I2C_SCL_PIN),
               freq=100_000)


class ExternalRTC:
    def __init__(self, i2c=None, address=None):
        self.i2c = i2c if i2c is not None else make_i2c()
        self.address = config.RTC_I2C_ADDRESS if address is None else address

    def present(self):
        """True if a device answers at the RTC's address."""
        return self.address in self.i2c.scan()

    def datetime(self, new_time=None):
        """Read or set the time.

        Returns (year, month, day, hour, minute, second, weekday) -- the
        same order as the first seven items of time.localtime(), with
        weekday 0 = Monday ... 6 = Sunday.

        To set the clock, pass a tuple in that same order. A time.localtime()
        tuple works too: anything after the weekday is ignored."""
        if new_time is not None:
            self._write(new_time)
            return None
        return self._read()

    def _read(self):
        raw = self.i2c.readfrom_mem(self.address, REG_SECONDS, 7)
        second = bcd_to_dec(raw[0] & 0x7F)  # bit 7 is the DS1307 "clock halt" flag
        minute = bcd_to_dec(raw[1] & 0x7F)
        hour_reg = raw[2]
        if hour_reg & 0x40:
            # The chip is in 12-hour mode (something else set it that way).
            hour = bcd_to_dec(hour_reg & 0x1F) % 12
            if hour_reg & 0x20:             # PM
                hour += 12
        else:
            hour = bcd_to_dec(hour_reg & 0x3F)
        weekday = (raw[3] & 0x07) - 1       # chip counts 1-7, we count 0-6
        if weekday < 0:
            weekday = 0
        day = bcd_to_dec(raw[4] & 0x3F)
        month = bcd_to_dec(raw[5] & 0x1F)   # bit 7 is the DS3231 century bit
        year = 2000 + bcd_to_dec(raw[6])
        return (year, month, day, hour, minute, second, weekday)

    def _write(self, t):
        year, month, day, hour, minute, second, weekday = t[:7]
        data = bytes((
            dec_to_bcd(second),             # also clears the DS1307 "clock halt" bit
            dec_to_bcd(minute),
            dec_to_bcd(hour),               # always written in 24-hour mode
            weekday + 1,
            dec_to_bcd(day),
            dec_to_bcd(month),
            dec_to_bcd(year % 100),
        ))
        self.i2c.writeto_mem(self.address, REG_SECONDS, data)
        self.clear_oscillator_stop_flag()

    # ---- which chip is it? -------------------------------------------------
    # Reading registers one after another, the chip moves to the next one
    # by itself, and after its LAST register wraps round to 0x00: after 19
    # registers on a DS3231 (0x00-0x12), after 64 on a DS1307 (0x00-0x3F).
    # So read 72 in a row and see where the time registers come round
    # again. Lab 17 explains this in more detail.

    WRAP_READ = 72          # enough to see the DS1307 wrap at 64, plus 7 + 1

    def read_wrap(self):
        """(period, raw): where the registers wrap (19, 64, or None if
        neither), and the 72 bytes read. Only reads -- changes nothing."""
        raw = b""
        for _ in range(5):
            raw = self.i2c.readfrom_mem(self.address, REG_SECONDS, self.WRAP_READ)
            for period in (19, 64):
                # The seven time registers must repeat exactly. If the
                # seconds tick over mid-read they won't, so read again.
                if raw[period:period + 7] == raw[0:7]:
                    return period, raw
            time.sleep_ms(50)
        return None, raw

    def chip_type(self):
        """'DS3231', 'DS1307', or None if it is neither."""
        return {19: "DS3231", 64: "DS1307"}.get(self.read_wrap()[0])

    # ---- DS3231-only features -------------------------------------------
    # On a DS1307, registers 0x0E-0x12 are ordinary battery-backed RAM, so
    # these read meaningless numbers there but do no harm. Check
    # chip_type() == "DS3231" before trusting them.

    def oscillator_stopped(self):
        """DS3231: True if the clock stopped at some point since it was last
        set (for example the battery went flat), so the time can't be trusted."""
        return bool(self.i2c.readfrom_mem(self.address, REG_STATUS, 1)[0] & 0x80)

    def clear_oscillator_stop_flag(self):
        status = self.i2c.readfrom_mem(self.address, REG_STATUS, 1)[0]
        self.i2c.writeto_mem(self.address, REG_STATUS, bytes((status & 0x7F,)))

    def temperature(self):
        """DS3231: the chip's temperature in degrees C, to 0.25 degree.
        The DS3231 measures it to correct its crystal for heat and cold."""
        raw = self.i2c.readfrom_mem(self.address, REG_TEMP, 2)
        whole = raw[0] - 256 if raw[0] & 0x80 else raw[0]
        return whole + (raw[1] >> 6) * 0.25

    # ---- Pico's own clock ------------------------------------------------

    def copy_to_pico(self):
        """Copy this RTC's time into the Pico's internal clock, so that
        time.localtime() gives the same time. Returns the time it copied."""
        t = self._read()
        # machine.RTC().datetime() wants (year, month, day, weekday, hour,
        # minute, second, subseconds) -- weekday moves to the 4th place.
        RTC().datetime((t[0], t[1], t[2], t[6], t[3], t[4], t[5], 0))
        return t


def format_time(t):
    """'2026-11-30 14:05:09 Monday' from a datetime() tuple."""
    return "{:04d}-{:02d}-{:02d} {:02d}:{:02d}:{:02d} {}".format(
        t[0], t[1], t[2], t[3], t[4], t[5], DAY_NAMES[t[6] % 7])
