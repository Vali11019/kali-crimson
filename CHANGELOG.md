# Changelog

## 0.2.0 — Unreleased

Native Edition release candidate. No previous version tags exist; the original
SSH-only changes below are retained as the historical baseline. Version 0.2.0
marks the additive Native feature release; no tag or release has been published.

- Make Crimson Ghost the default on Windows SSH and Kali Native. It shows the
  user, host and directory on the first line, then `❯❯` (or `❯#` for root).
  The right prompt shows SSH or LOCAL, a clock and any nonzero exit status.
- Recognize both earlier bundled prompts in the SSH helper. Upgrade the previous
  Native prompt in place while preserving the original backup and supporting
  retry or removal after an interrupted upgrade.
- Integrate the visually tested Kali Rolling / XFCE 4.20 / QTerminal 2.4.0 exports.
- Add the portable Kali-Crimson QTermWidget 6 palette and minimal QTerminal settings:
  JetBrainsMono Nerd Font Mono 11, 5% transparency, 12px margin, #0D0D0D background.
- Unify Zsh SSH/LOCAL detection while preserving root styling, exit status, clock
  and the original Fastfetch banner. Resolve the session label without requiring
  PROMPT_SUBST and keep the Fastfetch path relative to the installed prompt.
- Add normal-user Linux installation/removal, pinned Nerd Fonts download,
  font cache refresh, per-user scheme discovery and conservative INI merging.
- Add a persistent backup journal, interrupted-install retries and restoration
  that preserves later unrelated edits; retain fonts and dependencies on removal.
- Preserve Windows Terminal assets and PowerShell scripts. Recognize the original
  managed SSH prompt during helper upgrades/removal; reject overlapping installers.
- Add bilingual installation, troubleshooting, compatibility and attribution docs,
  Native screenshot with network address redacted, and recovery fixture tests.
- Exclude original VM exports and temporary archives from release inputs while
  retaining the originals locally. Require LF for Linux scripts and configuration.

## Initial SSH Edition — previously Unreleased

- Exported the verified Student@Kali profile and Crimson Operations palette.
- Added a Windows Terminal fragment installer with configurable SSH destination and local PNG.
- Added the SSH-only Zsh prompt and original Fastfetch banner with the built-in Kali logo.
- Added Kali install and uninstall commands with Zsh startup file backups.
