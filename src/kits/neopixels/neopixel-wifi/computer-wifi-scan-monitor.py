#!/usr/bin/env python3
"""computer-wifi-scan-monitor.py -- the Mac's version of lab 16.

Runs on your COMPUTER, not on the Pico (upload-code.sh skips it). It scans
the 2.4 GHz WiFi band every 10 seconds for 5 minutes using the Mac's own
WiFi card, and prints one line per scan with the clock time.

Why a second scanner? Run it at the same time as lab 16 on the Pico. The
Mac's WiFi card is a second, independent pair of ears in the same room:

  the Pico misses networks AND the Mac does too    something really is
                                                   wrong in the air or at
                                                   the router
  the Pico misses networks but the Mac doesn't     it's the Pico's radio
                                                   or its antenna

Both print the time of day on every line, so you can line them up.

macOS hides WiFi network names from command-line programs (they show as
<redacted>) unless the program has Location Services permission. So this
scanner tells networks apart by their channel, security and WiFi type
instead. If macOS does show names, it uses them, and marks your network
from secrets.py.

Only the Python standard library is used. macOS only (it reads
`system_profiler SPAirPortDataType`, which scans each time it runs).

    python3 computer-wifi-scan-monitor.py                 # 5 minutes
    python3 computer-wifi-scan-monitor.py --minutes 30 --every 15
    python3 computer-wifi-scan-monitor.py --all-bands     # include 5 GHz

Press Ctrl+C to stop early -- the summary still prints.
"""

import argparse
import json
import os
import re
import statistics
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))

# The same rating codes as wifi_time.py on the Pico.
SIGNAL_RATINGS = (
    (-50, "excellent-signal", 5),
    (-60, "strong-signal", 4),
    (-67, "good-signal", 3),
    (-75, "medium-signal", 2),
    (-85, "poor-signal", 1),
    (-200, "no-signal", 0),
)


def signal_rating(rssi):
    for weakest, code, bars in SIGNAL_RATINGS:
        if rssi >= weakest:
            return code, bars
    return SIGNAL_RATINGS[-1][1:]


def signal_bars(rssi):
    bars = signal_rating(rssi)[1]
    return "[" + "#" * bars + "-" * (5 - bars) + "]"


def my_ssid():
    """The network name from secrets.py next to this script, if there is one."""
    path = os.path.join(HERE, "secrets.py")
    try:
        with open(path) as f:
            match = re.search(r'^wifi_ssid\s*=\s*["\'](.*)["\']', f.read(), re.M)
        return match.group(1) if match else None
    except OSError:
        return None


def scan():
    """One scan: (my_connection, [network, ...]). Each network is a dict with
    name, channel, band, rssi, noise, security and phy."""
    out = subprocess.run(["system_profiler", "-json", "SPAirPortDataType"],
                         capture_output=True, text=True, timeout=60).stdout
    data = json.loads(out)["SPAirPortDataType"][0]
    interfaces = data.get("spairport_airport_interfaces", [])
    wifi = next((i for i in interfaces
                 if "spairport_airport_other_local_wireless_networks" in i
                 or "spairport_current_network_information" in i), None)
    if wifi is None:
        return None, []

    def parse(raw):
        channel_text = raw.get("spairport_network_channel", "")
        channel = int(re.match(r"\d+", str(channel_text)).group()) if channel_text else 0
        signal = re.findall(r"-?\d+", raw.get("spairport_signal_noise", ""))
        return {
            "name": raw.get("_name", "?"),
            "channel": channel,
            "band": "2.4" if "2GHz" in str(channel_text) else "5" if "5GHz" in str(channel_text) else "6",
            "rssi": int(signal[0]) if signal else None,
            "noise": int(signal[1]) if len(signal) > 1 else None,
            # macOS spells some of these "pairport_..." and others "spairport_..."
            "security": re.sub(r"^s?pairport_security_mode_", "",
                               raw.get("spairport_security_mode", "")).replace("_", " "),
            "phy": raw.get("spairport_network_phymode", ""),
        }

    current = wifi.get("spairport_current_network_information")
    others = wifi.get("spairport_airport_other_local_wireless_networks", [])
    return (parse(current) if current else None), [parse(n) for n in others]


def keys_for(networks, names_hidden):
    """How to recognize the same network from one scan to the next. With
    names hidden, use what is left: channel, security and WiFi type. (A
    network that changes channel then looks like a new one.)

    Several networks can look the same -- a router often broadcasts two or
    three on one channel -- so those get a number: #1 is the strongest of
    them in that scan, #2 the next, and so on."""
    keys = []
    for net in networks:
        if names_hidden:
            keys.append((net["channel"], net["security"], net["phy"]))
        else:
            keys.append((net["name"], net["channel"]))
    order = sorted(range(len(networks)), key=lambda i: -networks[i]["rssi"])
    rank, numbered = {}, [None] * len(networks)
    for i in order:
        rank[keys[i]] = rank.get(keys[i], 0) + 1
        numbered[i] = keys[i] + (rank[keys[i]],)
    return numbered


def label_of(key, names_hidden):
    if not names_hidden:
        name, channel, number = key
        return "{} (ch {}){}".format(name, channel, "" if number == 1 else " #{}".format(number))
    channel, security, phy, number = key
    return "ch {:<3} #{}  {:<22} {}".format(channel, number, security,
                                          phy.replace("802.11", ""))


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--every", type=int, default=10, help="seconds between scans (default 10)")
    parser.add_argument("--minutes", type=float, default=5, help="how long to run (default 5)")
    parser.add_argument("--all-bands", action="store_true",
                        help="include 5 GHz networks (the Pico only uses 2.4 GHz)")
    args = parser.parse_args()

    if sys.platform != "darwin":
        sys.exit("This scanner uses macOS's system_profiler, so it only runs on a Mac.")

    ssid = my_ssid()
    total = max(1, int(args.minutes * 60 // args.every))
    band_text = "all bands" if args.all_bands else "the 2.4 GHz band (the Pico's band)"
    print("Scanning {} every {} s for {} minutes.".format(band_text, args.every, args.minutes))

    scans = []      # (time text, [networks])
    names_hidden = None
    try:
        for number in range(1, total + 1):
            started = time.monotonic()
            current, networks = scan()
            if not args.all_bands:
                networks = [n for n in networks if n["band"] == "2.4"]
            clock = time.strftime("%H:%M:%S")

            if names_hidden is None:
                names_hidden = all(n["name"] == "<redacted>" for n in networks)
                if current:
                    print("This Mac is connected on channel {} ({} GHz) at {} dBm.".format(
                        current["channel"], current["band"], current["rssi"]))
                if names_hidden:
                    print("macOS is hiding network names, so networks are shown by")
                    print("channel, security and WiFi type instead.")
                elif ssid:
                    print("Watching for '{}' from secrets.py.".format(ssid))
                print()
                print(" scan  clock     nets  strongest           per channel (1-13)")
                print("----- --------  ----  ------------------  " + "-" * 40)

            scans.append((clock, networks))
            per_channel = {}
            for n in networks:
                per_channel[n["channel"]] = per_channel.get(n["channel"], 0) + 1
            channels = "  ".join("{}:{}".format(c, per_channel[c]) for c in sorted(per_channel))
            if networks:
                best = max(networks, key=lambda n: n["rssi"])
                strongest = "{:>4} dBm {}".format(best["rssi"], signal_bars(best["rssi"]))
            else:
                strongest = "none heard"
            line = "{:>5} {}  {:>4}  {:<18}  {}".format(
                number, clock, len(networks), strongest, channels)
            if ssid and not names_hidden:
                mine = [n for n in networks if n["name"] == ssid]
                line += "   {}: {}".format(ssid, "{} dBm ch {}".format(
                    mine[0]["rssi"], mine[0]["channel"]) if mine else "MISSING")
            print(line, flush=True)

            wait = args.every - (time.monotonic() - started)
            if number < total and wait > 0:
                time.sleep(wait)
    except KeyboardInterrupt:
        print("\nStopped early.")

    summarize(scans, names_hidden, ssid)


def summarize(scans, names_hidden, ssid):
    print()
    print("=" * 64)
    print("Summary after {} scans".format(len(scans)))
    print("=" * 64)
    if not scans:
        return

    counts = [len(networks) for _, networks in scans]
    typical = statistics.median(counts)
    print("networks heard per scan: {} to {}, typically {:g}".format(
        min(counts), max(counts), typical))

    # Every network, and in how many scans it was heard.
    seen = {}
    for _, networks in scans:
        for n, key in zip(networks, keys_for(networks, names_hidden)):
            info = seen.setdefault(key, {"count": 0, "rssi": []})
            info["count"] += 1
            info["rssi"].append(n["rssi"])
    print()
    print("Every network heard (scans out of {}):".format(len(scans)))
    for key, info in sorted(seen.items(), key=lambda kv: (-kv[1]["count"], -max(kv[1]["rssi"]))):
        rssi = info["rssi"]
        mark = "  <- yours" if (ssid and not names_hidden and key[0] == ssid) else ""
        print("  {:>3}/{:<3} {:>4} to {:>4} dBm  {}{}".format(
            info["count"], len(scans), min(rssi), max(rssi), label_of(key, names_hidden), mark))

    print()
    print("What this means:")
    quiet = [clock for clock, networks in scans if len(networks) < 0.6 * typical]
    if quiet:
        print("  The Mac heard far fewer networks at: {}".format(", ".join(quiet)))
        print("  If the Pico's lab 16 missed networks at those same times, something")
        print("  really did happen in the air or at the router -- not just the Pico.")
    else:
        print("  The Mac heard about the same number of networks in every scan --")
        print("  the 2.4 GHz band stayed steady from where the Mac is sitting.")
        print("  If lab 16 on the Pico showed every network dropping out during this")
        print("  run, the problem is the Pico's radio or its antenna, not the air.")
    flaky = [key for key, info in seen.items()
             if info["count"] < len(scans) and max(info["rssi"]) > -75]
    if flaky:
        print("  Strong networks that still came and went (a router changing")
        print("  channel shows up here as one network leaving and another arriving):")
        for key in flaky:
            print("    {}  heard {} of {}".format(label_of(key, names_hidden),
                                                 seen[key]["count"], len(scans)))


if __name__ == "__main__":
    main()
