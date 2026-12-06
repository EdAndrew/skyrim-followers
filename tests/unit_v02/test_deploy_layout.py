import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.unit_v02.support import DEPLOY, ROOT, load_json

LANGUAGES = ["english", "chinese", "french", "german", "italian",
             "japanese", "polish", "russian", "spanish"]


class DeployLayoutTests(unittest.TestCase):
    def test_deploy_copies_expected_layout_and_removes_stale_fuz(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            build = tmp / "build"
            strings = build / "Strings"
            strings.mkdir(parents=True)
            (build / "PSY_Posy.esp").write_bytes(b"ESP")
            (build / "SEQ").mkdir()
            (build / "SEQ/PSY_Posy.seq").write_bytes(b"SEQ")
            for lang in LANGUAGES:
                for ext in ("STRINGS", "DLSTRINGS", "ILSTRINGS"):
                    (strings / f"PSY_Posy_{lang}.{ext}").write_bytes(b"X")

            l10n = tmp / "l10n/zh/Strings"
            l10n.mkdir(parents=True)
            for ext in ("STRINGS", "DLSTRINGS", "ILSTRINGS"):
                (l10n / f"PSY_Posy_chinese.{ext}").write_bytes(b"ZH")

            fuz_src = tmp / "fuz"
            fuz_src.mkdir()
            vmap = load_json("dialogue/v0.2/voice_files.json")
            for meta in vmap.values():
                (fuz_src / meta["fuz"]).write_bytes(b"FUZ")

            scripts = tmp / "scripts"
            scripts.mkdir()
            for name in ("PSY_v02_DialogueQuestScript.pex", "TIF__INTRO_ACCEPT.pex",
                         "TIF__INTRO_DECLINE.pex"):
                (scripts / name).write_bytes(b"PEX")

            mod = tmp / "mod"
            voice_type = load_json("dialogue/v0.2/config.json")["voiceType"]["edid"]
            voice_dir = mod / "Sound/Voice/PSY_Posy.esp" / voice_type
            voice_dir.mkdir(parents=True)
            (voice_dir / "STALE.fuz").write_bytes(b"OLD")

            result = subprocess.run([
                sys.executable, str(DEPLOY),
                "--build", str(build), "--l10n", str(tmp / "l10n"),
                "--fuz", str(fuz_src), "--scripts", str(scripts),
                "--mod", str(mod),
            ], cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("FUZ copied: 56", result.stdout)

            self.assertTrue((mod / "PSY_Posy.esp").is_file())
            self.assertTrue((mod / "SEQ/PSY_Posy.seq").is_file())
            self.assertEqual(len(list((mod / "Strings").glob("*"))), 27)
            self.assertEqual(len(list(voice_dir.glob("*.fuz"))), 56)
            self.assertFalse((voice_dir / "STALE.fuz").exists())
            self.assertEqual(len(list((mod / "Scripts").glob("*.pex"))), 3)

    def test_repository_is_code_only(self):
        result = subprocess.run(["git", "ls-files"], cwd=ROOT,
                                capture_output=True, text=True, check=True)
        tracked = result.stdout.splitlines()
        for path in tracked:
            lower = path.lower()
            self.assertFalse(lower.endswith((".wav", ".xwm", ".lip", ".fuz", ".pex",
                                             ".nif", ".dds", ".bsa", ".ba2")), path)

    def test_deploy_default_voice_type_matches_config(self):
        cfg = load_json("dialogue/v0.2/config.json")
        result = subprocess.run([sys.executable, str(DEPLOY), "--help"],
                                cwd=ROOT, capture_output=True, text=True, check=True)
        self.assertNotIn("default: FemaleYoungEager", result.stdout)
        self.assertIn('cfg["voiceType"]["edid"]', (ROOT / DEPLOY.relative_to(ROOT)).read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
