# Native Edition release validation

Release candidate: **0.2.0 (unreleased)**. No commits, tags, pushes or release
publication were performed during integration.

## Crimson Ghost validation

The maintainer manually verified the prompt in Windows SSH and Kali Native
QTerminal, including session detection, the clock, `EXIT:1`, `EXIT:130` and
clearing the status after a successful command. The existing screenshots show
the previous prompt.

The Windows host passed all 16 Python filesystem tests, Bash syntax checks for
both Linux entry points, Python AST parsing, Windows PowerShell parser checks,
JSON/JSONC and INI parsing, local Markdown link checks, LF checks and
`git diff --check`. The installer tests use temporary directories and mock
Linux UID checks and the SSH helper's Zsh invocation.

Upgrade fixtures cover both earlier prompt fingerprints in the SSH helper and
the previous Unified prompt in Native. The Native cases check original backup
restoration, local prompt edit protection and retry or removal when interrupted
before or after replacing the prompt.

Live root rendering, `zsh -n` and end-to-end installer upgrade and recovery on
Kali remain outstanding. To check the root indicator, source the candidate
prompt in a clean interactive root Zsh with `PROMPT_SUBST` disabled and verify
`❯#` on line two. The root installer rejection covered by the Python suite
exercises a separate code path.

## Earlier Native integration checks

Executed on Windows with Python 3.14.4 and Git Bash:

- Bash syntax checks for both Linux scripts (`bash -n`).
- Python AST parsing and 12 temporary-filesystem recovery tests. Linux UID checks
  and Zsh invocation are mocked in these tests; they do not execute a Linux
  installation or validate Zsh syntax.
- Recovery cases: repeat install/removal, original file restoration, later edits,
  interrupted writes and retry, missing backup, absent original files, pre-existing
  scheme restoration, edited theme retention, malformed INI, root rejection,
  overlapping installer rejection and shell-only helper integration.
- JSON parsing of all bundled JSON/JSONC (the current JSONC file is strict JSON).
- Case-sensitive INI parsing of the scheme and minimal QTerminal settings.
- PowerShell parser checks on both Windows scripts. PowerShell 7 application
  behavior was not rerun; the existing scripts and Windows assets are unchanged.
- Local Markdown link checks, Linux LF checks, diff whitespace checks, export
  comparison, portable configuration path review and release-input secret scan.
- Both screenshots inspected; the Native NETWORK value was redacted. The original
  image is retained with the ignored VM exports. No generative reconstruction was
  used for the screenshot.

The original Fastfetch configuration and exported palette are unchanged. Only
eight QTerminal appearance keys are distributed. Bookmarks paths, geometry,
serialized state, sessions and shortcuts from the VM export are excluded.
Unrelated user settings are preserved during merging.

Git Bash syntax and Python recovery tests initially hit Windows sandbox access
restrictions; they were rerun successfully with the approved elevated tool access.
That tool access does not change the installer's normal-user requirement.

## Backup and compatibility review

The private JSON journal stores original bytes and expected installed contents
before mutations. Writes use same-directory temporary files and atomic replacement.
On retry, a file must match its original or installed contents. On removal, whole
files are restored only if unchanged; otherwise the QTerminal keys and exact Zsh
block are restored conservatively. Changed managed files and unresolved backups
remain for review. No broad or recursive deletion is used by either installer.
Fonts and packages are retained. Run only one installer/uninstaller at a time.

The original SSH and Unified prompt fingerprints are recognized by the SSH helper
for upgrades and removal. The Native installer records both prompt versions
in its existing journal during a managed prompt upgrade and retains the
original restoration data.
Windows Terminal configuration remains independent. The Linux entry points reject
root, require QTerminal to be closed and detect a QTermWidget 6 system data directory
before installing into QTerminal's per-user XDG scheme namespace. The exported
setting names target QTerminal 2.4.0 / QTermWidget 6; installed application discovery
and rendering still need the following VM checks.

Upstream source review verified QTerminal 2.4.0's `MainWindow::setupCustomDirs()`:
it adds `GenericDataLocation/qterminal/color-schemes` to QTermWidget's custom paths.
The installer therefore detects the system `qtermwidget6/color-schemes` directory
but writes the scheme into `$XDG_DATA_HOME/qterminal/color-schemes`. QTermWidget
does not automatically discover a per-user `qtermwidget6` directory. References:
[QTerminal 2.4.0](https://github.com/lxqt/qterminal/blob/2.4.0/src/mainwindow.cpp),
[property keys](https://github.com/lxqt/qterminal/blob/2.4.0/src/properties.cpp),
[QTermWidget path helper](https://github.com/lxqt/qtermwidget/blob/2.3.0/lib/tools.cpp).
These source checks verify conventions, not the installed VM binaries.

Both Linux scripts have Git index mode 100755.

## Remaining manual VMware tests

1. Snapshot the reference VM. Clone the candidate into a path containing spaces.
   Close QTerminal; run installation from a TTY or another terminal as a normal user.
2. Test both an already installed Mono font and the missing-font download path.
   Confirm `fc-match 'JetBrainsMono Nerd Font Mono'`, upstream download availability,
   font licensing, and cache refresh. Network failure must stop with a clear error.
3. Run `zsh -n kali/crimson.zsh` and use Fastfetch to parse/render its configuration.
   Verify root styling, banner guard and nested interactive shells.
4. Confirm scheme discovery and exact QTerminal appearance: font 11, background
   #0D0D0D, margin 12px, transparency 5%, no terminal image. Check XFCE compositing
   and compare against the reference screenshot.
5. Install twice and compare the backup and source block. Test default and custom
   absolute XDG directories and ZDOTDIR / `--zshrc` paths containing spaces.
6. Preserve representative shortcuts, bookmarks, geometry and unrelated shell
   settings. Edit a non-theme setting and one managed setting after installation;
   uninstall twice and verify only unchanged managed values are restored.
7. Upgrade an installed Unified prompt to Crimson Ghost. Interrupt an upgrade
   after the journal is saved, then retry and uninstall. Test no original config,
   an existing scheme, missing backup, edited managed files, malformed INI and
   symlinked paths. Inspect file modes on Linux.
8. Confirm root invocation and open-QTerminal invocation are rejected, pre-existing
   packages/fonts survive uninstall, and no services or desktop packages appear.
9. After approval and commit, inspect a fresh Git checkout/archive: both shell
   scripts must have mode 100755 and LF; VM exports, private data and staging
   archives must be absent. External documentation links have not been HTTP-tested.

These installer and runtime checks remain outstanding on the reference VM.

## Reproduce host checks

```bash
bash -n scripts/install-linux.sh
bash -n scripts/uninstall-linux.sh
zsh -n kali/crimson.zsh
python3 -m unittest discover -s tests -v
git diff --check
```

Use a Python environment with the standard library; no test dependencies are
required. The tests use temporary directories and never change the real desktop.
