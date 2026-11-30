# Configuration file for the NeoPixel WiFi kit
# Upgraded the processor to the Raspberry Pi Pico W, which has built-in WiFi capabilities.
# This allows for wireless control of the NeoPixel LEDs.
# The display is the same as ../seven-segment-clock in the original kit,
# but now it can be controlled remotely via WiFi
#
# Every lab imports this file. Lab 03 (03-config-file-test.py) checks that
# every setting below is present and has a sensible value.

NUMBER_PIXELS = 74
NEOPIXEL_PIN = 0  # GPIO pin for NeoPixel data

# Real Time Clock configuration
RTC_I2C_ADDRESS = 0x68  # I2C address for the RTC module
RTC_I2C_SDA_PIN = 2    # GPIO pin for I2C SDA
RTC_I2C_SCL_PIN = 3    # GPIO pin for I2C SCL
RTC_I2C_BUS = 1        # GP2 and GP3 belong to the Pico's I2C bus 1 (I2C1)

# Buttons for mostly testing purposes. In the main clock (lab 20), Button 1
# steps forward through the COLOR_MODES below and Button 2 steps back.
# Each button connects its GPIO pin to GND. The internal pull-up resistor
# holds the pin at 1, and pressing the button pulls it to 0.
BUTTON1_PIN = 14  # GPIO pin for the blue Button 1
BUTTON2_PIN = 15  # GPIO pin for the yellow Button 2

# Note the timezone is the US Central timezone, which is UTC-6.
# The RTC module does not have a timezone, so we need to adjust the time accordingly.
TIMEZONE_OFFSET = -6 * 3600  # Offset in seconds for US Central Time (UTC-6)

# True adds one hour during US daylight saving time (second Sunday in March
# to the first Sunday in November), so Central becomes UTC-5 in summer.
# Set to False if your area does not change its clocks.
USE_US_DST = True

# The internet time server. pool.ntp.org picks a server near you.
NTP_HOST = "pool.ntp.org"

# How often the main program re-reads the time from the internet. The RTC
# keeps good time between syncs; the daily sync also picks up the DST change.
SYNC_INTERVAL_HOURS = 24

# Colors are (red, green, blue), each 0-255. Keep them low: 74 pixels at
# full white draw over 4 amps, far more than USB can supply.
DIGIT_COLOR = (10, 10, 10)  # dim white, the color of the original clock
COLON_COLOR = (10, 10, 10)

# Rainbow mode (mode 0 in the main clock): how bright the rainbow is
# (0-255), and how fast it flows (steps around the color wheel per frame,
# about 30 frames a second: 1 takes about 8 seconds to go all the way round).
RAINBOW_LEVEL = 30
RAINBOW_SPEED = 1

# The main clock's color modes. Button 1 steps forward through them, Button 2
# steps back, and both wrap around. None means the flowing rainbow. Add,
# remove or reorder modes freely; each color is (red, green, blue), 0-255,
# kept dim (30 or less) like the rainbow.
COLOR_MODES = (
    ("rainbow", None),          # mode 0
    ("yellow", (30, 22, 0)),    # mode 1
    ("orange", (30, 8, 0)),     # mode 2
    ("green", (0, 30, 0)),      # mode 3
    ("blue", (0, 0, 30)),       # mode 4
    ("cyan", (0, 25, 25)),      # mode 5
    ("purple", (20, 0, 30)),    # mode 6
    ("red", (30, 0, 0)),        # mode 7
    ("white", (20, 20, 20)),    # mode 8
)
START_MODE = 0                  # the mode the clock starts in: 0 = rainbow
