# Lab 06: Strip Color Test
# Tests every pixel with every color, in three steps:
#
#   1. Fill the whole strip with red, then green, then blue, then white.
#      Every pixel should match. A pixel that is dark or the wrong color
#      in only ONE color has a bad red, green or blue LED inside it.
#   2. Walk a single pixel from 0 to 73. If the walk stops partway, the
#      pixel where it stops (or the joint just before it) has a bad data
#      connection -- every pixel after it will be dark too.
#   3. A slow rainbow across the whole strip, just for fun. Press Stop to end.
#
# The colors are kept dim on purpose: 74 pixels at full white would draw
# more than 4 amps, much more than a USB port can give.

NAME = "06-strip-color-test.py"
VERSION = "1.0"
print("{} v{}".format(NAME, VERSION))

import time
from machine import Pin
from neopixel import NeoPixel
import config

N = config.NUMBER_PIXELS
strip = NeoPixel(Pin(config.NEOPIXEL_PIN), N)

LEVEL = 30
COLORS = (("red", (LEVEL, 0, 0)), ("green", (0, LEVEL, 0)),
          ("blue", (0, 0, LEVEL)), ("white", (LEVEL, LEVEL, LEVEL)))

print("Step 1: fill the whole strip with each color")
for name, color in COLORS:
    print("  all", N, "pixels", name)
    strip.fill(color)
    strip.write()
    time.sleep(1.5)
strip.fill((0, 0, 0))
strip.write()

print("Step 2: walk one pixel from 0 to", N - 1)
for name, color in COLORS[:3]:
    print("  walking", name)
    for i in range(N):
        strip[i] = color
        strip.write()
        time.sleep(0.03)
        strip[i] = (0, 0, 0)
    strip.write()


def wheel(pos):
    """A color around the color wheel, 0-255, at the dim LEVEL."""
    pos %= 255
    if pos < 85:
        r, g, b = 255 - pos * 3, pos * 3, 0
    elif pos < 170:
        pos -= 85
        r, g, b = 0, 255 - pos * 3, pos * 3
    else:
        pos -= 170
        r, g, b = pos * 3, 0, 255 - pos * 3
    return (r * LEVEL // 255, g * LEVEL // 255, b * LEVEL // 255)


print("Step 3: rainbow. Press Stop to end.")
offset = 0
try:
    while True:
        for i in range(N):
            strip[i] = wheel(i * 255 // N + offset)
        strip.write()
        offset = (offset + 3) % 255
        time.sleep(0.02)
finally:
    strip.fill((0, 0, 0))
    strip.write()
