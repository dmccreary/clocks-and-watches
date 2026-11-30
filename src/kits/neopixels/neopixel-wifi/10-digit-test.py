# Lab 10: Digit Test
# Checks that every digit draws every number correctly.
#
#   1. Count 0-9 on all three full digits at once
#   2. Light the leading "1" (hour tens) and the colon
#   3. Show a few test times: 1:23, 10:45, 12:00, 8:88 with every segment on
#
# Watch the display. A digit that shows a strange shape for one number
# (a "2" that looks backwards, say) means the segments inside that digit
# are in a different order than digits.py expects -- run lab 11 to find
# which segment is where.

NAME = "10-digit-test.py"
VERSION = "1.0"
print("{} v{}".format(NAME, VERSION))

import time
import digits

display = digits.Display(color=(0, 20, 20))
display.clear()

print("Step 1: count 0-9 on every digit")
for n in range(10):
    print("  showing", n)
    for start in digits.DIGIT_STARTS:
        display.set_digit(start, n)
    display.write()
    time.sleep(0.8)
display.clear()

print("Step 2: hour tens '1' and the colon")
display.set_hour_tens(True)
display.write()
time.sleep(1)
display.set_hour_tens(False)
for _ in range(4):
    display.set_colon(True)
    display.write()
    time.sleep(0.4)
    display.set_colon(False)
    display.write()
    time.sleep(0.4)

print("Step 3: test times")
for hour, minute in ((1, 23), (10, 45), (12, 0), (23, 59)):
    print("  {:2d}:{:02d} shows as {}:{:02d}".format(hour, minute, hour % 12 or 12, minute))
    display.show_time(hour, minute)
    time.sleep(1.5)

print("  all segments on (18:88)")
display.set_hour_tens(True)
for start in digits.DIGIT_STARTS:
    display.set_digit(start, 8)
display.set_colon(True)
display.write()
time.sleep(2)
display.clear()

print("Done. Did every number look right on every digit?")
