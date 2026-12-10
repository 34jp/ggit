#!/bin/sh
# ggit installer for Linux and macOS
# Detects the OS and package manager, installs git + GitHub CLI, then g.
set -e

DIR="$(cd "$(dirname "$0")" && pwd)"

say()  { printf '%s\n' "$*"; }
fail() { printf 'Error: %s\n' "$*" >&2; exit 1; }
have() { command -v "$1" >/dev/null 2>&1; }

SUDO=""
if [ "$(id -u)" -ne 0 ]; then
  if have sudo; then SUDO="sudo"
  elif have doas; then SUDO="doas"
  fi
fi

# ---------------------------------------------------------------- OS
OS="$(uname -s)"
case "$OS" in
  Darwin) PLATFORM="macos" ;;
  Linux)  PLATFORM="linux" ;;
  *) fail "Unsupported OS: $OS (on Windows use install.ps1)" ;;
esac

# ---------------------------------------------------------------- Python
PY=""
for p in python3 python; do
  if have "$p" && "$p" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 6) else 1)' 2>/dev/null; then
    PY="$p"; break
  fi
done

# ---------------------------------------------------------------- package manager
PM=""
if [ "$PLATFORM" = "macos" ]; then
  if have brew; then
    PM="brew"
  else
    say "Homebrew is missing. Install it first from https://brew.sh then run this again."
    exit 1
  fi
else
  for m in pacman apt-get dnf zypper apk xbps-install emerge; do
    if have "$m"; then PM="$m"; break; fi
  done
fi

say "ggit installer"
say "  System:          $PLATFORM"
say "  Package manager: ${PM:-unknown}"
say "  Python:          ${PY:-missing}"
say ""

install_pkgs() {
  # $1 = git package, $2 = gh package, $3 = python package
  pk=""
  have git || pk="$pk $1"
  have gh  || pk="$pk $2"
  [ -n "$PY" ] || pk="$pk $3"
  [ -z "$pk" ] && return 0
  say "Installing:$pk"
  case "$PM" in
    brew)         brew install $pk ;;
    pacman)       $SUDO pacman -S --needed --noconfirm $pk ;;
    apt-get)      $SUDO apt-get update && $SUDO apt-get install -y $pk ;;
    dnf)          $SUDO dnf install -y $pk ;;
    zypper)       $SUDO zypper install -y $pk ;;
    apk)          $SUDO apk add $pk ;;
    xbps-install) $SUDO xbps-install -Sy $pk ;;
    emerge)       $SUDO emerge --noreplace $pk ;;
  esac
}

case "$PM" in
  brew)         install_pkgs git gh python3 ;;
  pacman)       install_pkgs git github-cli python ;;
  apt-get)      install_pkgs git gh python3 ;;
  dnf)          install_pkgs git gh python3 ;;
  zypper)       install_pkgs git gh python3 ;;
  apk)          install_pkgs git github-cli python3 ;;
  xbps-install) install_pkgs git github-cli python3 ;;
  emerge)       install_pkgs dev-vcs/git dev-util/github-cli dev-lang/python ;;
  *)
    say "Unknown package manager. Install these yourself, then run this again:"
    say "  git:         https://git-scm.com/downloads"
    say "  GitHub CLI:  https://github.com/cli/cli#installation"
    say "  Python 3:    https://www.python.org/downloads/"
    have git && have gh && [ -n "$PY" ] || exit 1
    ;;
esac

if [ -z "$PY" ]; then
  for p in python3 python; do have "$p" && PY="$p" && break; done
fi
[ -n "$PY" ] || fail "Python 3 is still missing. Get it from https://www.python.org/downloads/"
have gh || say "Note: GitHub CLI could not be installed automatically. See https://github.com/cli/cli#installation"

# ---------------------------------------------------------------- install g
if [ "$PM" = "pacman" ] && have makepkg && [ -f "$DIR/PKGBUILD" ]; then
  say "Arch detected: building a real pacman package."
  (cd "$DIR" && makepkg -si --noconfirm)
else
  TARGET="/usr/local/bin/g"
  $SUDO mkdir -p /usr/local/bin
  $SUDO install -m755 "$DIR/g.py" "$TARGET"
  # use the python we found, in case it is not called python3
  if [ "$PY" != "python3" ]; then
    $SUDO sed -i.bak "1s|.*|#!/usr/bin/env $PY|" "$TARGET" && $SUDO rm -f "$TARGET.bak"
  fi
fi

say ""
say "Done. Next steps:"
say "  gh auth login        (once, to connect GitHub)"
say "  g version"
