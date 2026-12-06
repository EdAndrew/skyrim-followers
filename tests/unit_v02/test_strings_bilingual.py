import tempfile
import unittest
from pathlib import Path

from tests.unit_v02.support import build_v02, load_json, parse_strings

LANGUAGES = ["english", "chinese", "french", "german", "italian",
             "japanese", "polish", "russian", "spanish"]


class StringsBilingualTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        cls.tmp = Path(cls._tmp.name)
        build_v02(cls.tmp)
        cls.lines = load_json("dialogue/v0.2/lines.json")["lines"]
        cls.en = parse_strings(cls.tmp / "main/Strings/PSY_Posy_english.ILSTRINGS")
        cls.zh = parse_strings(cls.tmp / "l10n/zh/Strings/PSY_Posy_chinese.ILSTRINGS")

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def test_all_52_english_and_chinese_texts_present(self):
        en_values = set(self.en.values())
        zh_values = set(self.zh.values())
        for line in self.lines:
            self.assertIn(line["text"]["en"], en_values, line["id"])
            self.assertIn(line["text"]["zh"], zh_values, line["id"])

    def test_ilstrings_contains_52_dialogue_entries(self):
        self.assertGreaterEqual(len(self.en), 52)
        self.assertGreaterEqual(len(self.zh), 52)

    def test_all_nine_language_files_exist(self):
        strings_dir = self.tmp / "main/Strings"
        for lang in LANGUAGES:
            for ext in ("STRINGS", "DLSTRINGS", "ILSTRINGS"):
                self.assertTrue((strings_dir / f"PSY_Posy_{lang}.{ext}").is_file())

    def test_l10n_override_files_exist(self):
        zh_dir = self.tmp / "l10n/zh/Strings"
        for ext in ("STRINGS", "DLSTRINGS", "ILSTRINGS"):
            self.assertTrue((zh_dir / f"PSY_Posy_chinese.{ext}").is_file())


if __name__ == "__main__":
    unittest.main()
