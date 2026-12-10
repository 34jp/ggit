#!/bin/sh
# ggit uninstaller
if pacman -Qi ggit >/dev/null 2>&1; then
  sudo pacman -R ggit
fi
if [ -f /usr/local/bin/g ]; then
  sudo rm -f /usr/local/bin/g
fi
echo "g entfernt."
