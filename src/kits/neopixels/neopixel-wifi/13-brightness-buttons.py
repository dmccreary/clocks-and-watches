# Lab 13: Pick a Brightness and Color
# Shows 12:34 and lets you change how it looks with the buttons:
#
#   Button 1 (blue)    brighter (wraps back to dim after the brightest)
#   Button 2 (yellow)  next color
#
# Every change prints a line you can copy into config.py as DIGIT_COLOR.
# Brighter colors need more power: at level 255 all 74 pixels in white
# would draw over 4 amps. Most USB ports give only 0.5 to 1 amp.

NAME = "13-brightness-buttons.py"
VERSION = "1.0"
print("{} v{}".format(NAME, VERSION))

import time
from machine import Pin
import config
import digits

LEVELS = (2, 5, 10, 20, 40, 80)
COLORS = (("white", (1, 1, 1)), ("red", (1, 0, 0)), ("green", (0, 1, 0)),
          ("blue", (0, 0, 1)), ("cyan", (0, 1, 1)), ("purple", (1, 0, 1)),
          ("orange", (1, 0.4, 0)), ("warm white", (1, 0.7, 0.4)))

up_button = Pin(config.BUTTON1_PIN, Pin.IN, Pin.PULL_UP)
color_button = Pin(config.BUTTON2_PIN, Pin.IN, Pin.PULL_UP)
display = digits.Display()

level_index = 2
color_index = 0


def current_color():
    _, (r, g, b) = COLORS[color_index]
    level = LEVELS[level_index]
    return (int(r * level), int(g * level), int(b * level))


def redraw():
    color = current_color()
    display.color = color
    display.colon_color = color
    display.show_time(12, 34)
    # Each lit pixel draws up to about 20 mA per color at 255.
    lit = sum(1 for i in range(config.NUMBER_PIXELS) if display.strip[i] != (0, 0, 0))
    milliamps = lit * sum(color) * 20 // 255
    print("{:<11} DIGIT_COLOR = {}   about {} mA".format(
        COLORS[color_index][0], color, milliamps))


def pressed(pin):
    if pin.value() == 0:
        time.sleep_ms(20)
        if pin.value() == 0:
            while pin.value() == 0:
                time.sleep_ms(10)
            return True
    return False


redraw()
print("Button 1 = brighter, button 2 = next color. Press Stop to end.")
while True:
    if pressed(up_button):
        level_index = (level_index + 1) % len(LEVELS)
        redraw()
    if pressed(color_button):
        color_index = (color_index + 1) % len(COLORS)
        redraw()
    time.sleep_ms(10)
