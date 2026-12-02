# Kali Crimson

[Tiếng Việt](README.vi.md)

The **Student@Kali** Windows Terminal SSH profile uses the **Crimson Operations** palette, JetBrainsMono Nerd Font at 14 pt, and a crimson cursor and tab. An optional local PNG serves as both icon and watermark, aligned bottom-right with uniform scaling and 25% opacity.

![Student@Kali SSH terminal with Crimson prompt and Fastfetch banner](screenshots/terminal-preview.png)

The bundled preview includes an optional local icon and watermark. The source artwork is separate from the MIT-licensed theme.

## Windows

Install Windows Terminal, PowerShell 7, the OpenSSH client, and JetBrainsMono Nerd Font. Run these commands in PowerShell 7 from the repository root. Replace the sample SSH destination with your login and host.

```powershell
./scripts/install-windows.ps1 -SshUser student -SshHost kali.example -AssetPath './kali-red-sticker-empty.png'
```

The image is optional. Omit `-AssetPath` for a profile without an image. Open **Student@Kali** in the Windows Terminal dropdown after restarting the app. The installer adds a per-user JSON fragment and stops if it detects a duplicate in the standard Terminal settings files. If you already use the original profile, keep using it. Add `-WhatIf` to preview either operation.

```powershell
./scripts/uninstall-windows.ps1
```

When Terminal has saved overrides for the fragment profile, manage those through the Terminal settings UI. [Windows Terminal JSON fragment documentation](https://learn.microsoft.com/en-us/windows/terminal/json-fragment-extensions)

## Kali

From the repository root on Kali, run as your normal account. Install Zsh, Python 3 and Fastfetch first. Zsh must be your interactive shell for the SSH profile.

```bash
python3 scripts/kali-crimson.py install
```

The installer adds a marked source block to your Zsh startup file and creates a backup beside it. It puts the prompt and Fastfetch config under `~/.local/share/kali-crimson`. Keep the original manual Crimson setup if you already have it. To switch to the installer, first back up your startup file and remove the old Crimson block.

Reconnect over SSH to see the prompt and banner. Fastfetch uses its built-in Kali logo. The `NETWORK` row shows live interface information, so redact it along with identifying system details in shared screenshots.

```bash
python3 scripts/kali-crimson.py uninstall
```

Uninstall removes the marked block and the installed theme files. It stops if it detects local changes to those files. If Zsh reads its startup file from a different location, pass `--zshrc /path/to/.zshrc` to both commands.

## License and media

The MIT license covers original repository code, configuration and documentation. Obtain the PNG separately and supply its path at install time. The MIT license does not cover the artwork visible in the preview.
