# Lab 04: Button Test
# Checks that both buttons are wired correctly. Each button connects its
# pin to GND; the Pico's internal pull-up resistor holds the pin at 1
# until the button pulls it down to 0.
#
# Press each button. The shell prints every press and release, and pixel
# 0 lights blue for button 1 and yellow for button 2 while you hold it.
# The test PASSES once both buttons have been pressed and released.
#
# A button that reads "pressed" before you touch it is wired to the wrong
# pin, or its pin is shorted to GND. A button that never responds is not
# connected to GND, or is on a different pin than config.py says.

NAME = "04-button-test.py"
VERSION = "1.0"
print("{} v{}".format(NAME, VERSION))

import time
from machine import Pin
from neopixel import NeoPixel
import config

strip = NeoPixel(Pin(config.NEOPIXEL_PIN), config.NUMBER_PIXELS)
strip.fill((0, 0, 0))
strip.write()

buttons = (
    ("Button 1 (blue)", Pin(config.BUTTON1_PIN, Pin.IN, Pin.PULL_UP), (0, 0, 40)),
    ("Button 2 (yellow)", Pin(config.BUTTON2_PIN, Pin.IN, Pin.PULL_UP), (40, 30, 0)),
)

for (label, pin, _), number in zip(buttons, (config.BUTTON1_PIN, config.BUTTON2_PIN)):
    state = pin.value()
    print("{} on GP{} reads {} {}".format(
        label, number, state, "(not pressed)" if state else "(PRESSED or shorted to GND!)"))

print()
print("Press and release each button. Press Stop to quit early.")

last = [pin.value() for _, pin, _ in buttons]
tested = [False, False]
TIMEOUT_S = 60
start = time.ticks_ms()

while not all(tested):
    for i, (label, pin, color) in enumerate(buttons):
        value = pin.value()
        if value != last[i]:
            time.sleep_ms(20)               # debounce: let the contacts settle
            value = pin.value()
            if value != last[i]:
                last[i] = value
                if value == 0:
                    print(label, "pressed")
                    strip[0] = color
                else:
                    print(label, "released")
                    strip[0] = (0, 0, 0)
                    if not tested[i]:
                        tested[i] = True
                        print("  ", label, "OK")
                strip.write()
    if time.ticks_diff(time.ticks_ms(), start) > TIMEOUT_S * 1000:
        break
    time.sleep_ms(5)

strip[0] = (0, 0, 0)
strip.write()
print()
if all(tested):
    print("PASS -- both buttons work.")
else:
    for (label, _, _), ok in zip(buttons, tested):
        if not ok:
            print("FAIL --", label, "was never pressed and released in",
                  TIMEOUT_S, "seconds")
