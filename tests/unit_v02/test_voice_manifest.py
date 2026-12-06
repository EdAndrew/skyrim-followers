import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.unit_v02.support import ROOT, VERIFY_VOICE, load_json, write_json


class VoiceManifestTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lines = load_json("dialogue/v0.2/lines.json")["lines"]
        cls.vmap = load_json("dialogue/v0.2/voice_files.json")
        cls.cfg = load_json("dialogue/v0.2/config.json")

    def _fixture(self, tmp: Path, wrong_name=False):
        selected = {l["id"]: 1 for l in self.lines}
        fuz_lines = []
        for line in self.lines:
            meta = self.vmap[line["id"]]
            name = meta["fuz"]
            if wrong_name and line["id"] == "TAVERN_01":
                name = "WRONG_NAME.fuz"
            fuz_lines.append({
                "id": line["id"], "topic": meta["topic"], "infoId": meta["infoId"],
                "fuz": name, "sha256": hashlib.sha256(name.encode()).hexdigest(),
            })
        selected_path = tmp / "selected.json"
        manifest_path = tmp / "fuz_manifest.json"
        write_json(selected_path, selected)
        write_json(manifest_path, {"lines": fuz_lines})
        return selected_path, manifest_path

    def test_verify_voice_accepts_consistent_manifest(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            selected, manifest = self._fixture(tmp)
            result = subprocess.run([
                sys.executable, str(VERIFY_VOICE),
                "--lines", str(ROOT / "dialogue/v0.2/lines.json"),
                "--config", str(ROOT / "dialogue/v0.2/config.json"),
                "--voice-map", str(ROOT / "dialogue/v0.2/voice_files.json"),
                "--selected", str(selected),
                "--fuz-manifest", str(manifest),
            ], cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("PASS", result.stdout)

    def test_verify_voice_rejects_wrong_fuz_name(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            selected, manifest = self._fixture(tmp, wrong_name=True)
            result = subprocess.run([
                sys.executable, str(VERIFY_VOICE),
                "--lines", str(ROOT / "dialogue/v0.2/lines.json"),
                "--config", str(ROOT / "dialogue/v0.2/config.json"),
                "--voice-map", str(ROOT / "dialogue/v0.2/voice_files.json"),
                "--selected", str(selected),
                "--fuz-manifest", str(manifest),
            ], cwd=ROOT, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
