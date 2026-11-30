# Lab 03: Config File Test
# Checks that config.py has every setting the other labs need, and that
# each value is the right kind of thing (a whole number, a color, ...) and
# in a sensible range. A typo in config.py otherwise shows up later as a
# confusing error deep inside some other lab.

NAME = "03-config-file-test.py"
VERSION = "1.1"
print("{} v{}".format(NAME, VERSION))

try:
    import config
except ImportError:
    print("FAIL -- config.py is not on the board. Run upload-code.sh.")
    raise SystemExit
except SyntaxError as error:
    print("FAIL -- config.py has a typo:", error)
    raise SystemExit

problems = []

# The Pico W has GP0-GP22 and GP26-GP28 on its pins. GP23-GP25 and GP29
# are used inside the board for the WiFi chip.
USABLE_GPIO = tuple(range(0, 23)) + (26, 27, 28)


def is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def is_gpio(v):
    return is_int(v) and v in USABLE_GPIO


def is_color(v):
    return (isinstance(v, tuple) and len(v) == 3
            and all(is_int(c) and 0 <= c <= 255 for c in v))


# (name, test, what it should be)
REQUIRED = (
    ("NUMBER_PIXELS", lambda v: is_int(v) and v == 74, "74 for this clock"),
    ("NEOPIXEL_PIN", is_gpio, "a usable GPIO number"),
    ("RTC_I2C_ADDRESS", lambda v: is_int(v) and 0x08 <= v <= 0x77, "an I2C address, usually 0x68"),
    ("RTC_I2C_SDA_PIN", is_gpio, "a usable GPIO number"),
    ("RTC_I2C_SCL_PIN", is_gpio, "a usable GPIO number"),
    ("RTC_I2C_BUS", lambda v: v in (0, 1), "0 or 1"),
    ("BUTTON1_PIN", is_gpio, "a usable GPIO number"),
    ("BUTTON2_PIN", is_gpio, "a usable GPIO number"),
    ("TIMEZONE_OFFSET", lambda v: is_int(v) and -12 * 3600 <= v <= 14 * 3600,
     "seconds from UTC, e.g. -6 * 3600"),
    ("USE_US_DST", lambda v: isinstance(v, bool), "True or False"),
    ("NTP_HOST", lambda v: isinstance(v, str) and "." in v, "a server name like pool.ntp.org"),
    ("SYNC_INTERVAL_HOURS", lambda v: is_int(v) and 1 <= v <= 24 * 7, "1 to 168"),
    ("DIGIT_COLOR", is_color, "(red, green, blue), each 0-255"),
    ("COLON_COLOR", is_color, "(red, green, blue), each 0-255"),
    ("RAINBOW_LEVEL", lambda v: is_int(v) and 1 <= v <= 255, "1 to 255"),
    ("RAINBOW_SPEED", lambda v: is_int(v) and 1 <= v <= 50, "1 to 50"),
    ("COLOR_MODES", lambda v: isinstance(v, tuple) and len(v) >= 1 and all(
        isinstance(m, tuple) and len(m) == 2 and isinstance(m[0], str)
        and (m[1] is None or is_color(m[1])) for m in v),
     "a tuple of (name, color) pairs; color None means rainbow"),
    ("START_MODE", lambda v: is_int(v) and 0 <= v < len(getattr(config, "COLOR_MODES", ())),
     "a mode number, 0 to one less than the number of COLOR_MODES"),
)

for name, test, should_be in REQUIRED:
    if not hasattr(config, name):
        print("  MISSING {:<20} should be {}".format(name, should_be))
        problems.append(name + " is missing")
        continue
    value = getattr(config, name)
    shown = hex(value) if name == "RTC_I2C_ADDRESS" and is_int(value) else repr(value)
    if test(value):
        print("  ok      {:<20} = {}".format(name, shown))
    else:
        print("  BAD     {:<20} = {}  (should be {})".format(name, shown, should_be))
        problems.append(name + " should be " + should_be)

# ---- checks that involve more than one setting -------------------------
pins = {}
for name in ("NEOPIXEL_PIN", "RTC_I2C_SDA_PIN", "RTC_I2C_SCL_PIN",
             "BUTTON1_PIN", "BUTTON2_PIN"):
    pin = getattr(config, name, None)
    if pin in pins:
        problems.append("{} and {} are both GP{}".format(pins[pin], name, pin))
    pins[pin] = name

# Each I2C bus can only use certain pins. SDA is on GP0, 4, 8, 12, 16, 20
# for bus 0 and GP2, 6, 10, 14, 18, 26 for bus 1; SCL is always SDA + 1.
sda = getattr(config, "RTC_I2C_SDA_PIN", None)
scl = getattr(config, "RTC_I2C_SCL_PIN", None)
bus = getattr(config, "RTC_I2C_BUS", None)
if is_int(sda) and is_int(scl) and bus in (0, 1):
    if sda % 2 != 0 or scl != sda + 1:
        problems.append("SDA must be an even pin and SCL the pin right after it")
    elif (sda // 2) % 2 != bus:
        problems.append("GP{}/GP{} belong to I2C bus {}, not bus {}".format(
            sda, scl, 1 - bus, bus))

# Brightness: every pixel lit costs about 20 mA per 255 of each color.
for name in ("DIGIT_COLOR", "COLON_COLOR"):
    color = getattr(config, name, (0, 0, 0))
    if is_color(color) and sum(color) > 150:
        print("  NOTE: {} is bright -- all 74 pixels on may draw more than "
              "USB can supply".format(name))
for mode_name, color in getattr(config, "COLOR_MODES", ()):
    if is_color(color) and sum(color) > 150:
        print("  NOTE: the {} color mode is bright -- keep each number under "
              "about 50 on USB power".format(mode_name))
if is_int(getattr(config, "RAINBOW_LEVEL", None)) and config.RAINBOW_LEVEL > 80:
    print("  NOTE: RAINBOW_LEVEL is bright -- keep it under about 60 on USB power")

# ---- secrets.py ---------------------------------------------------------
try:
    import secrets
    for name in ("wifi_ssid", "wifi_pass"):
        if not isinstance(getattr(secrets, name, None), str):
            problems.append("secrets.py has no " + name)
    if getattr(secrets, "wifi_ssid", "") == "your-network-name":
        problems.append("secrets.py still has the template's network name")
    else:
        print("  ok      secrets.py has wifi_ssid and wifi_pass")
except ImportError:
    print("  NOTE: no secrets.py -- WiFi labs 07 and up need one")

print()
if problems:
    print("FAIL -- {} problem(s) in config.py:".format(len(problems)))
    for p in problems:
        print("  -", p)
else:
    print("PASS -- config.py has every setting, and they all look right.")
