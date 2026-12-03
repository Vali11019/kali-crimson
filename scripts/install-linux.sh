#!/usr/bin/env bash
# Kali Crimson Native Edition. Run as the desktop user, never with sudo.
set -euo pipefail
trap 'printf "[!] Installation stopped at line %s. Any saved backup is retained.\n" "$LINENO" >&2' ERR
if (( EUID == 0 )); then
    printf '[!] Run this script as your normal desktop account, without sudo.\n' >&2
    exit 1
fi
if [[ $(uname -s) != Linux ]]; then
    printf '[!] Native Edition requires Linux.\n' >&2
    exit 1
fi
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
for variable in XDG_CONFIG_HOME XDG_DATA_HOME XDG_STATE_HOME; do
    value=${!variable:-}
    if [[ -n $value && $value != /* ]]; then
        printf '[!] %s must be an absolute directory.\n' "$variable" >&2
        exit 1
    fi
done
printf '[1/5] Checking dependencies...\n'
missing=()
for command in python3 zsh fastfetch qterminal fc-list fc-cache curl unzip pgrep; do
    command -v "$command" >/dev/null 2>&1 || missing+=("$command")
done
if (( ${#missing[@]} )); then
    printf '[!] Missing commands: %s\n' "${missing[*]}" >&2
    printf 'On Kali: sudo apt update && sudo apt install python3 zsh fastfetch qterminal fontconfig curl unzip procps\n' >&2
    exit 1
fi
if pgrep -u "$UID" -x qterminal >/dev/null; then
    printf '[!] Close all QTerminal windows; run this from another terminal or a TTY.\n' >&2
    exit 1
fi
zsh -n "$repo/kali/crimson.zsh"
printf '[2/5] Detecting QTermWidget color scheme location...\n'
# Detect the QTermWidget 6 system installation. QTerminal 2.4 adds
# GenericDataLocation/qterminal/color-schemes to the widget's custom paths.
found=false
IFS=: read -r -a data_roots <<< "${XDG_DATA_DIRS:-/usr/local/share:/usr/share}"
for root in "${data_roots[@]}"; do
    if [[ -d "$root/qtermwidget6/color-schemes" ]]; then
        found=true
        break
    fi
done
if [[ $found != true ]]; then
    printf '[!] QTermWidget 6 color schemes not found. This edition targets QTerminal 2.4 / QTermWidget 6.\n' >&2
    exit 1
fi
scheme_dir="${XDG_DATA_HOME:-$HOME/.local/share}/qterminal/color-schemes"
printf '[3/5] Checking JetBrainsMono Nerd Font Mono...\n'
if ! fc-list --format='%{family}\n' | grep -Fx 'JetBrainsMono Nerd Font Mono' >/dev/null; then
    # Fixed upstream release; install only Mono TTFs to a dedicated user folder.
    font_dir="${XDG_DATA_HOME:-$HOME/.local/share}/fonts/kali-crimson"
    if [[ -L "$font_dir" ]]; then
        printf '[!] Refusing symlinked font directory.\n' >&2
        exit 1
    fi
    temporary=$(mktemp -d)
    trap 'rm -f -- "$temporary/JetBrainsMono.zip"; rmdir -- "$temporary"' EXIT
    curl --fail --location --proto '=https' --tlsv1.2 --retry 3 \
        'https://github.com/ryanoasis/nerd-fonts/releases/download/v3.4.0/JetBrainsMono.zip' \
        --output "$temporary/JetBrainsMono.zip"
    mkdir -p -- "$font_dir"
    # No recursive extraction, and never overwrite pre-existing font files.
    while IFS= read -r member; do
        [[ $member == JetBrainsMonoNerdFontMono-*.ttf ]] || continue
        [[ $member != */* && $member != *\\* ]] || continue
        if [[ ! -e "$font_dir/$member" && ! -L "$font_dir/$member" ]]; then
            unzip -p "$temporary/JetBrainsMono.zip" "$member" > "$font_dir/$member"
        fi
    done < <(unzip -Z1 "$temporary/JetBrainsMono.zip")
fi
fc-cache -f
if ! fc-list --format='%{family}\n' | grep -Fx 'JetBrainsMono Nerd Font Mono' >/dev/null; then
    printf '[!] Font family is still unavailable. Check fontconfig and retry.\n' >&2
    exit 1
fi
printf '[4/5] Backing up and merging Native settings...\n'
python3 "$repo/scripts/kali-crimson.py" install --native --scheme-dir "$scheme_dir" "$@"
printf '[5/5] Complete.\n'
printf 'Open QTerminal with Zsh (run zsh, or use chsh -s "$(command -v zsh)" and log in again).\n'
printf 'Expected: Kali-Crimson, JetBrainsMono Nerd Font Mono 11, transparency 5%%, margin 12px.\n'
printf 'Enable the XFCE compositor for transparency. No background image is installed.\n'
printf 'If switching from a manual Crimson setup, remove its old source/banner block first.\n'
