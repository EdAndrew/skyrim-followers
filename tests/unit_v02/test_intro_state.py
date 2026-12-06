import tempfile
import unittest
from pathlib import Path

from tests.unit_v02.support import (
    build_v02, ctda, f32, info_by_local, load_json, parse_plugin,
    records_by_sig, zstr,
)

GLOB_FUNC = 74


class IntroStateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        cls.tmp = Path(cls._tmp.name)
        cls.esp = build_v02(cls.tmp)
        cls.records = parse_plugin(cls.esp)
        cls.infos = info_by_local(cls.records)
        cls.config = load_json("dialogue/v0.2/config.json")
        cls.lines = {l["id"]: l for l in load_json("dialogue/v0.2/lines.json")["lines"]}

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def _globals(self):
        result = {}
        for record in records_by_sig(self.records, "GLOB"):
            result[zstr(record["subs"]["EDID"][0])] = f32(record["subs"]["FLTV"][0])
        return result

    def test_globals_with_expected_initial_values(self):
        values = self._globals()
        self.assertEqual(values["PSY_v02_IntroState"], 0)
        self.assertEqual(values["PSY_v02_AmbientScene"], 0)
        self.assertEqual(values["PSY_v02_AmbientLine"], -1)
        self.assertEqual(values["PSY_v02_NoTriggerPermille"], 800)
        self.assertEqual(values["PSY_v02_CooldownSeconds"], 75.0)
        self.assertEqual(values["PSY_v02_ConfigVersion"], 0)
        self.assertEqual(values["PSY_v02_Debug"], 0)
        self.assertEqual(values["PSY_v02_CombatNoTriggerPermille"], 500)

    def test_actions_set_intro_state(self):
        self.assertEqual(self.lines["INTRO_ACCEPT"]["actions"],
                         [{"type": "SetGlobal", "global": "PSY_v02_IntroState", "value": 1}])
        self.assertEqual(self.lines["INTRO_DECLINE"]["actions"],
                         [{"type": "SetGlobal", "global": "PSY_v02_IntroState", "value": 2}])

    def test_intro_conditions_written_to_info(self):
        intro = [0x820, 0x821, 0x822, 0x823, 0x824, 0x825]
        for local in intro:
            conds = [ctda(v) for v in self.infos[local]["subs"].get("CTDA", [])]
            self.assertTrue(conds, hex(local))
            self.assertTrue(any(c["func"] == GLOB_FUNC and c["param1"] == 0x07000807
                                for c in conds), hex(local))
            self.assertTrue(any(c["func"] == 72 and c["param1"] == 0x07000803
                                for c in conds), hex(local))

    def test_reask_condition_written_to_info(self):
        conds = [ctda(v) for v in self.infos[0x826]["subs"].get("CTDA", [])]
        self.assertTrue(any(c["func"] == GLOB_FUNC and c["param1"] == 0x07000807
                            and c["value"] == 2 for c in conds))

    def test_fragment_scripts_exist(self):
        source = Path("scripts/Source")
        for name in ("PSY_v02_DialogueQuestScript.psc", "TIF__INTRO_ACCEPT.psc",
                     "TIF__INTRO_DECLINE.psc"):
            self.assertTrue((source / name).is_file(), name)


if __name__ == "__main__":
    unittest.main()
