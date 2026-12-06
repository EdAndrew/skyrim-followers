import unittest

from tests.unit_v02.support import load_json

SCENES = ["tavern", "combat_start", "combat_victory", "campfire", "wilderness",
          "town", "night", "follow_travel", "sneak"]
WEIGHTS = [0.30, 0.25, 0.20, 0.15, 0.10]
ABSOLUTE = [0.06, 0.05, 0.04, 0.03, 0.02]


class ProbabilityConfigTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg = load_json("dialogue/v0.2/config.json")
        cls.lines = load_json("dialogue/v0.2/lines.json")["lines"]

    def test_default_ambient_config(self):
        ambient = self.cfg["ambient"]
        self.assertEqual(ambient["noTriggerPermille"], 800)
        self.assertEqual(ambient["combatNoTriggerPermille"], 500)
        self.assertLess(ambient["combatNoTriggerPermille"], ambient["noTriggerPermille"])
        self.assertEqual(len(ambient["defaultWeights"]), 5)
        self.assertAlmostEqual(sum(ambient["defaultWeights"]), 1.0)
        self.assertGreater(ambient["cooldownSeconds"], 0)

    def test_nine_scenes_five_lines_each(self):
        for scene in SCENES:
            rows = [l for l in self.lines if l.get("scene") == scene]
            self.assertEqual(len(rows), 5, scene)
            self.assertEqual([l["index"] for l in rows], list(range(5)), scene)

    def test_weights_and_absolute_probability(self):
        trigger = 1 - self.cfg["ambient"]["noTriggerPermille"] / 1000
        for scene in SCENES:
            rows = sorted([l for l in self.lines if l.get("scene") == scene],
                          key=lambda l: l["index"])
            for i, line in enumerate(rows):
                self.assertAlmostEqual(line["weight"], WEIGHTS[i], places=6)
                self.assertAlmostEqual(trigger * line["weight"], ABSOLUTE[i], places=6)

    def test_intro_lines_have_no_random_weight(self):
        intro = [l for l in self.lines if l["kind"] in ("intro", "choice")]
        self.assertEqual(len(intro), 7)
        self.assertTrue(all("weight" not in l for l in intro))


    def test_script_constants_match_config(self):
        """M-2/M-3: weighted thresholds and migration constants stay in sync."""
        from pathlib import Path
        import re
        script = Path("scripts/Source/PSY_v02_DialogueQuestScript.psc").read_text(encoding="utf-8")
        weights = self.cfg["ambient"]["defaultWeights"]
        cumulative = [round(sum(weights[:i + 1]) * 1000) for i in range(4)]
        thresholds = [int(x) for x in re.findall(r"elseif pick < (\d+)", script)]
        thresholds.insert(0, int(re.search(r"if pick < (\d+)", script).group(1)))
        self.assertEqual(thresholds, cumulative)
        self.assertIn(f'SetValueInt({self.cfg["ambient"]["noTriggerPermille"]})', script)
        self.assertIn(f'SetValue({float(self.cfg["ambient"]["cooldownSeconds"]):.1f})', script)

if __name__ == "__main__":
    unittest.main()

