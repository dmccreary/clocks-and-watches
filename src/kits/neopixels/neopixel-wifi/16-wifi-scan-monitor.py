# Lab 16: WiFi Scan Monitor
# Scans for WiFi networks every 10 seconds for 5 minutes and prints one
# line per scan, so you can see whether your network (the one in
# secrets.py) ever drops out -- and whether it drops out ALONE or together
# with every other network. That tells you where the problem is:
#
#   only your network drops out    it's your router: a setting such as band
#                                  steering, or the router changing channel
#                                  (look for "CHANNEL CHANGE" lines)
#   every network drops out        it's the radio waves (interference) or
#                                  the Pico's own radio
#   nothing drops out              the problem was a one-time event, and the
#                                  clock's retries already take care of it
#
# The clock shows your network's signal in dBm after each scan (66 means
# -66 dBm): green for strong, yellow for good or medium, red for poor. All
# digits red means the scan didn't hear your network at all.
#
# Run computer-wifi-scan-monitor.py on your computer at the same time:
# both print the time of day on every line, so you can see whether the Mac
# missed networks at the same moments the Pico did. (The Pico's clock is
# right when Thonny is connected -- Thonny sets it.)
#
# To stop early, click in the Thonny shell and press Ctrl+C -- the summary
# still prints. (The Stop button may restart the Pico before it can.)

NAME = "16-wifi-scan-monitor.py"
VERSION = "1.1"
print("{} v{}".format(NAME, VERSION))

import time
import binascii
import network
import config
import digits
import wifi_time

SCAN_EVERY_S = 10
DURATION_MIN = 5

GREEN = (0, 30, 0)
YELLOW = (30, 20, 0)
RED = (30, 0, 0)
SIGNAL_COLORS = {
    "excellent-signal": GREEN, "strong-signal": GREEN,
    "good-signal": YELLOW, "medium-signal": YELLOW,
    "poor-signal": RED, "no-signal": RED,
}

try:
    import secrets
    ssid = secrets.wifi_ssid
except (ImportError, AttributeError):
    print("FAIL -- no secrets.py with wifi_ssid. Run lab 07.")
    raise SystemExit

display = digits.Display()
display.clear()


def show_missing():
    display.set_hour_tens(True, RED)
    for start in digits.DIGIT_STARTS:
        display.set_digit(start, 8, RED)
    display.set_colon(True, RED)
    display.write()


def network_name(net):
    """The network's name, or (hidden) plus the end of its hardware address
    so that different hidden networks can be told apart."""
    name = net[0].decode()
    if name:
        return name
    return "(hidden {})".format(binascii.hexlify(net[1][-2:]).decode())


wlan = network.WLAN(network.STA_IF)
wlan.active(True)

# Everything we learn, for the summary at the end.
scans = []          # (scan number, networks heard, my rssi or None, my channel or None)
heard = {}          # bssid -> {"name", "count", "min", "max", "channels"}
my_channels = []    # the channel of my network on each scan it was heard

print("Watching for '{}': a scan every {} s for {} minutes.".format(
    ssid, SCAN_EVERY_S, DURATION_MIN))
print("Scan 1 starts the moment the radio is switched on -- if only scan 1")
print("comes up short, the radio just needed a moment to wake up.")
print()
print(" scan  clock     nets  {:<26}  ch  same-ch".format(ssid))
print("----- --------  ----  {:<26}  --  -------".format("-" * 26))

total_scans = DURATION_MIN * 60 // SCAN_EVERY_S
try:
    for number in range(1, total_scans + 1):
        scan_started = time.ticks_ms()
        results = wlan.scan()
        now = time.localtime()
        clock = "{:02d}:{:02d}:{:02d}".format(now[3], now[4], now[5])

        for net in results:
            info = heard.get(net[1])
            if info is None:
                info = heard[net[1]] = {"name": network_name(net), "count": 0,
                                        "min": net[3], "max": net[3], "channels": set()}
            info["count"] += 1
            info["min"] = min(info["min"], net[3])
            info["max"] = max(info["max"], net[3])
            info["channels"].add(net[2])

        mine = [net for net in results if net[0].decode() == ssid]
        if mine:
            best = max(mine, key=lambda net: net[3])
            rssi, channel = best[3], best[2]
            same_channel = sum(1 for net in results if net[2] == channel) - 1
            code = wifi_time.signal_rating(rssi)[0]
            if my_channels and channel != my_channels[-1]:
                print("       CHANNEL CHANGE: '{}' moved from channel {} to {}".format(
                    ssid, my_channels[-1], channel))
            my_channels.append(channel)
            status = "{:>4} dBm {} {:<12}".format(rssi, wifi_time.signal_bars(rssi),
                                                  code.replace("-signal", ""))
            print("{:>5} {}  {:>4}  {:<26}  {:>2}  {:>7}".format(
                number, clock, len(results), status, channel, same_channel))
            display.show_number(abs(rssi), SIGNAL_COLORS[code])
        else:
            rssi = channel = None
            print("{:>5} {}  {:>4}  {:<26}  {:>2}  {:>7}".format(
                number, clock, len(results), "MISSING", "--", "--"))
            show_missing()
        scans.append((number, len(results), rssi, channel))

        # Wait for the next scan, counting from when this one started.
        wait_ms = SCAN_EVERY_S * 1000 - time.ticks_diff(time.ticks_ms(), scan_started)
        if number < total_scans and wait_ms > 0:
            time.sleep_ms(wait_ms)
except KeyboardInterrupt:
    print()
    print("Stopped early.")

wlan.active(False)
display.clear()

# ---- summary ------------------------------------------------------------------
print()
print("=" * 60)
print("Summary after {} scans".format(len(scans)))
print("=" * 60)
if not scans:
    raise SystemExit

present = [s for s in scans if s[2] is not None]
missing = [s for s in scans if s[2] is None]
print("'{}' heard in {} of {} scans".format(ssid, len(present), len(scans)))
if present:
    readings = [s[2] for s in present]
    average = round(sum(readings) / len(readings))
    print("  signal {} to {} dBm, average {} dBm: {}".format(
        min(readings), max(readings), average, wifi_time.signal_rating(average)[0]))
    print("  channel(s): {}".format(", ".join(str(c) for c in sorted(set(my_channels)))))

print()
print("Every network heard (how many scans out of {}):".format(len(scans)))
for info in sorted(heard.values(), key=lambda i: (-i["count"], -i["max"])):
    print("  {:>3}/{:<3} {:>4} to {:>4} dBm  ch {:<6} {}".format(
        info["count"], len(scans), info["min"], info["max"],
        ",".join(str(c) for c in sorted(info["channels"])), info["name"]))

# ---- what it means ------------------------------------------------------------
# Compare how many OTHER networks were heard when mine was missing with
# when it was there. If the others dropped too, the whole band went quiet.
print()
print("What this means:")
if not missing:
    print("  '{}' was there in every scan. Whatever caused the earlier misses".format(ssid))
    print("  didn't happen during this run -- the clock's retries handle a")
    print("  one-time miss. Run this again if the problem comes back.")
else:
    def average_others(group):
        # Subtract my own network from the count when it was heard.
        counts = [s[1] - (1 if s[2] is not None else 0) for s in group]
        return sum(counts) / len(counts)

    others_missing = average_others(missing)
    print("  '{}' was missing from {} scan(s): {}".format(
        ssid, len(missing), ", ".join(str(s[0]) for s in missing)))
    if missing == [scans[0]] and len(scans) > 1:
        print("  Only the very first scan missed it: the radio needed a moment")
        print("  after being switched on. Waiting a second before scanning fixes it.")
    elif present:
        others_present = average_others(present)
        print("  other networks heard: {:.1f} per scan when it was missing, "
              "{:.1f} when it was there".format(others_missing, others_present))
        if others_missing < 0.6 * others_present:
            print("  -> Every network dropped out together. The whole 2.4 GHz band")
            print("     went quiet for the Pico, so it's interference nearby or the")
            print("     Pico's own radio -- not your router.")
        else:
            print("  -> Only your network dropped out while the others stayed. It's")
            print("     your router: look for band steering (one name for 2.4 and")
            print("     5 GHz) or automatic channel changes in its settings.")
    else:
        print("  It was never heard. Check the name in secrets.py (it is")
        print("  case-sensitive) and that the router has 2.4 GHz switched on.")
if len(set(my_channels)) > 1:
    print("  '{}' changed channel during the run ({}). Routers do this on their".format(
        ssid, " -> ".join(str(c) for i, c in enumerate(my_channels)
                          if i == 0 or c != my_channels[i - 1])))
    print("  own to dodge busy channels, and while one moves, nobody can join it.")
