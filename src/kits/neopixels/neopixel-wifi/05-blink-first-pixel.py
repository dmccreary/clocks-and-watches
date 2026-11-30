# Lab 05: Blink the First Pixel
# Blinks pixel 0 -- the first pixel on the strip, at the right end of the
# minutes ones digit -- through red, green and blue, ten times.
#
# If pixel 0 lights but shows the wrong colors (green when it should be
# red, say), your strip uses a different color order than the usual GRB.
# If it doesn't light at all, check:
#   - the strip's 5V and GND wires (the Pico's VBUS pin gives 5V from USB)
#   - that the strip's DIN (data IN, not DOUT) wire goes to GP0
#   - that config.py has NEOPIXEL_PIN = 0

NAME = "05-blink-first-pixel.py"
VERSION = "1.0"
print("{} v{}".format(NAME, VERSION))

import time
from machine import Pin
from neopixel import NeoPixel
import config

strip = NeoPixel(Pin(config.NEOPIXEL_PIN), config.NUMBER_PIXELS)
strip.fill((0, 0, 0))
strip.write()

COLORS = (("red", (50, 0, 0)), ("green", (0, 50, 0)), ("blue", (0, 0, 50)))

for count in range(1, 11):
    for name, color in COLORS:
        print("blink {:2d}: {}".format(count, name))
        strip[0] = color
        strip.write()
        time.sleep(0.3)
        strip[0] = (0, 0, 0)
        strip.write()
        time.sleep(0.2)

print("Done. Did pixel 0 blink red, green, blue in that order?")
