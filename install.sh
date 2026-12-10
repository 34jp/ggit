#!/bin/sh
# ggit installer (Linux ohne pacman / macOS)
set -e
DIR="$(cd "$(dirname "$0")" && pwd)"
sudo install -m755 "$DIR/g.py" /usr/local/bin/g
echo "g installiert. Test: g version"
