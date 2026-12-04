# Kali Crimson

[Tiếng Việt](README.vi.md)

A Crimson terminal theme with two editions sharing a Zsh prompt and Fastfetch banner.

Both editions use **Crimson Ghost** by default:

```text
kali@kali :: ~
❯❯
```

The right prompt displays `● SSH` or `● LOCAL` and a 24-hour clock (`HH:MM:SS`).
It shows `EXIT:<code>` after a failed command and clears it after a successful one.
Root uses `❯#`. The screenshots below show the previous prompt.

## Windows SSH Edition

**Student@Kali** uses Windows Terminal, the **Crimson Operations** palette, JetBrainsMono Nerd Font at 14 pt, and a crimson cursor and tab. An optional local PNG serves as icon and bottom-right watermark with uniform scaling and 25% opacity.

![Windows SSH Edition](screenshots/terminal-preview.png)

Install Windows Terminal, PowerShell 7, the OpenSSH client, and JetBrainsMono Nerd Font. Run from the repository root in PowerShell 7, replacing the sample destination:

```powershell
./scripts/install-windows.ps1 -SshUser student -SshHost kali.example -AssetPath './kali-red-sticker-empty.png'
```

The PNG is supplied separately. Omit `-AssetPath` for no image. Restart Terminal and open **Student@Kali**. The installer adds a per-user JSON fragment and stops on duplicate profiles or schemes in standard settings files. Keep an existing working manual profile, or resolve its duplicate before installing. Add `-WhatIf` to preview installation or removal.

On the Kali SSH host, install Zsh, Python 3 and Fastfetch, use Zsh as your interactive shell, then run from this repository:

```bash
python3 scripts/kali-crimson.py install
# Remove the remote shell theme:
python3 scripts/kali-crimson.py uninstall
```

This existing shell-only helper backs up the startup file beside it and installs under `~/.local/share/kali-crimson`. It stops if installed theme files have local changes. Pass `--zshrc '/absolute/path/.zshrc'` to both commands for a custom startup location; otherwise it honors `ZDOTDIR`. Back up and remove old manual Crimson blocks before switching to an installer. Reconnect over SSH for the banner.

Remove the Windows fragment separately:

```powershell
./scripts/uninstall-windows.ps1
```

Terminal may retain user overrides: manage them in Settings. See [Windows Terminal fragments](https://learn.microsoft.com/en-us/windows/terminal/json-fragment-extensions).

## Kali Linux Native Edition

The reference environment is Kali Rolling, XFCE 4.20, QTerminal 2.4.0, QTermWidget 6 and Zsh. Native uses **Kali-Crimson**, background `#0D0D0D`, JetBrainsMono Nerd Font Mono 11, transparency 5% and margin 12px. No terminal background image is installed. The desktop wallpaper can show through transparency.

![Kali Native Edition; network row redacted](screenshots/kali-native-preview.png)

### Requirements and installation

Run as your normal desktop user, never as root or with `sudo bash`. Close **all QTerminal windows** first; use another terminal or a TTY so QTerminal cannot overwrite the merged settings on exit.

```bash
sudo apt update
sudo apt install python3 zsh fastfetch qterminal fontconfig curl unzip procps
git clone https://github.com/Vali11019/kali-crimson
cd kali-crimson
bash scripts/install-linux.sh
```

Use an existing checkout instead of cloning if you already have one. The installer checks dependencies and QTermWidget 6 data directories. It installs missing Mono fonts from the fixed Nerd Fonts v3.4.0 GitHub release into the per-user font directory, refreshes the font cache, installs the color scheme into `$XDG_DATA_HOME/qterminal/color-schemes` (default `~/.local/share`), and merges only the eight bundled QTerminal appearance settings. Internet access to GitHub is needed only when the font is missing. No system files, desktop environments or services are installed by the script; `sudo` is used only for the explicit package commands above.

The shared prompt and Fastfetch config live in `~/.local/share/kali-crimson`. A single marked source block is appended to `.zshrc`; unrelated contents remain. `ZDOTDIR` and `--zshrc '/absolute/path with spaces/.zshrc'` are supported. QTerminal uses `$XDG_CONFIG_HOME/qterminal.org/qterminal.ini` (default `~/.config`). Set XDG paths to absolute directories and use the same environment when uninstalling. Symlinked managed paths are rejected; use regular configuration files.

The private backup journal is `$XDG_STATE_HOME/kali-crimson/native.json` (default `~/.local/state`). It stores original bytes and installed values before changes, supports retry after interruption, and is not replaced on repeated installs. Keep this backup until removal. Before switching from the shell-only helper, run its uninstall command; the two installers must not manage the same theme simultaneously.

Open QTerminal and run `zsh`. To make Zsh your login shell, run `chsh -s "$(command -v zsh)"`, then log out and in. The installer does not change your login shell. Enable XFCE compositing for transparency.

### Uninstallation

Close QTerminal and run as the same normal account, with the same XDG environment:

```bash
bash scripts/uninstall-linux.sh
```

Original files are restored when they still match the installed version. If you changed settings afterward, the uninstaller restores only unchanged Crimson keys and removes only its exact Zsh block; unrelated edits remain. Edited theme files are retained for inspection. The backup remains when conflicts exist, so repeated removal is safe. Missing backups cause a clear no-op, never guessed deletion. Fonts and packages are retained, including those installed by this script. Empty directories may remain.

If a retained backup blocks reinstallation after removal, compare its originals with your current files, resolve edited managed files, and archive the journal outside its active location before a fresh installation. Never delete the backup before recovering anything needed.

## Features

- Crimson Ghost uses Zsh prompt escapes and resolves the session label at startup, so it works with `PROMPT_SUBST` disabled.
- Original Crimson palette, built-in Kali Fastfetch logo and one banner per inherited shell environment.
- Per-user installation, marked Zsh integration and conservative restoration.
- Windows fragment installation remains independent of Native QTerminal settings.

## Troubleshooting and compatibility

- **Missing glyphs:** select the exact font family for your edition and restart the terminal after `fc-cache -f` on Linux.
- **Theme overwritten:** close QTerminal before running either Linux script. Its in-memory settings otherwise win on exit.
- **Prompt replaced or banner duplicated:** inspect later prompt plugins and old manual Fastfetch/Crimson commands in `.zshrc`. Keep one Crimson source block. Nested shells inherit the banner guard; open a new terminal to see it again.
- **No transparency:** enable the XFCE compositor. Remote rendering, graphics drivers and compositor settings can affect results.
- **No scheme directory:** the Native installer targets QTermWidget 6. QTermWidget 5, nonstandard builds, sandboxed packages, other terminals and non-XFCE desktops need manual adaptation. It does not fall back silently to an older Qt directory.
- **Backup missing/edited files:** retain the journal and resolve conflicts manually. Do not run broad deletion commands. Close the terminal before restoring a backup.
- **Fastfetch errors:** use a current Kali Rolling package; module support can differ on other distributions. The NETWORK module displays live addresses: redact network and identifying system details before sharing screenshots.

To upgrade an existing managed installation, rerun the install command for your edition. The installers recognize the previous bundled prompts and protect locally edited files. Native retains the original settings in its recovery journal.

See [VALIDATION.md](VALIDATION.md) for completed checks and remaining VMware tests. Windows requires PowerShell 7 and Windows Terminal JSON fragment support. The prompt requires Zsh. Root styling applies when root explicitly sources the theme; the installers never modify root's configuration.

## Repository structure

```text
kali/
  crimson.zsh
  fastfetch/crimson.jsonc
  qterminal/Kali-Crimson.colorscheme
  qterminal/qterminal.ini
scripts/
  kali-crimson.py
  install-windows.ps1
  uninstall-windows.ps1
  install-linux.sh
  uninstall-linux.sh
screenshots/
  terminal-preview.png
  kali-native-preview.png
windows/
  color-scheme.json
  profile.json
```

Original VM exports and temporary archives are retained locally but ignored by Git. They are not release inputs. The canonical distributable configurations are under `kali/`.

## License and attribution

[MIT](LICENSE) covers original code, configuration and documentation. [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono) and [Nerd Fonts](https://github.com/ryanoasis/nerd-fonts) have their own licenses (JetBrains Mono: SIL Open Font License 1.1); the font download is separate from this repository. [Fastfetch](https://github.com/fastfetch-cli/fastfetch) supplies the built-in Kali logo; [QTerminal](https://github.com/lxqt/qterminal) and [QTermWidget](https://github.com/lxqt/qtermwidget) remain separately licensed dependencies. Kali names and logos belong to their respective owners. The optional Windows PNG is supplied separately; MIT does not cover artwork visible in previews or the Native desktop wallpaper.
