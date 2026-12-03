#!/bin/sh
# Super3DXPlus-NX - Nintendo Switch setup (Linux / macOS)
# Run this AFTER building a desktop port (./setup.sh), or pass an existing Super3DXPlus-* build folder:
#   ./setup-switch.sh [path/to/Super3DXPlus-Export]

cd "$(dirname "$0")" || exit 1

if ! command -v python3 >/dev/null 2>&1; then
    echo "[ERROR] Python 3 is not installed."
    echo "  - Ubuntu/Debian : sudo apt install python3 python3-pip"
    echo "  - Arch/CachyOS  : sudo pacman -S python python-pip"
    echo "  - Fedora        : sudo dnf install python3 python3-pip"
    echo "  - macOS         : brew install python3"
    exit 1
fi

exec python3 build.py switch-setup "$@"
