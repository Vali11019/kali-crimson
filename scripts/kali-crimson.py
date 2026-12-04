#!/usr/bin/env python3
"""Install or remove the Crimson shell theme and optional Native settings."""

import argparse
import base64
import configparser
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import tempfile


BUNDLE = Path(__file__).resolve().parent.parent / "kali"
FILES = ("crimson.zsh", "fastfetch/crimson.jsonc")
# Earlier tracked prompt versions that the SSH helper can replace or remove.
LEGACY_PROMPT_SHA256 = {
    "43d9064f83a4acdbdaf7a8aa15f83e668313c3b4439c29f0789e01f87a0a743a",  # SSH-only
    "dfbfe2a879de650c0aef23a80211e1bd6e7c1fe0149e7f485337e9fb30c2da8a",  # Unified
}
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
    native_backup = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state") / "kali-crimson/native.json"
    if native_backup.exists():
        raise RuntimeError("Native Edition is managed by the Linux scripts. Use uninstall-linux.sh before switching installers.")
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
        known_legacy = (
            path.name == FILES[0]
            and current is not None
            and hashlib.sha256(current).hexdigest() in LEGACY_PROMPT_SHA256
        )
        if current is not None and current != expected and not known_legacy:
            raise RuntimeError(f"Local changes in {path}. Back up the file and resolve the conflict first.")

    if action == "install":
        subprocess.run(["zsh", "-n", str(BUNDLE / FILES[0])], check=True)
        for path, expected in files:
            path.parent.mkdir(parents=True, exist_ok=True)
            if path.exists() and read_regular(path) != expected:
                atomic_write(path, expected)
            elif not path.exists():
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


def ini_values(data):
    """Read Qt INI without changing case, interpolation, or unrelated lines."""
    parser = configparser.ConfigParser(interpolation=None, strict=True)
    parser.optionxform = str
    parser.read_string(data.decode("utf-8"))
    return dict(parser.items("General")) if parser.has_section("General") else {}


def patch_ini(data, changes):
    lines = data.decode("utf-8").splitlines(keepends=True)
    section = None
    seen = set()
    result = []
    for line in lines:
        match = re.match(r"\s*\[([^]]+)\]", line)
        if match:
            if section == "General":
                for key, value in changes.items():
                    if key not in seen and value is not None:
                        result.append(f"{key}={value}\n")
                seen.update(changes)
            section = match[1]
        key_match = re.match(r"\s*([^=;#\s]+)\s*=", line)
        if section == "General" and key_match and key_match[1] in changes:
            key = key_match[1]
            seen.add(key)
            if changes[key] is not None:
                result.append(f"{key}={changes[key]}\n")
        else:
            result.append(line)
    missing = {key: value for key, value in changes.items() if key not in seen and value is not None}
    if missing:
        if result and not result[-1].endswith("\n"):
            result[-1] += "\n"
        if section != "General":
            result.append("\n[General]\n")
        result.extend(f"{key}={value}\n" for key, value in missing.items())
    return "".join(result).encode("utf-8")


def atomic_write(path, data):
    read_regular(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    mode = stat.S_IMODE(path.stat().st_mode) if path.exists() else 0o600
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        stream.write(data)
    temporary = Path(stream.name)
    try:
        temporary.chmod(mode)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def native(action, zshrc, scheme_dir):
    """Journal before writing; restore only values still owned by this install."""
    if os.geteuid() == 0:
        raise RuntimeError("Run as your normal desktop account, without sudo.")
    config = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    state_dir = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state") / "kali-crimson"
    state_path = state_dir / "native.json"
    target = Path.home() / ".local/share/kali-crimson"
    qterminal = config / "qterminal.org/qterminal.ini"
    scheme = scheme_dir / "Kali-Crimson.colorscheme"
    # Reject symlinked parent directories as well as files, including on retry.
    def safe(path):
        if not path.is_absolute():
            raise RuntimeError(f"Expected an absolute path: {path}")
        for parent in (path, *path.parents):
            if parent.is_symlink():
                raise RuntimeError(f"Refusing symbolic link: {parent}")
        read_regular(path)

    safe(state_path)
    raw_state = read_regular(state_path)
    if raw_state is not None:
        state = json.loads(raw_state)
        if state.get("version") != 1:
            raise RuntimeError("Unsupported Native backup version. Preserve the backup and inspect it.")
    elif action == "uninstall":
        print("No Native installation backup found; nothing removed.")
        return
    else:
        files = {str(target / name): (BUNDLE / name).read_bytes() for name in FILES}
        files[str(scheme)] = (BUNDLE / "qterminal/Kali-Crimson.colorscheme").read_bytes()
        contents = read_regular(zshrc) or b""
        if BEGIN in contents or END in contents or b"CRIMSON_BANNER_SHOWN" in contents or b"# KALI CRIMSON OPERATIONS" in contents:
            raise RuntimeError("Existing Crimson Zsh setup detected. Uninstall the SSH helper or back up and remove the manual block before switching editions.")
        if target.exists() and any(target.iterdir()):
            raise RuntimeError(f"Existing theme at {target}; uninstall the previous edition first.")
        files[str(zshrc)] = contents + BLOCK
        original_ini = read_regular(qterminal) or b""
        settings = ini_values((BUNDLE / "qterminal/qterminal.ini").read_bytes())
        ini_values(original_ini)  # Validate before backing up or modifying anything.
        files[str(qterminal)] = patch_ini(original_ini, settings)
        state = {"version": 1, "files": {}, "qterminal": str(qterminal), "zshrc": str(zshrc), "settings": settings}
        for name, installed in files.items():
            path = Path(name)
            safe(path)
            original = read_regular(path)
            state["files"][name] = {
                "before": None if original is None else base64.b64encode(original).decode("ascii"),
                "installed": base64.b64encode(installed).decode("ascii"),
            }
        # This persistent, private journal is also the backup. Keep it on partial failure.
        atomic_write(state_path, (json.dumps(state, indent=2) + "\n").encode())
        print(f"Backup: {state_path}")
    prompt = target / FILES[0]
    prompt_record = state["files"].get(str(prompt))
    if action == "install" and prompt_record is not None and "previous" not in prompt_record:
        installed = base64.b64decode(prompt_record["installed"])
        expected = (BUNDLE / FILES[0]).read_bytes()
        if installed != expected and hashlib.sha256(installed).hexdigest() in LEGACY_PROMPT_SHA256:
            safe(prompt)
            before = prompt_record["before"]
            before = None if before is None else base64.b64decode(before)
            if read_regular(prompt) not in (before, installed):
                raise RuntimeError(f"Changed since backup: {prompt}. Uninstall or resolve the conflict first.")
            # Record both versions before replacing the prompt so retry and removal
            # can handle an interruption on either side of the file write.
            prompt_record["previous"] = prompt_record["installed"]
            prompt_record["installed"] = base64.b64encode(expected).decode("ascii")
            atomic_write(state_path, (json.dumps(state, indent=2) + "\n").encode())

    conflicts = []
    for name, record in state["files"].items():
        path = Path(name)
        safe(path)
        before = None if record["before"] is None else base64.b64decode(record["before"])
        installed = base64.b64decode(record["installed"])
        managed = [installed]
        if name == str(prompt) and "previous" in record:
            managed.append(base64.b64decode(record["previous"]))
        current = read_regular(path)
        if action == "install":
            if current != before and current not in managed:
                raise RuntimeError(f"Changed since backup: {path}. Uninstall or resolve the conflict first.")
            if current != installed:
                atomic_write(path, installed)
                print(f"Installed: {path}")
            continue
        if current == before:
            continue
        if current in managed:
            if before is None:
                path.unlink()
            else:
                atomic_write(path, before)
        elif current is None:
            conflicts.append(name)
        elif name == state["qterminal"]:
            values = ini_values(current)
            old_values = ini_values(before or b"")
            changes = {key: old_values.get(key) for key, value in state["settings"].items() if values.get(key) == value}
            atomic_write(path, patch_ini(current, changes))
            # Keep the backup for inspection of intentional user edits.
            conflicts.append(name)
        elif name == state["zshrc"] and current.count(BLOCK) == 1:
            atomic_write(path, current.replace(BLOCK, b"", 1))
            conflicts.append(name)
        else:
            conflicts.append(name)
    if action == "uninstall":
        if conflicts:
            print("Preserved changed files and backup (safe to retry): " + ", ".join(conflicts))
        else:
            state_path.unlink()
            print("Native settings restored. Fonts and dependencies retained.")
    else:
        if prompt_record is not None and "previous" in prompt_record:
            del prompt_record["previous"]
            atomic_write(state_path, (json.dumps(state, indent=2) + "\n").encode())
        print("Native settings installed. Close QTerminal before reinstalling or uninstalling.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("install", "uninstall"))
    parser.add_argument("--zshrc", type=Path, default=Path(os.environ.get("ZDOTDIR") or Path.home()) / ".zshrc")
    parser.add_argument("--native", action="store_true", help="Manage Native settings with persistent backups")
    parser.add_argument("--scheme-dir", type=Path, default=Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share") / "qterminal/color-schemes")
    args = parser.parse_args()
    try:
        if args.native:
            native(args.action, args.zshrc.expanduser().absolute(), args.scheme_dir.expanduser().absolute())
        else:
            run(args.action, args.zshrc.expanduser())
    except (OSError, ValueError, configparser.Error, RuntimeError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{error}\n")
