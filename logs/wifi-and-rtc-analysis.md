# WiFi and RTC Analysis -- NeoPixel WiFi Clock Kit

**Date:** 2026-11-30
**Kit:** `src/kits/neopixels/neopixel-wifi/` (Raspberry Pi Pico W, 74-pixel seven-segment NeoPixel display, I2C RTC at 0x68 on GP2/GP3)

## Summary

Labs 01-10 all passed on the real hardware, but two problems turned up along the way:

1. **The Pico W has to ask the router 3-4 times before it can join.** The cause is the router (an Xfinity gateway using *band steering*), not the WiFi signal and not the Pico's radio. The code now tries 5 times, and the clock works reliably.
2. **The RTC is a DS1307, not a DS3231, and it is wired to 3.3V.** A DS1307 needs 4.5-5.5V. It gains about 50 ppm (4.3 seconds a day). Because it still answers on 3.3V, its old coin cell is probably weak, so it may not keep time while the clock is unplugged.

## Part 1 -- WiFi

### What we saw

| Run | Networks heard | `anndan` in scan? | Join result | Signal once joined |
|-----|---------------|-------------------|-------------|--------------------|
| Lab 07 v1.0 | 12 | yes, -65 dBm, ch 6 (with 2 hidden networks) | 1st try | -66 dBm |
| Lab 07 v1.1 | 4 | **no** (nothing on ch 6) | failed, failed, joined on 3rd | -68 dBm |
| Lab 07 v1.2 | 19 (over 3 scans) | **no** | failed, failed, joined on 3rd | -67 dBm |
| Lab 08 | -- | -- | failed, failed, joined on 3rd | -- |
| Lab 08 (5 tries) | -- | -- | failed, failed, joined on 3rd | -- |
| Lab 09 | -- | -- | failed x3, joined on **4th** | -- |

Every failure was status **-2, `no-ap-found`**: the radio could not hear the network, so the password was never tried. A wrong password would be -3.

### How we found the cause

Each guess was ruled out in turn:

- **Weak signal or a bad position?** Ruled out. The clock was never moved, and once joined the signal was a steady -66 to -68 dBm (`good-signal`).
- **Interference (a microwave, people moving around)?** Ruled out. Nothing like that was going on. Also, in the v1.2 run the Pico heard 19 other networks, some as weak as -84 dBm, so its radio was working fine.
- **The router changing channel?** Considered and withdrawn. The Mac scanner saw a group of three networks on channel 11, but the Pico identified them as the neighbors' networks ("Yarm Fiber", "DuluthRoots").
- **Band steering by the router?** This is the conclusion. It fits all the evidence:
  - `anndan` was missing from every scan, yet it was 12 dB stronger than networks the Pico did hear.
  - The join failed and then succeeded the same way every time, on the 3rd or 4th try, about 11 seconds in. Random dropouts would not repeat that neatly.
  - The router uses the same name on 2.4 and 5 GHz (the Mac is on `anndan`'s 5 GHz, channel 157), and its DNS server (75.75.75.75) points to Xfinity. A router doing band steering ignores a 2.4 GHz device's first requests, hoping it will switch to 5 GHz. The Pico W only has 2.4 GHz, so it has to keep asking.

### Fixing it at the router

- The gateway's admin page (`http://10.0.0.1`) has been turned off by Xfinity. It only points to the Xfinity app.
- Xfinity forum answers say the app may offer **WiFi > WiFi Details > Edit WiFi Settings > "Use different names"**, which would give the 2.4 GHz band its own name. Reports conflict: on some gateways (XB7/XB8, or with "WiFi Intelligence" turned on) the option is missing, and Xfinity WiFi Pods stop working with separate names. This has not been tried yet.

### What changed in the code

| File | Change |
|------|--------|
| `wifi_time.py` | `connect()` now tries **5** times (was 3). New `signal_rating()` and `signal_bars()` give signal codes (`excellent-signal`, `strong-signal`, `good-signal`, `medium-signal`, `poor-signal`, `no-signal`). New `status_name()` turns status numbers into words (`no-ap-found`, `wrong-password`, ...). `last_failures` records why each failed try failed. New `joined_channel()`. |
| `07-wifi-secrets-test.py` (v1.3) | Scans 3 times and combines the results. Rates the signal and averages 10 readings. Prints the channel it joined on. Says "band steering" when other networks are heard but yours never is. Shows the signal bars on the first five pixels. |
| `16-wifi-scan-monitor.py` (new) | Scans every 10 s for 5 minutes and prints the time of day on each line. Reports channel changes, and says whether only your network dropped out (the router) or every network did (interference or the Pico). |
| `computer-wifi-scan-monitor.py` (new) | The Mac version of lab 16, using `system_profiler` and only standard Python. macOS 26 hides network names (`<redacted>`), so it tells networks apart by channel, security and WiFi type. **Not uploaded to the Pico:** `upload-code.sh` skips `computer-*.py`. |
| `20-main-template.py` | At start-up, shows the signal in dBm for 3 s, colored green (excellent or strong), yellow (good or medium) or red (poor, or no connection). |

### A smaller finding: NTP timeouts

Lab 08 once got `NTP try 1 failed: [Errno 110] ETIMEDOUT`, and the retry worked. A time request is a single packet that nothing resends if it gets lost, and the first packet right after joining sometimes is. No fix needed. If it happens often, set `ntptime.timeout = 3` or use `NTP_HOST = "us.pool.ntp.org"`.

## Part 2 -- The RTC

### Identifying the chip (lab 17)

The DS3231 and DS1307 both answer at 0x68 and use the same layout for their time registers. When you read registers one after another, each chip wraps back to register 0x00 after its last register: after **19** on a DS3231 and **64** on a DS1307. Lab 17 reads 72 registers in one go and looks for where the time comes round again.

```
First 24 registers read in one go:
  0x00: 51 00 09 01 30 11 26 93
The time registers came round again after 64 registers.
PASS -- this is a DS1307.
```

The time registers were correct (09:00:51, Monday 30 Nov 2026). Control register 0x93 means the square-wave output is on at 32.768 kHz.

### Measuring accuracy (lab 18)

Lab 18 measures how fast the RTC runs against internet time, to within a few milliseconds:
- **The RTC side:** the RTC only shows whole seconds, but the exact moment its seconds go up is the start of a second.
- **The internet side:** the time server reports the time to the microsecond.
- **Using the fastest answer:** the lab asks the server 5 times per measurement and keeps the fastest answer.
- **Number precision:** all the time arithmetic uses whole numbers of microseconds, because the Pico's floating-point numbers only keep about 7 digits.

10-minute trial run on the Pico:

```
  min   RTC ahead by    answer took
    0      +201.4 ms       28.2 ms
    5      +217.1 ms       26.6 ms
   10      +231.6 ms       26.4 ms
```

**Result: 49.5 ± 3.3 ppm fast**, which is about 4.3 s a day, 2 minutes a month and 26 minutes a year. Rating: `poor-accuracy` (over 30 ppm). A genuine DS3231 is rated 2 ppm.

The first version of lab 18 reported "±46 ppm" because it counted the whole WiFi delay as possible error. Only the *change* in delay between measurements, and how far the points scatter from a straight line, actually matter. That is fixed in v1.1, and a full 60-minute run should be precise to about ±0.6 ppm.

### Earlier symptom explained

Lab 09 found the RTC **5514 s (1 h 32 min) fast** before setting it. At about 4 seconds a day of drift, that is far more than drift could cause. It suggests the chip had been set to a wrong time at some point, or was glitching while running out of spec on 3.3V.

### The power problem

- A DS1307 is rated for **4.5-5.5V** on VCC. Here it is on the Pico's **3.3V** pin.
- When VCC falls below **1.25 times the coin cell's voltage**, a DS1307 switches to its cell and **stops answering on I2C**. A fresh CR2032 (3.0V) makes that 3.75V, so a DS1307 with a good cell should not answer on 3.3V at all.
- It does answer, so the cell (which is several years old) is probably below about **2.6V**. The RTC may therefore **not keep time while the clock is unplugged**.
- The good side: the board's pull-up resistors are at 3.3V, so the Pico's pins have never seen 5V.

Lab 17 v1.1 now prints this warning whenever it finds a DS1307.

## Recommendations

1. **Replace the RTC with a DS3231 module (the "ZS-042" board, about $2-3).** It runs on 2.3-5.5V, so 3.3V is fine. It has the same address (0x68) and wiring, needs no code changes, and is about 25 times more accurate. Remove its charging resistor or diode if you use a non-rechargeable CR2032.
2. **Or keep the DS1307:** power it from 5V (VBUS), remove its I2C pull-up resistors, add 4.7 kΩ pull-ups to 3.3V, and fit a new CR2032.
3. **After the change**, run lab 17 (it should say DS3231, or DS1307 with no power problem) and the full 60-minute lab 18 (a genuine DS3231 should rate `ds3231-accuracy`, under 3.5 ppm). Then unplug the clock for a few minutes and run lab 15 to check the cell keeps the time.
4. **WiFi:** try the Xfinity app's "Use different names" option for a 2.4 GHz-only name. If it's not available, the 5 tries in `connect()` handle band steering. If a sync fails anyway, the main clock tries again 15 minutes later and keeps running on the RTC in the meantime.

## Status

- Labs 01-10 passed on hardware. Labs 17 and 18 (in a 10-minute version) ran on hardware.
- Commits so far: `27091b2b` (the kit), `07a396f7` (rainbow mode, WiFi signal codes, lab 16), `aca4b9e3` (Mac scanner). The `connect()` retries, lab 07 v1.3, and labs 17 and 18 are **not committed yet**.
