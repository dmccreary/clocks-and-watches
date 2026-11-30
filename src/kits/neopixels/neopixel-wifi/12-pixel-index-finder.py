# Lab 12: Pixel Index Finder
# Lights one pixel at a time and prints its number, so you can find
# where any pixel is on the clock -- handy if a strip was cut or soldered
# in a different order than the original kit.
#
#   Button 1 (blue)    next pixel     (hold to move quickly)
#   Button 2 (yellow)  previous pixel (hold to move quickly)
#
# The pixel's digit and segment (from digits.py) are printed too.

NAME = "12-pixel-index-finder.py"
VERSION = "1.0"
print("{} v{}".format(NAME, VERSION))

import time
from machine import Pin
from neopixel import NeoPixel
import config
import digits

N = config.NUMBER_PIXELS
strip = NeoPixel(Pin(config.NEOPIXEL_PIN), N)
next_button = Pin(config.BUTTON1_PIN, Pin.IN, Pin.PULL_UP)
prev_button = Pin(config.BUTTON2_PIN, Pin.IN, Pin.PULL_UP)


def describe(i):
    """Where pixel i is, according to the layout in digits.py."""
    if i in digits.HOUR_TENS_PIXELS:
        return "hour tens '1'"
    if i in digits.COLON_PIXELS:
        return "colon"
    for name, start in zip(digits.DIGIT_NAMES, digits.DIGIT_STARTS):
        if start <= i < start + 21:
            segment = (i - start) // digits.PIXELS_PER_SEGMENT
            return "{} digit, segment {}".format(name, digits.SEGMENT_NAMES[segment])
    return "past the end of the clock"


def show(i):
    strip.fill((0, 0, 0))
    strip[i] = (0, 30, 0)
    strip.write()
    print("pixel {:2d}: {}".format(i, describe(i)))


def either_held():
    return next_button.value() == 0 or prev_button.value() == 0


index = 0
show(index)
print("Button 1 = next, button 2 = previous. Press Stop to end.")
repeating = False
while True:
    step = 0
    if next_button.value() == 0:
        step = 1
    elif prev_button.value() == 0:
        step = -1
    if step:
        index = (index + step) % N
        show(index)
        if repeating:
            time.sleep_ms(120)          # held down: move every 0.12 s
        else:
            # First press: move one pixel, then wait half a second for
            # the button to be released before starting to repeat.
            held = time.ticks_ms()
            while either_held() and time.ticks_diff(time.ticks_ms(), held) < 500:
                time.sleep_ms(10)
            repeating = either_held()
    else:
        repeating = False
    time.sleep_ms(10)
