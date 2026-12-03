#!/usr/bin/env bash
set -euo pipefail
if (( EUID == 0 )); then
    printf '[!] Run as your normal desktop account, without sudo.\n' >&2
    exit 1
fi
if [[ $(uname -s) != Linux ]]; then
    printf '[!] Native Edition requires Linux.\n' >&2
    exit 1
fi
for command in python3 pgrep; do
    if ! command -v "$command" >/dev/null 2>&1; then
        printf '[!] Required command missing: %s\n' "$command" >&2
        exit 1
    fi
done
if pgrep -u "$UID" -x qterminal >/dev/null; then
    printf '[!] Close all QTerminal windows before restoring settings.\n' >&2
    exit 1
fi
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
python3 "$repo/scripts/kali-crimson.py" uninstall --native "$@"
printf 'Open a new Zsh session. Dependencies and fonts have been retained.\n'
