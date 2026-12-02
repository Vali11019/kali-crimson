#!/usr/bin/env python3
"""Install or remove the Crimson SSH theme for the current Zsh user."""

import argparse
import os
from pathlib import Path
import stat
import subprocess
import tempfile


BUNDLE = Path(__file__).resolve().parent.parent / "kali"
FILES = ("crimson.zsh", "fastfetch/crimson.jsonc")
BEGIN = b"# >>> kali-crimson >>>"
END = b"# <<< kali-crimson <<<"
BLOCK = (
    b"\n" + BEGIN
    + b'\n[[ ! -r "$HOME/.local/share/kali-crimson/crimson.zsh" ]] || '
    b'source "$HOME/.local/share/kali-crimson/crimson.zsh"\n'
    + END + b"\n"
)


def read_regular(path):
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise RuntimeError(f"Expected a regular file at {path}")
    return path.read_bytes() if path.exists() else None


def update_zshrc(path, original, updated):
    mode = stat.S_IMODE(path.stat().st_mode) if original is not None else 0o600
    if original is not None:
        with tempfile.NamedTemporaryFile(
            prefix=".zshrc.kali-crimson.", suffix=".bak", dir=path.parent, delete=False
        ) as backup:
            backup.write(original)
        print(f"Backup: {backup.name}")
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temporary:
        temporary.write(updated)
    temporary_path = Path(temporary.name)
    try:
        temporary_path.chmod(mode)
        if read_regular(path) != original:
            raise RuntimeError(f"{path} changed during the operation. Try again.")
        temporary_path.replace(path)
    finally:
        temporary_path.unlink(missing_ok=True)


def run(action, zshrc):
    if os.geteuid() == 0:
        raise RuntimeError("Run as the account that uses the theme, without sudo.")
    target = Path.home() / ".local/share/kali-crimson"
    if target.is_symlink() or (target / "fastfetch").is_symlink():
        raise RuntimeError(f"Unexpected symbolic link in {target}")
    original = read_regular(zshrc)
    contents = original or b""
    has_block = contents.count(BLOCK) == 1
    if contents.count(BEGIN) != int(has_block) or contents.count(END) != int(has_block):
        raise RuntimeError(f"Unexpected Crimson marker in {zshrc}. Inspect it manually.")
    if action == "install" and not has_block:
        if b"CRIMSON_BANNER_SHOWN" in contents or b"# KALI CRIMSON OPERATIONS" in contents:
            raise RuntimeError(f"Existing Crimson setup in {zshrc}. Keep it or back it up and remove its old block first.")
        if not zshrc.parent.is_dir():
            raise RuntimeError(f"Create the Zsh configuration directory first: {zshrc.parent}")

    files = [(target / name, (BUNDLE / name).read_bytes()) for name in FILES]
    for path, expected in files:
        current = read_regular(path)
        if current is not None and current != expected:
            raise RuntimeError(f"Local changes in {path}. Back up the file and resolve the conflict first.")

    if action == "install":
        subprocess.run(["zsh", "-n", str(BUNDLE / FILES[0])], check=True)
        for path, expected in files:
            path.parent.mkdir(parents=True, exist_ok=True)
            if not path.exists():
                with path.open("xb") as installed:
                    installed.write(expected)
        if not has_block:
            update_zshrc(zshrc, original, contents + BLOCK)
        print("Installed. Open a new SSH session.")
    else:
        if has_block:
            update_zshrc(zshrc, original, contents.replace(BLOCK, b"", 1))
        for path, _ in files:
            path.unlink(missing_ok=True)
        for directory in (target / "fastfetch", target):
            if directory.is_dir() and not any(directory.iterdir()):
                directory.rmdir()
        print("Removed. Open a new SSH session.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("install", "uninstall"))
    parser.add_argument("--zshrc", type=Path, default=Path(os.environ.get("ZDOTDIR") or Path.home()) / ".zshrc")
    args = parser.parse_args()
    try:
        run(args.action, args.zshrc.expanduser())
    except (OSError, RuntimeError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{error}\n")
