"""Unit and schema tests for Plasmis OS CLI, themes, Look-and-Feel packages, and BlueBuild recipes."""

from __future__ import annotations

import importlib.machinery
import importlib.util
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
CLI_PATH = REPO_ROOT / "files/system/usr/bin/plasmis"
SHARE_DIR = REPO_ROOT / "files/system/usr/share/plasmis"
LNF_DIR = REPO_ROOT / "files/system/usr/share/plasma/look-and-feel"
RECIPES_DIR = REPO_ROOT / "recipes"


def load_cli_module():
    loader = importlib.machinery.SourceFileLoader("plasmis_cli", str(CLI_PATH))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    assert spec is not None
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


class TestPlasmisRepoAndCli(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.cli = load_cli_module()

    def test_theme_compilation_generates_valid_kde_and_konsole_files(self) -> None:
        themes_dir = SHARE_DIR / "themes"
        slugs = sorted(p.name for p in themes_dir.iterdir() if p.is_dir())
        self.assertEqual(slugs, ["catppuccin-mocha", "nord-light", "tokyo-night"])

        with tempfile.TemporaryDirectory() as tmp:
            kde_out = Path(tmp) / "color-schemes"
            konsole_out = Path(tmp) / "konsole"
            for slug in slugs:
                kde_file, konsole_file, scheme_id = self.cli.compile_theme(
                    themes_dir / slug / "colors.toml", slug, kde_out, konsole_out
                )
                self.assertTrue(kde_file.is_file(), f"Missing {kde_file}")
                self.assertTrue(konsole_file.is_file(), f"Missing {konsole_file}")
                kde_text = kde_file.read_text(encoding="utf-8")
                self.assertIn(f"ColorScheme={scheme_id}", kde_text)
                self.assertIn("[Colors:Window]", kde_text)
                self.assertIn("[WM]", kde_text)
                konsole_text = konsole_file.read_text(encoding="utf-8")
                self.assertIn("[Background]", konsole_text)
                self.assertIn("[Color7Intense]", konsole_text)

    def test_look_and_feel_packages_have_plasma6_kpackage_structure(self) -> None:
        for mode in ("everyday", "power"):
            pkg_dir = LNF_DIR / f"net.lumislabs.plasmis.{mode}"
            meta_path = pkg_dir / "metadata.json"
            layout_path = pkg_dir / "contents/layouts/org.kde.plasma.desktop-layout.js"
            defaults_path = pkg_dir / "contents/defaults"

            self.assertTrue(meta_path.is_file(), f"Missing {meta_path}")
            self.assertTrue(layout_path.is_file(), f"Missing {layout_path}")
            self.assertTrue(defaults_path.is_file(), f"Missing {defaults_path}")

            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            self.assertEqual(meta.get("KPackageStructure"), "Plasma/LookAndFeel")
            self.assertEqual(meta["KPlugin"]["Id"], f"net.lumislabs.plasmis.{mode}")

    def test_snapshot_and_undo_round_trip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            env = os.environ.copy()
            env["HOME"] = tmp
            env["XDG_CONFIG_HOME"] = str(Path(tmp) / ".config")
            env["XDG_DATA_HOME"] = str(Path(tmp) / ".local/share")
            env["PLASMIS_SHARE_DIR"] = str(SHARE_DIR)

            cfg_dir = Path(env["XDG_CONFIG_HOME"])
            cfg_dir.mkdir(parents=True)
            kwinrc = cfg_dir / "kwinrc"
            kwinrc.write_text("[Desktops]\nNumber=4\n", encoding="utf-8")

            r1 = subprocess.run(["python3", str(CLI_PATH), "snapshot", "initial"], env=env, text=True, capture_output=True)
            self.assertEqual(r1.returncode, 0, r1.stderr)

            kwinrc.write_text("[Desktops]\nNumber=9\n", encoding="utf-8")
            r2 = subprocess.run(["python3", str(CLI_PATH), "snapshot", "changed"], env=env, text=True, capture_output=True)
            self.assertEqual(r2.returncode, 0, r2.stderr)

            r3 = subprocess.run(["python3", str(CLI_PATH), "undo"], env=env, text=True, capture_output=True)
            self.assertEqual(r3.returncode, 0, r3.stderr)
            self.assertEqual(kwinrc.read_text(encoding="utf-8"), "[Desktops]\nNumber=4\n")

    def test_doctor_redaction_and_json_schema(self) -> None:
        leaky = (
            "TAILSCALE_AUTHKEY=tskey-auth-k1234567890ABCDEF "
            "Authorization: Bearer supersecretvalue123 "
            "password=my-secret-pass "
            "ghp_abcdefghijklmnopqrstuvwxyz123456"
        )
        cleaned = self.cli.redact_text(leaky)
        self.assertNotIn("tskey-auth-k1234567890ABCDEF", cleaned)
        self.assertNotIn("supersecretvalue123", cleaned)
        self.assertNotIn("my-secret-pass", cleaned)
        self.assertNotIn("ghp_abcdefghijklmnopqrstuvwxyz123456", cleaned)
        self.assertIn("[REDACTED:TSKEY]", cleaned)

        with tempfile.TemporaryDirectory() as tmp:
            env = os.environ.copy()
            env["HOME"] = tmp
            env["XDG_CONFIG_HOME"] = str(Path(tmp) / ".config")
            env["XDG_DATA_HOME"] = str(Path(tmp) / ".local/share")
            env["PLASMIS_SHARE_DIR"] = str(SHARE_DIR)
            res = subprocess.run(["python3", str(CLI_PATH), "doctor", "--json"], env=env, text=True, capture_output=True)
            self.assertEqual(res.returncode, 0, res.stderr)
            payload = json.loads(res.stdout)
            self.assertEqual(payload["schema"], "plasmis.doctor.v1")
            self.assertIn("config_state", payload)
            self.assertIn("kdeglobals", payload["config_state"]["system_defaults_present"])

    def test_recipes_have_no_external_copr_dependencies(self) -> None:
        for recipe_name in ("recipe.yml", "recipe-nvidia.yml"):
            text = (RECIPES_DIR / recipe_name).read_text(encoding="utf-8")
            self.assertNotIn("copr", text.lower(), f"External Copr found in {recipe_name}")
            self.assertIn("type: default-flatpaks", text)
            self.assertIn("configurations:", text)
            self.assertIn("alt-tags:", text)
            self.assertIn("- testing", text)
            self.assertIn("type: signing", text)

    def test_cheatsheet_static_and_live_mock(self) -> None:
        res = subprocess.run(["python3", str(CLI_PATH), "cheatsheet"], text=True, capture_output=True)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("Plasmis Keyboard Cheat Sheet", res.stdout)
        self.assertIn("Alt + Space", res.stdout)

        with mock.patch.object(self.cli.shutil, "which", return_value="/usr/bin/qdbus6"):
            with mock.patch.object(
                self.cli,
                "run_cmd",
                side_effect=[
                    subprocess.CompletedProcess([], 0, "/component/kwin\n", ""),
                    subprocess.CompletedProcess([], 0, "Overview\nWindow Close\n", ""),
                ],
            ):
                live = self.cli.query_live_shortcuts()
                self.assertIsNotNone(live)
                self.assertIn("[kwin]", live)


if __name__ == "__main__":
    unittest.main()
