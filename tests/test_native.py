"""Filesystem recovery tests; these do not claim a Linux desktop install test."""
import base64
import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("crimson", Path(__file__).parents[1] / "scripts/kali-crimson.py")
crimson = importlib.util.module_from_spec(spec)
spec.loader.exec_module(crimson)

FIXTURES = Path(__file__).parent / "fixtures"
UNIFIED_PROMPT = (FIXTURES / "unified-crimson.zsh").read_bytes()


class NativeRecovery(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="crimson space ")
        self.addCleanup(self.temp.cleanup)
        self.home = Path(self.temp.name)
        self.zshrc = self.home / "custom shell/.zshrc"
        self.zshrc.parent.mkdir()
        self.zshrc.write_bytes(b"# existing settings\nexport EDITOR=vim\n")
        self.config = self.home / "config/qterminal.org/qterminal.ini"
        self.config.parent.mkdir(parents=True)
        self.original = b"[General]\nfontSize=14\ncolorScheme=Old\nMenuVisible=false\n\n[Shortcuts]\nCopy=Ctrl+C\n"
        self.config.write_bytes(self.original)
        self.scheme = self.home / "data/qterminal/color-schemes"
        self.journal = self.home / "state/kali-crimson/native.json"
        self.enterContext(patch.object(Path, "home", return_value=self.home))
        self.enterContext(patch.object(crimson.os, "geteuid", return_value=1000, create=True))
        self.enterContext(patch.dict(os.environ, {
            "XDG_CONFIG_HOME": str(self.home / "config"),
            "XDG_STATE_HOME": str(self.home / "state"),
        }))
        self.enterContext(contextlib.redirect_stdout(io.StringIO()))

    def run_native(self, action):
        crimson.native(action, self.zshrc, self.scheme)

    def test_repeat_install_and_exact_restore(self):
        old_zshrc = self.zshrc.read_bytes()
        self.run_native("install")
        saved = self.journal.read_bytes()
        installed = self.config.read_bytes()
        self.run_native("install")
        self.assertEqual(saved, self.journal.read_bytes())
        self.assertEqual(installed, self.config.read_bytes())
        self.assertEqual(self.zshrc.read_bytes().count(crimson.BEGIN), 1)
        self.assertIn(b"MenuVisible=false", installed)
        self.assertIn(b"Copy=Ctrl+C", installed)
        self.run_native("uninstall")
        self.assertEqual(self.config.read_bytes(), self.original)
        self.assertEqual(self.zshrc.read_bytes(), old_zshrc)
        self.assertFalse(self.journal.exists())
        self.assertFalse((self.scheme / "Kali-Crimson.colorscheme").exists())
        self.run_native("uninstall")

    def test_keep_later_edits(self):
        self.run_native("install")
        self.config.write_bytes(self.config.read_bytes().replace(b"fontSize=11", b"fontSize=16") + b"NewShortcut=Alt+N\n")
        self.zshrc.write_bytes(self.zshrc.read_bytes() + b"export PAGER=less\n")
        self.run_native("uninstall")
        restored = self.config.read_bytes()
        self.assertIn(b"fontSize=16", restored)
        self.assertIn(b"colorScheme=Old", restored)
        self.assertIn(b"NewShortcut=Alt+N", restored)
        self.assertNotIn(crimson.BEGIN, self.zshrc.read_bytes())
        self.assertIn(b"export PAGER=less", self.zshrc.read_bytes())
        self.assertTrue(self.journal.exists())
        self.run_native("uninstall")
        self.assertEqual(restored, self.config.read_bytes())

    def test_partial_install_retry(self):
        writer = crimson.atomic_write
        count = 0

        def interrupted(path, data):
            nonlocal count
            count += 1
            if count == 3:
                raise OSError("simulated interrupted write")
            writer(path, data)

        with patch.object(crimson, "atomic_write", side_effect=interrupted):
            with self.assertRaises(OSError):
                self.run_native("install")
        self.assertTrue(self.journal.exists())
        self.run_native("install")
        self.run_native("uninstall")
        self.assertEqual(self.config.read_bytes(), self.original)

    def install_unified_prompt(self):
        old_bundle = self.home / "previous bundle"
        shutil.copytree(crimson.BUNDLE, old_bundle, dirs_exist_ok=True)
        (old_bundle / "crimson.zsh").write_bytes(UNIFIED_PROMPT)
        with patch.object(crimson, "BUNDLE", old_bundle):
            self.run_native("install")
        return self.home / ".local/share/kali-crimson/crimson.zsh"

    def test_native_prompt_upgrade_preserves_original_backups(self):
        original_zshrc = self.zshrc.read_bytes()
        theme = self.install_unified_prompt()
        self.run_native("install")
        self.assertEqual(theme.read_bytes(), (crimson.BUNDLE / "crimson.zsh").read_bytes())
        self.assertEqual(self.zshrc.read_bytes().count(crimson.BLOCK), 1)
        record = json.loads(self.journal.read_bytes())["files"][str(theme)]
        self.assertIsNone(record["before"])
        self.assertNotIn("previous", record)
        self.assertEqual(base64.b64decode(record["installed"]), theme.read_bytes())
        self.run_native("uninstall")
        self.assertFalse(theme.exists())
        self.assertFalse(self.journal.exists())
        self.assertEqual(self.config.read_bytes(), self.original)
        self.assertEqual(self.zshrc.read_bytes(), original_zshrc)

    def test_interrupted_native_prompt_upgrade_can_retry_or_uninstall(self):
        writer = crimson.atomic_write
        for after_prompt_write in (False, True):
            for action in ("install", "uninstall"):
                with self.subTest(after_prompt_write=after_prompt_write, action=action):
                    theme = self.install_unified_prompt()

                    def interrupted(path, data):
                        if path != theme or after_prompt_write:
                            writer(path, data)
                        if path == theme:
                            raise OSError("simulated interrupted prompt upgrade")

                    with patch.object(crimson, "atomic_write", side_effect=interrupted):
                        with self.assertRaises(OSError):
                            self.run_native("install")
                    self.run_native(action)
                    if action == "install":
                        self.assertEqual(theme.read_bytes(), (crimson.BUNDLE / "crimson.zsh").read_bytes())
                        self.run_native("uninstall")
                    self.assertFalse(theme.exists())
                    self.assertFalse(self.journal.exists())
                    self.assertEqual(self.config.read_bytes(), self.original)
                    # Native removal leaves directories. Reset the fixture for the next case.
                    (theme.parent / "fastfetch").rmdir()
                    theme.parent.rmdir()

    def test_native_upgrade_rejects_locally_edited_prompt(self):
        theme = self.install_unified_prompt()
        edited = UNIFIED_PROMPT + b"# local edit\n"
        theme.write_bytes(edited)
        saved = self.journal.read_bytes()
        with self.assertRaisesRegex(RuntimeError, "Changed since backup"):
            self.run_native("install")
        self.assertEqual(theme.read_bytes(), edited)
        self.assertEqual(self.journal.read_bytes(), saved)

    def test_missing_backup_changes_nothing(self):
        self.run_native("uninstall")
        self.assertEqual(self.config.read_bytes(), self.original)

    def test_malformed_ini_no_mutation(self):
        self.config.write_bytes(b"[General]\nfontSize=11\nfontSize=12\n")
        with self.assertRaises(crimson.configparser.Error):
            self.run_native("install")
        self.assertFalse(self.journal.exists())

    def test_existing_scheme_restored(self):
        self.scheme.mkdir(parents=True)
        scheme = self.scheme / "Kali-Crimson.colorscheme"
        scheme.write_bytes(b"old scheme")
        self.run_native("install")
        self.run_native("uninstall")
        self.assertEqual(scheme.read_bytes(), b"old scheme")

    def test_changed_theme_retained(self):
        self.run_native("install")
        theme = self.home / ".local/share/kali-crimson/crimson.zsh"
        theme.write_bytes(theme.read_bytes() + b"# user customization\n")
        self.run_native("uninstall")
        self.assertTrue(theme.exists())
        self.assertTrue(self.journal.exists())

    def test_no_preexisting_files(self):
        self.config.unlink()
        self.zshrc.unlink()
        self.run_native("install")
        self.run_native("uninstall")
        self.assertFalse(self.config.exists())
        self.assertFalse(self.zshrc.exists())

    def test_root_rejected(self):
        with patch.object(crimson.os, "geteuid", return_value=0):
            with self.assertRaises(RuntimeError):
                self.run_native("install")
        self.assertFalse(self.journal.exists())

    def test_overlapping_installers_rejected(self):
        self.run_native("install")
        with self.assertRaises(RuntimeError):
            crimson.run("uninstall", self.zshrc)

    def test_manual_block_rejected_without_backup(self):
        self.zshrc.write_bytes(self.zshrc.read_bytes() + crimson.BLOCK)
        with self.assertRaises(RuntimeError):
            self.run_native("install")
        self.assertFalse(self.journal.exists())

    def test_shell_only_helper_install_and_remove(self):
        original = self.zshrc.read_bytes()
        with patch.object(crimson.subprocess, "run") as syntax_check:
            crimson.run("install", self.zshrc)
            syntax_check.assert_called_once()
            crimson.run("install", self.zshrc)
        crimson.run("uninstall", self.zshrc)
        self.assertEqual(self.zshrc.read_bytes(), original)

    def test_shell_only_helper_upgrades_or_removes_previous_prompts(self):
        original = self.zshrc.read_bytes()
        theme = self.home / ".local/share/kali-crimson/crimson.zsh"
        with patch.object(crimson.subprocess, "run"):
            for fixture in ("ssh-crimson.zsh", "unified-crimson.zsh"):
                for action in ("install", "uninstall"):
                    with self.subTest(fixture=fixture, action=action):
                        crimson.run("install", self.zshrc)
                        theme.write_bytes((FIXTURES / fixture).read_bytes())
                        crimson.run(action, self.zshrc)
                        if action == "install":
                            self.assertEqual(theme.read_bytes(), (crimson.BUNDLE / "crimson.zsh").read_bytes())
                            self.assertEqual(self.zshrc.read_bytes().count(crimson.BLOCK), 1)
                            crimson.run("uninstall", self.zshrc)
                        self.assertFalse(theme.exists())
                        self.assertEqual(self.zshrc.read_bytes(), original)


if __name__ == "__main__":
    unittest.main()
