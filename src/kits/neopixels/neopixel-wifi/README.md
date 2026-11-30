# NeoPixel WiFi Clock

The 74-pixel seven-segment NeoPixel clock from `../seven-segment-clock`,
upgraded to a Raspberry Pi Pico W with a battery-backed DS3231 (or DS1307)
real-time clock. It sets itself from the internet and keeps time through
power outages.

## Wiring

| Part | Pin | Setting in config.py |
|------|-----|----------------------|
| NeoPixel strip DIN | GP0 | `NEOPIXEL_PIN` |
| RTC SDA | GP2 | `RTC_I2C_SDA_PIN` |
| RTC SCL | GP3 | `RTC_I2C_SCL_PIN` |
| Button 1 (blue) to GND | GP14 | `BUTTON1_PIN` |
| Button 2 (yellow) to GND | GP15 | `BUTTON2_PIN` |

## Getting started

1. `cp secrets-template.py secrets.py` and put in your WiFi name and password.
2. Check `TIMEZONE_OFFSET` and `USE_US_DST` in `config.py`.
3. `./upload-code.sh` (quit Thonny first).
4. Run the labs in order. Each test prints PASS or FAIL.

## Labs

| Lab | What it tests |
|-----|---------------|
| 01-blink-onboard-led.py | The Pico W itself |
| 02-probe.py | Board info, RTC on the I2C bus and ticking, flashes pixel 0 |
| 03-config-file-test.py | Every setting in config.py is present and sensible |
| 04-button-test.py | Both buttons press and release |
| 05-blink-first-pixel.py | Pixel 0 blinks red, green, blue |
| 06-strip-color-test.py | Every pixel in every color, a pixel walk, a rainbow |
| 07-wifi-secrets-test.py | secrets.py, network scan, joining WiFi |
| 08-ntp-time-test.py | Time from the internet, UTC and local |
| 09-rtc-set-and-read.py | Store local time in the RTC, read it back, check it ticks |
| 10-digit-test.py | 0-9 on every digit, the leading 1, the colon, test times |
| 11-segment-walk.py | Each segment a-g of each digit, one at a time |
| 12-pixel-index-finder.py | Step through pixels with the buttons to find their numbers |
| 13-brightness-buttons.py | Pick a color and brightness for `DIGIT_COLOR` |
| 14-rtc-temperature.py | The DS3231's built-in thermometer on the display |
| 15-rtc-clock-no-wifi.py | A clock from the RTC alone -- tests the coin cell |
| 16-wifi-scan-monitor.py | Scans every 10 s for 5 minutes to see whether your network (or every network) drops out |
| 17-rtc-chip-test.py | Tells a DS3231 from a DS1307 by where its registers wrap around (19 vs 64) |
| 18-rtc-accuracy-test.py | Measures the RTC's drift in ppm against internet time over an hour |
| 20-main-template.py | The full clock: RTC at start-up, internet sync, nightly re-sync; the buttons step through 9 color modes (0 = rainbow) |

## Runs on your computer

`computer-wifi-scan-monitor.py` is the Mac version of lab 16. It is never
uploaded to the Pico (upload-code.sh skips every `computer-*.py` file). Run
it at the same time as lab 16 to see whether the Mac misses networks at the
same moments the Pico does:

```
python3 computer-wifi-scan-monitor.py --minutes 5
```

## Modules

- `ext_rtc.py` -- reads and sets the external RTC (BCD registers, DS3231 temperature)
- `digits.py` -- the pixel layout and drawing digits, the colon and times
- `wifi_time.py` -- WiFi connect, NTP, time zone and US daylight saving time

To make the clock start by itself at power-up:

```
mpremote fs cp 20-main-template.py :main.py
```
