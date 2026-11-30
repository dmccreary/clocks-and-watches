# Lab 14: RTC Temperature (DS3231 only)
# The DS3231 has a thermometer inside: it measures its own temperature
# every 64 seconds to correct its crystal, which runs a little fast or
# slow when it is warm or cold. This lab shows that temperature on the
# clock in degrees Fahrenheit, and prints it in C and F.
#
# A DS1307 module has no thermometer, so this lab shows a meaningless
# number on one. Lab 17 tells you which chip you have.
#
# Breathe on the RTC module and watch the number rise (it can take up
# to a minute to change). Press Stop to end.

NAME = "14-rtc-temperature.py"
VERSION = "1.0"
print("{} v{}".format(NAME, VERSION))

import time
import ext_rtc
import digits

rtc = ext_rtc.ExternalRTC()
if not rtc.present():
    print("FAIL -- no RTC found. Run lab 02.")
    raise SystemExit

display = digits.Display(color=(20, 8, 0))
display.clear()

while True:
    c = rtc.temperature()
    f = c * 9 / 5 + 32
    print("{:.2f} C  {:.1f} F".format(c, f))
    display.show_number(round(f))
    time.sleep(5)
