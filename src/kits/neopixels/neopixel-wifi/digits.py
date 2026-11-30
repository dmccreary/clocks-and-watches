# digits.py -- draw numbers on the NeoPixel seven-segment clock.
#
# The display is one strip of 74 NeoPixels folded into the shape of a
# clock face "1 8 : 8 8". The strip starts at the RIGHT end, so pixel 0 is
# in the minutes ones digit:
#
#   pixels 65-73  hour tens   -- only ever shows "1" (9 pixels, 10/11/12)
#   pixels 44-64  hour ones   -- a full digit
#   pixels 42-43  colon       -- two dots
#   pixels 21-41  minute tens -- a full digit
#   pixels  0-20  minute ones -- a full digit
#
# Each full digit is 7 segments of 3 pixels, always in this order:
#
#        aaa             a: top           (+0,  +1,  +2)
#       f   b            b: top right     (+3,  +4,  +5)
#       f   b            c: bottom right  (+6,  +7,  +8)
#        ggg             d: bottom        (+9,  +10, +11)
#       e   c            e: bottom left   (+12, +13, +14)
#       e   c            f: upper left    (+15, +16, +17)
#        ddd             g: middle        (+18, +19, +20)
#
# This layout comes from the original kit in ../seven-segment-clock.

from machine import Pin
from neopixel import NeoPixel
import config

OFF = (0, 0, 0)
PIXELS_PER_SEGMENT = 3
SEGMENT_NAMES = "abcdefg"

# Which segments are lit for each digit, in the order a, b, c, d, e, f, g.
DIGITS = {
    #    a  b  c  d  e  f  g
    0: (1, 1, 1, 1, 1, 1, 0),  # all but middle
    1: (0, 1, 1, 0, 0, 0, 0),  # right side only
    2: (1, 1, 0, 1, 1, 0, 1),  # all but bottom right and upper left
    3: (1, 1, 1, 1, 0, 0, 1),  # all but left side
    4: (0, 1, 1, 0, 0, 1, 1),  # both right, upper left, and middle
    5: (1, 0, 1, 1, 0, 1, 1),  # all but top right and bottom left
    6: (1, 0, 1, 1, 1, 1, 1),  # all but top right
    7: (1, 1, 1, 0, 0, 0, 0),  # top and both right segments
    8: (1, 1, 1, 1, 1, 1, 1),  # all segments
    9: (1, 1, 1, 1, 0, 1, 1),  # all but bottom left
}

# The first pixel of each full digit, numbered left to right as you look
# at the clock: position 0 = hour ones, 1 = minute tens, 2 = minute ones.
HOUR_ONES_START = 44
MINUTE_TENS_START = 21
MINUTE_ONES_START = 0
DIGIT_STARTS = (HOUR_ONES_START, MINUTE_TENS_START, MINUTE_ONES_START)
DIGIT_NAMES = ("hour ones", "minute tens", "minute ones")

COLON_PIXELS = (42, 43)
HOUR_TENS_PIXELS = tuple(range(65, 74))


def wheel(pos, level):
    """A color around the color wheel: 0 is red, 85 green, 170 blue, and
    back to red at 255. level (0-255) sets how bright it is."""
    pos %= 255
    if pos < 85:
        r, g, b = 255 - pos * 3, pos * 3, 0
    elif pos < 170:
        pos -= 85
        r, g, b = 0, 255 - pos * 3, pos * 3
    else:
        pos -= 170
        r, g, b = pos * 3, 0, 255 - pos * 3
    return (r * level // 255, g * level // 255, b * level // 255)


class Display:
    def __init__(self, color=None, colon_color=None):
        self.strip = NeoPixel(Pin(config.NEOPIXEL_PIN), config.NUMBER_PIXELS)
        self.color = config.DIGIT_COLOR if color is None else color
        self.colon_color = config.COLON_COLOR if colon_color is None else colon_color

    def clear(self, write=True):
        self.strip.fill(OFF)
        if write:
            self.strip.write()

    def write(self):
        self.strip.write()

    def set_segment(self, start_pixel, segment_index, on, color=None):
        """Light (or turn off) one segment, 0 = a ... 6 = g, of the digit
        that starts at start_pixel."""
        color = (color or self.color) if on else OFF
        first = start_pixel + segment_index * PIXELS_PER_SEGMENT
        for i in range(first, first + PIXELS_PER_SEGMENT):
            self.strip[i] = color

    def set_digit(self, start_pixel, value, color=None):
        """Draw 0-9 in the digit that starts at start_pixel. None blanks it."""
        pattern = DIGITS.get(value, (0,) * 7)
        for segment_index, on in enumerate(pattern):
            self.set_segment(start_pixel, segment_index, on, color)

    def set_colon(self, on, color=None):
        for i in COLON_PIXELS:
            self.strip[i] = (color or self.colon_color) if on else OFF

    def set_hour_tens(self, on, color=None):
        """The leading '1' of 10, 11 and 12 o'clock."""
        for i in HOUR_TENS_PIXELS:
            self.strip[i] = (color or self.color) if on else OFF

    def show_time(self, hour, minute, colon=True, color=None, write=True):
        """Show a 24-hour time (hour 0-23) as 12-hour time: 13:05 -> 1:05.
        The display has no '2' in the hour tens place, so 24-hour time
        can't be shown. Pass write=False to change the pixels without
        sending them yet (to recolor them with rainbow() first, say)."""
        hour12 = hour % 12 or 12
        self.set_hour_tens(hour12 >= 10, color)
        self.set_digit(HOUR_ONES_START, hour12 % 10, color)
        self.set_colon(colon, color)
        self.set_digit(MINUTE_TENS_START, minute // 10, color)
        self.set_digit(MINUTE_ONES_START, minute % 10, color)
        if write:
            self.strip.write()

    def rainbow(self, offset, level, skip=()):
        """Recolor every lit pixel with a rainbow that runs along the strip.
        Change offset (0-254) a little each frame to make the colors flow.
        Pixels in skip keep their color."""
        n = config.NUMBER_PIXELS
        for i in range(n):
            if i not in skip and self.strip[i] != OFF:
                self.strip[i] = wheel(i * 255 // n + offset, level)
        self.strip.write()

    def show_number(self, n, color=None):
        """Show a whole number from 0 to 1999 with no colon, right-aligned
        and without leading zeros."""
        n = max(0, min(1999, int(n)))
        self.set_colon(False)
        self.set_hour_tens(n >= 1000, color)
        self.set_digit(HOUR_ONES_START, (n // 100) % 10 if n >= 100 else None, color)
        self.set_digit(MINUTE_TENS_START, (n // 10) % 10 if n >= 10 else None, color)
        self.set_digit(MINUTE_ONES_START, n % 10, color)
        self.strip.write()
