#!/usr/bin/env bash
# Upload the neopixel-wifi clock kit to a Raspberry Pi Pico W using mpremote.
# Run it from this directory or from anywhere -- it finds its own location.
#
# Upload order matters, because later files import earlier ones:
#   1. config.py              every lab imports it
#   2. secrets.py             your WiFi name and password, if you made one
#   3. everything else        ext_rtc.py, digits.py, wifi_time.py and the labs
#
# Files named computer-*.py (such as computer-wifi-scan-monitor.py) are
# NOT uploaded: they run on your computer, not on the Pico.
#
# secrets.py is in .gitignore, so it only exists if you created it from
# secrets-template.py. The template itself is never uploaded.
#
# This does NOT install main.py. When the clock works, make it start by
# itself at power-up with:
#   mpremote fs cp 20-main-template.py :main.py
#
# IMPORTANT: Quit (or "Stop/Disconnect" from) Thonny before running this.
# Only one program can use the Pico's serial port at a time.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

if ! command -v mpremote >/dev/null 2>&1; then
    echo "Error: mpremote is not installed. Install with: pip install mpremote" >&2
    exit 1
fi

echo "NOTE: Quit or disconnect Thonny first -- only one program can use the"
echo "      Pico's serial port at a time."
echo

# macOS renames the port every time you plug into a different USB jack, so
# find it instead of hard-coding it. Force one with:
#   PORT=/dev/cu.usbmodem14301 ./upload-code.sh
if [[ -n "${PORT:-}" ]]; then
    echo "Using device from PORT environment variable: $PORT"
else
    shopt -s nullglob
    serial_devs=( /dev/cu.usbmodem* /dev/ttyACM* /dev/ttyUSB* )
    shopt -u nullglob
    if (( ${#serial_devs[@]} == 0 )); then
        echo "Error: No Pico detected. Plug it in and try again." >&2
        exit 1
    fi
    PORT="${serial_devs[0]}"
    if (( ${#serial_devs[@]} > 1 )); then
        echo "Multiple serial devices found; using the first:"
        printf '  %s\n' "${serial_devs[@]}"
        echo "Override with: PORT=/dev/your-device ./upload-code.sh"
    fi
    echo "Using device: $PORT"
fi

upload() {
    local src="$1" dest="$2"
    echo "  -> ${dest#:}"
    if ! mpremote connect "$PORT" fs cp "$src" "$dest"; then
        echo >&2
        echo "Error: could not write to the Pico. If the port is 'in use by" >&2
        echo "another program', quit Thonny and run this script again." >&2
        exit 1
    fi
}

# Interrupt any running program (a main.py clock, say) before copying.
mpremote connect "$PORT" soft-reset >/dev/null 2>&1 || true

echo "Uploading config.py ..."
upload config.py :config.py

if [[ -f secrets.py ]]; then
    echo "Uploading secrets.py ..."
    upload secrets.py :secrets.py
else
    echo "No secrets.py here -- skipping it. The WiFi labs (07 and up) need"
    echo "one: cp secrets-template.py secrets.py, then edit it."
fi

echo "Uploading modules and labs ..."
shopt -s nullglob
for f in *.py; do
    case "$f" in
        config.py|secrets.py|secrets-template.py) continue ;;
        # computer-*.py programs run on your computer, not on the Pico.
        computer-*.py) continue ;;
    esac
    upload "$f" ":$f"
done
shopt -u nullglob

echo
echo "Done. Files on Pico:"
mpremote connect "$PORT" fs ls
