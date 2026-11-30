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
# Pixel 0 shows the result: green for PASS, red for FAIL.

NAME = "07-wifi-secrets-test.py"
VERSION = "1.0"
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
print("scanning   : ...")
found = sorted(wlan.scan(), key=lambda net: net[3], reverse=True)
print("{} networks found; strongest five:".format(len(found)))
for net in found[:5]:
    print("  {:>4} dBm  ch {:>2}  {}".format(net[3], net[2], net[0].decode() or "(hidden)"))
mine = [net for net in found if net[0].decode() == ssid]
if mine:
    rssi = mine[0][3]
    print("'{}' is in range at {} dBm ({})".format(
        ssid, rssi, "strong" if rssi > -60 else "OK" if rssi > -75 else "weak"))
else:
    print("  NOTE: '{}' was not in the scan -- check the spelling (it is "
          "case-sensitive) and that it is a 2.4 GHz network".format(ssid))

# ---- 3. connect ---------------------------------------------------------
start = time.ticks_ms()
wlan = wifi_time.connect()
if wlan is None:
    finish(False, "could not join '{}'. Check the password in secrets.py.".format(ssid))
took = time.ticks_diff(time.ticks_ms(), start) / 1000
ip, netmask, gateway, dns = wlan.ifconfig()
print("connected in {:.1f} s".format(took))
print("IP address : {}".format(ip))
print("gateway    : {}".format(gateway))
print("DNS server : {}".format(dns))
print("signal     : {} dBm".format(wlan.status("rssi")))
wifi_time.disconnect(wlan)
finish(True, "joined '{}' and got IP address {}".format(ssid, ip))
