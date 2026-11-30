# Lab 14: Temperature
# Shows a temperature on the clock in degrees Fahrenheit, and prints it in
# C and F. Where it comes from depends on your RTC chip -- the lab checks
# which one you have first (the same test as lab 17):
#
#   DS3231   has a thermometer inside. It measures its own temperature
#            every 64 seconds to correct its crystal, which runs a little
#            fast or slow when warm or cold. Shown in ORANGE.
#   DS1307   has no thermometer -- the same register addresses are just
#            spare memory there. So this lab uses the thermometer built
#            into the Pico's own chip instead. Shown in BLUE.
#
# The Pico's sensor measures the Pico chip itself, which runs a few
# degrees warmer than the room (more with WiFi on), so expect it to read
# high. It is also a little noisy, so the lab averages 100 readings.
#
# Breathe on the RTC module (DS3231) or the Pico (DS1307) and watch the
# number rise. Press Stop to end.

NAME = "14-rtc-temperature.py"
VERSION = "1.1"
print("{} v{}".format(NAME, VERSION))

import time
from machine import ADC
import ext_rtc
import digits

RTC_COLOR = (20, 8, 0)      # orange: the DS3231's thermometer
PICO_COLOR = (0, 8, 25)     # blue: the Pico's own thermometer

# ADC input 4 is wired inside the chip to a temperature sensor: a diode
# whose voltage drops 1.721 mV for every degree warmer, and reads 0.706 V
# at 27 C (from the RP2040 datasheet).
pico_sensor = ADC(4)


def pico_temperature():
    """The Pico chip's temperature in C, averaged over 100 readings."""
    total = 0
    for _ in range(100):
        total += pico_sensor.read_u16()
    volts = total / 100 * 3.3 / 65535
    return 27 - (volts - 0.706) / 0.001721


rtc = ext_rtc.ExternalRTC()
chip = rtc.chip_type() if rtc.present() else None

if chip == "DS3231":
    print("RTC chip: DS3231 -- showing its own thermometer, in orange.")
    read_temperature = rtc.temperature
    color = RTC_COLOR
else:
    if chip == "DS1307":
        print("RTC chip: DS1307 -- it has no thermometer.")
    elif rtc.present():
        print("RTC chip: unknown (run lab 17) -- not trusting its thermometer.")
    else:
        print("No RTC found -- that's fine for this lab.")
    print("Showing the Pico's own thermometer instead, in blue.")
    print("(The Pico chip runs a few degrees warmer than the room.)")
    read_temperature = pico_temperature
    color = PICO_COLOR

display = digits.Display(color=color)
display.clear()
print()

while True:
    c = read_temperature()
    f = c * 9 / 5 + 32
    print("{:.2f} C  {:.1f} F".format(c, f))
    display.show_number(round(f))      # shows 0 for anything below 0 F
    time.sleep(5)
