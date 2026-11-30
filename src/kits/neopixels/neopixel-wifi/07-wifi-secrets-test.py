# Lab 07: WiFi and secrets.py Test
# Checks that secrets.py is on the board and filled in, that your network
# is in range, and that the Pico W can join it.
#
# Before you run this:
#   1. Copy secrets-template.py to secrets.py and put your WiFi name and
#      password in it. secrets.py is in .gitignore, so it is never
#      committed to GitHub.
#   2. Upload secrets.py to the Pico (upload-code.sh does this).
#
# The Pico W only joins 2.4 GHz networks. A 5 GHz-only network never
# shows up in the scan.
#
# It also reports how good the WiFi signal is, with a code you can look up:
#
#   excellent-signal  [#####]  -50 dBm or better
#   strong-signal     [####-]  -51 to -60 dBm
#   good-signal       [###--]  -61 to -67 dBm
#   medium-signal     [##---]  -68 to -75 dBm
#   poor-signal       [#----]  -76 to -85 dBm
#   no-signal         [-----]  weaker than -85 dBm
#
# Pixel 0 shows the result: green for PASS, red for FAIL. The first five
# pixels then show the signal bars for 10 seconds, like a phone.
#
# A scan is a quick listen on each channel in turn, so one scan can miss a
# network that is really there. This lab scans up to three times before
# saying your network is missing. If it keeps going missing, run lab 16
# (16-wifi-scan-monitor.py) to watch the airwaves for a few minutes.

NAME = "07-wifi-secrets-test.py"
VERSION = "1.3"
print("{} v{}".format(NAME, VERSION))

import time
import binascii
import network
from machine import Pin
from neopixel import NeoPixel
import config
import wifi_time

strip = NeoPixel(Pin(config.NEOPIXEL_PIN), config.NUMBER_PIXELS)
strip.fill((0, 0, 0))
strip[0] = (0, 0, 30)        # blue while we work
strip.write()


def finish(passed, message):
    strip[0] = (0, 30, 0) if passed else (30, 0, 0)
    strip.write()
    print()
    print(("PASS -- " if passed else "FAIL -- ") + message)
    raise SystemExit


# ---- 1. secrets.py -----------------------------------------------------
try:
    import secrets
except ImportError:
    finish(False, "no secrets.py on the board. Copy secrets-template.py "
                  "to secrets.py, fill it in, and upload it.")

ssid = getattr(secrets, "wifi_ssid", None)
password = getattr(secrets, "wifi_pass", None)
if not isinstance(ssid, str) or not isinstance(password, str):
    finish(False, "secrets.py needs both wifi_ssid and wifi_pass")
if ssid == "your-network-name":
    finish(False, "secrets.py still has the template's network name")
print("secrets.py : network '{}', password is {} characters".format(ssid, len(password)))
if len(password) < 8:
    print("  NOTE: WPA2 passwords are at least 8 characters -- is it typed right?")

# ---- 2. scan ------------------------------------------------------------
wlan = network.WLAN(network.STA_IF)
wlan.active(True)
print("MAC address:", binascii.hexlify(wlan.config("mac"), ":").decode())
SCANS = 3
seen = {}                    # bssid -> the scan result, merged across scans
found_on_scan = None
for scan_number in range(1, SCANS + 1):
    print("scan {} of {}: ...".format(scan_number, SCANS), end=" ")
    results = wlan.scan()
    print("{} networks".format(len(results)))
    for net in results:
        old = seen.get(net[1])
        if old is None or net[3] > old[3]:
            seen[net[1]] = net
    if any(net[0].decode() == ssid for net in results):
        found_on_scan = scan_number
        break
    if scan_number < SCANS:
        time.sleep(1)
found = sorted(seen.values(), key=lambda net: net[3], reverse=True)
if found_on_scan is not None and found_on_scan > 1:
    print("  NOTE: '{}' was missed by {} scan(s) and heard on scan {}".format(
        ssid, found_on_scan - 1, found_on_scan))
print("{} different networks heard; strongest five:".format(len(found)))
for net in found[:5]:
    code = wifi_time.signal_rating(net[3])[0]
    print("  {:>4} dBm {}  {:<16}  ch {:>2}  {}".format(
        net[3], wifi_time.signal_bars(net[3]), code, net[2],
        net[0].decode() or "(hidden)"))
mine = [net for net in found if net[0].decode() == ssid]
if mine:
    rssi, channel = mine[0][3], mine[0][2]
    print("'{}' is in range at {} dBm: {}".format(
        ssid, rssi, wifi_time.signal_rating(rssi)[0]))
    # Networks on the same channel take turns using the air, so a busy
    # channel can make a good signal slow. Hidden networks at the same
    # strength are usually your own router's guest or mesh networks.
    others = [n for n in found if n[2] == channel and n[0].decode() != ssid]
    if others:
        print("  {} other network(s) share channel {} -- usually fine for a clock".format(
            len(others), channel))
# If the radio heard plenty of OTHER networks but never yours, the radio
# is fine -- your router is choosing not to answer the Pico's scans. That
# is what "band steering" does: routers that use one name for 2.4 GHz and
# 5 GHz ignore a device's first 2.4 GHz requests, hoping it will switch to
# 5 GHz. The Pico W only has 2.4 GHz, so it has to keep asking.
band_steering = not mine and len(found) >= 3
if band_steering:
    print("  NOTE: '{}' was not heard in {} scans, but {} other networks were.".format(
        ssid, SCANS, len(found)))
    print("        The radio is fine -- your router is ignoring the Pico's scans.")
    print("        That's what band steering does (one name for 2.4 and 5 GHz).")
    print("        The join below keeps asking until the router answers.")
elif not mine:
    print("  NOTE: '{}' was not heard in {} scans. If it is spelled right (it "
          "is case-sensitive)".format(ssid, SCANS))
    print("        and is a 2.4 GHz network, the radio may just be missing it --")
    print("        the join below scans again, and lab 16 can watch for longer.")

# ---- 3. connect ---------------------------------------------------------
start = time.ticks_ms()
wlan = wifi_time.connect()
failures = list(wifi_time.last_failures)
if wlan is None:
    codes = sorted(set(wifi_time.status_name(f) for f in failures))
    if "wrong-password" in codes:
        hint = "The router turned down the password -- check wifi_pass in secrets.py."
    elif codes == ["no-ap-found"]:
        hint = ("The radio never heard '{}'. Check the name in secrets.py and "
                "that the router is on, then run lab 16.".format(ssid))
    else:
        hint = "Run lab 16 to watch the WiFi for a few minutes."
    finish(False, "could not join '{}' ({}). {}".format(ssid, ", ".join(codes), hint))
took = time.ticks_diff(time.ticks_ms(), start) / 1000
if failures:
    print("joined after {} failed tr{}: {}".format(
        len(failures), "y" if len(failures) == 1 else "ies",
        ", ".join(wifi_time.status_name(f) for f in failures)))
    if all(f == -2 for f in failures) and band_steering:
        # The scans heard everyone but your router, and the router only
        # answered after being asked several times: band steering.
        print("  The password is fine. Your router ignored the first {} request(s)".format(
            len(failures)))
        print("  and the scans, then answered -- the pattern of band steering. The")
        print("  clock keeps asking (5 tries), so it still works. To stop it, give")
        print("  the 2.4 GHz band its own name in the router's settings or app.")
    elif all(f == -2 for f in failures):
        # The password was fine (it worked in the end); the radio simply
        # couldn't hear the router on the first tries.
        print("  The password is fine -- the radio just couldn't hear the router")
        print("  at first. If this happens often, run lab 16 to see whether only")
        print("  your router drops out (a router setting such as band steering")
        print("  or automatic channel changes) or every network does (radio")
        print("  interference, or the Pico's radio).")
ip, netmask, gateway, dns = wlan.ifconfig()
print("connected in {:.1f} s".format(took))
joined = wifi_time.joined_channel(wlan)
if joined is None:
    print("channel    : (this firmware can't say)")
else:
    print("channel    : {}".format(joined))
    if mine and mine[0][2] != joined:
        print("  NOTE: the scan heard '{}' on channel {}, but we joined on {} --"
              .format(ssid, mine[0][2], joined))
        print("        the router changed channel in between")
print("IP address : {}".format(ip))
print("gateway    : {}".format(gateway))
print("DNS server : {}".format(dns))

# ---- 4. signal strength ---------------------------------------------------
# The signal changes from moment to moment as people move and doors open,
# so take ten readings over five seconds rather than trusting one.
print()
print("Measuring the signal for 5 seconds ...")
readings = []
for _ in range(10):
    readings.append(wlan.status("rssi"))
    time.sleep(0.5)
wifi_time.disconnect(wlan)

average = round(sum(readings) / len(readings))
code, bars, description = wifi_time.signal_rating(average)
print("readings   : {} dBm".format(", ".join(str(r) for r in readings)))
print("range      : {} to {} dBm (weakest to strongest)".format(min(readings), max(readings)))
print("average    : {} dBm".format(average))
print("rating     : {} {} ({} of 5 bars)".format(code, wifi_time.signal_bars(average), bars))
print("             " + description)
if max(readings) - min(readings) > 10:
    print("  NOTE: the signal jumped around by more than 10 dBm -- something")
    print("        nearby (people, a microwave, a metal door) is getting in the way")
if wifi_time.signal_rating(min(readings))[0] != code:
    print("  NOTE: at its weakest it dropped to {}".format(
        wifi_time.signal_rating(min(readings))[0]))

# Show the bars on the first five pixels: green for strong, yellow for
# medium, red for poor.
BAR_COLORS = {5: (0, 30, 0), 4: (0, 30, 0), 3: (10, 30, 0), 2: (30, 20, 0), 1: (30, 0, 0)}
strip.fill((0, 0, 0))
for i in range(bars):
    strip[i] = BAR_COLORS[bars]
strip.write()
print("pixels 0-4 show {} bar(s) for 10 seconds".format(bars))
time.sleep(10)
strip.fill((0, 0, 0))

finish(True, "joined '{}' at {} dBm ({}), IP address {}".format(ssid, average, code, ip))
