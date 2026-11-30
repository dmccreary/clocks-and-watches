# Lab 11: Segment Walk
# Lights each segment of each digit one at a time, in order a to g, and
# prints which one should be lit:
#
#        aaa
#       f   b
#       f   b
#        ggg
#       e   c
#       e   c
#        ddd
#
# If the segment that lights is not the one printed, the pixels inside
# that digit were wired in a different order. Write down what you see:
# you can fix it by changing the order of the columns in DIGITS in
# digits.py.
#
# Press button 1 to go to the next segment, or wait 1.5 seconds.

NAME = "11-segment-walk.py"
VERSION = "1.0"
print("{} v{}".format(NAME, VERSION))

import time
from machine import Pin
import config
import digits

SEGMENT_DESCRIPTIONS = ("top", "top right", "bottom right", "bottom",
                        "bottom left", "upper left", "middle")

button = Pin(config.BUTTON1_PIN, Pin.IN, Pin.PULL_UP)
display = digits.Display(color=(30, 10, 0))
display.clear()


def wait_or_button(seconds):
    end = time.ticks_add(time.ticks_ms(), int(seconds * 1000))
    while time.ticks_diff(end, time.ticks_ms()) > 0:
        if button.value() == 0:
            while button.value() == 0:      # wait for release
                time.sleep_ms(10)
            return
        time.sleep_ms(10)


for name, start in zip(digits.DIGIT_NAMES, digits.DIGIT_STARTS):
    print()
    print("{} digit (pixels {}-{})".format(name, start, start + 20))
    for index, letter in enumerate(digits.SEGMENT_NAMES):
        first = start + index * digits.PIXELS_PER_SEGMENT
        print("  segment {} ({:<12}) pixels {}-{}".format(
            letter, SEGMENT_DESCRIPTIONS[index], first, first + 2))
        display.clear(write=False)
        display.set_segment(start, index, True)
        display.write()
        wait_or_button(1.5)

print()
print("hour tens '1' (pixels {}-{})".format(digits.HOUR_TENS_PIXELS[0], digits.HOUR_TENS_PIXELS[-1]))
display.clear(write=False)
display.set_hour_tens(True)
display.write()
wait_or_button(1.5)

print("colon (pixels {} and {})".format(*digits.COLON_PIXELS))
display.clear(write=False)
display.set_colon(True, (30, 10, 0))
display.write()
wait_or_button(1.5)

display.clear()
print("Done.")
