import tempfile
import unittest
from pathlib import Path

from tests.unit_v02.support import (
    build_v02, ctda, dial_edids, info_by_local, load_json,
    parse_plugin, records_by_sig, ROOT, u32, zstr,
)

GLOB_FUNC = 74
OPS = {"==": 0, "!=": 1}


class GeneratorDialogueTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        cls.tmp = Path(cls._tmp.name)
        cls.esp = build_v02(cls.tmp)
        cls.records = parse_plugin(cls.esp)
        cls.infos = info_by_local(cls.records)
        cls.edids = dial_edids(cls.records)
        cls.vmap = load_json("dialogue/v0.2/voice_files.json")

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def test_record_counts(self):
        self.assertEqual(len(records_by_sig(self.records, "GLOB")), 7)
        self.assertEqual(len(records_by_sig(self.records, "QUST")), 1)
        self.assertEqual(len(records_by_sig(self.records, "DIAL")), 20)
        self.assertEqual(len(records_by_sig(self.records, "INFO")), 56)
        self.assertEqual(len(records_by_sig(self.records, "DLBR")), 14)
        self.assertEqual(len(records_by_sig(self.records, "VTYP")), 1)

    def test_golden_matches_build(self):
        from pathlib import Path
        built = (self.tmp / "main/PSY_Posy.esp").read_bytes()
        committed = (ROOT / "tests/golden/PSY_Posy_v02.esp.golden").read_bytes()
        self.assertEqual(built, committed, "regenerate golden after intentional ESP changes")

    def test_voice_map_is_reproducible(self):
        from tools.esp.build_dialogue import voice_file_map
        cfg = load_json("dialogue/v0.2/config.json")
        lines = load_json("dialogue/v0.2/lines.json")["lines"]
        self.assertEqual(voice_file_map(cfg, lines), load_json("dialogue/v0.2/voice_files.json"))

    def test_scene_logic_truth_table_matches_script(self):
        """M-5: priority markers and design guards stay in the Papyrus script."""
        from pathlib import Path
        script = Path("scripts/Source/PSY_v02_DialogueQuestScript.psc").read_text(encoding="utf-8")
        markers = [
            "Posy.IsSneaking()", "loc.HasKeyword(LocTypeInn)",
            "CampKeywords.Length", "loc && (loc.HasKeyword(LocTypeCity)",
            "GameHour.GetValue()",
            "Posy.IsPlayerTeammate() && !player.IsInInterior()", "if !player.IsInInterior()",
        ]
        positions = [script.index(m) for m in markers]
        self.assertEqual(positions, sorted(positions))
        self.assertIn('RegisterForSingleUpdate(2.0)', script)
        self.assertIn('Utility.GetCurrentRealTime()', script)

    def test_seq_generated(self):
        seq = self.tmp / "main/SEQ/PSY_Posy.seq"
        self.assertTrue(seq.is_file())
        self.assertEqual(len(seq.read_bytes()), 4)

    def test_info_formids_and_voice_map(self):
        line_ids = {l["id"] for l in load_json("dialogue/v0.2/lines.json")["lines"]}
        self.assertEqual(set(self.vmap), line_ids)
        self.assertEqual(len({v["fuz"] for v in self.vmap.values()}), 56)
        for line_id, meta in self.vmap.items():
            local = int(meta["infoId"], 16) & 0xFFFFFF
            self.assertIn(local, self.infos, line_id)
            parent_edid = self.edids.get(self.infos[local]["parent"])
            self.assertEqual(parent_edid, meta["topic"], line_id)
            self.assertRegex(meta["fuz"], r"^PSY_v02_Di_[A-Za-z0-9_]+_[0-9A-F]{8}_1\.fuz$")


    def test_vmad_object_properties_have_correct_master_index(self):
        """VMAD object FormIDs must match CTDA/ESP master-index encoding."""
        import struct
        masters = load_json("esp/src/plugin.json")["masters"]
        own_index = len(masters)
        forms = load_json("build/v02_forms.json")["forms"]
        own_locals = {int(v, 16) for v in forms.values()}
        checked = 0
        for rec in records_by_sig(self.records, "QUST") + records_by_sig(self.records, "INFO"):
            vmad = b"".join(rec["subs"].get("VMAD", []))
            if not vmad:
                continue
            p = 6
            _ver, _fmt, nscripts = struct.unpack_from("<HHH", vmad, 0)
            for _ in range(nscripts):
                n = struct.unpack_from("<H", vmad, p)[0]
                p += 2 + n + 1
                nprops = struct.unpack_from("<H", vmad, p)[0]
                p += 2
                for _ in range(nprops):
                    n = struct.unpack_from("<H", vmad, p)[0]
                    p += 2 + n
                    typ = vmad[p]
                    p += 2
                    if typ == 1:
                        _zero, _alias, fid = struct.unpack_from("<HHI", vmad, p)
                        p += 8
                        local = fid & 0x00FFFFFF
                        if local in own_locals:
                            self.assertEqual(fid >> 24, own_index,
                                             f"{rec['sig']} {hex(rec['formid'])}: {hex(fid)}")
                            checked += 1
                    elif typ == 11:
                        cnt = struct.unpack_from("<I", vmad, p)[0]
                        p += 4 + 8 * cnt
                    else:
                        raise AssertionError(f"unexpected VMAD property type {typ}")
        self.assertGreater(checked, 10)

    def test_intro_chain_and_voice_names(self):
        # Each intro line is a separate DIAL topic; TCLT points to the next
        # topic form, not to the next INFO.
        for local in (0x820, 0x821, 0x822):
            self.assertIn("invisibleContinue", self._flags(self.infos[local]))
        # Final intro line links to the two choice topics, and the choices
        # are separate topics with FULL prompts (CK tutorial flow).
        links = [u32(v) for v in self.infos[0x820]["subs"]["TCLT"]]
        self.assertEqual(links, [0x0700081D])
        self.assertEqual([u32(v) for v in self.infos[0x821]["subs"]["TCLT"]], [0x0700081E])
        self.assertEqual([u32(v) for v in self.infos[0x822]["subs"]["TCLT"]], [0x0700081F])
        self.assertEqual([u32(v) for v in self.infos[0x823]["subs"]["TCLT"]],
                         [0x07000811, 0x07000812])
        self.assertNotIn("invisibleContinue", self._flags(self.infos[0x823]))

    def test_ambient_topics_are_custom_say_topics(self):
        topics = [r for r in records_by_sig(self.records, "DIAL")
                  if zstr(r["subs"]["EDID"][0]).startswith("PSY_v02_Ambient_")]
        self.assertEqual(len(topics), 9)
        for topic in topics:
            self.assertEqual(topic["subs"]["SNAM"][0], b"CUST")
            self.assertNotIn("FULL", topic["subs"])
            self.assertIn("BNAM", topic["subs"])

    def test_choice_topics_have_prompts(self):
        choice_topics = [r for r in records_by_sig(self.records, "DIAL")
                         if zstr(r["subs"]["EDID"][0]) in ("PSY_v02_IntroYes", "PSY_v02_IntroNo")]
        self.assertEqual(len(choice_topics), 2)
        for topic in choice_topics:
            self.assertIn("FULL", topic["subs"])

    def test_all_info_scoped_to_posy(self):
        for local, info in self.infos.items():
            conds = [ctda(v) for v in info["subs"].get("CTDA", [])]
            self.assertTrue(any(c["func"] == 72 and c["param1"] == 0x07000803
                                for c in conds), hex(local))

    def test_ambient_info_conditions(self):
        lines = load_json("dialogue/v0.2/lines.json")["lines"]
        ambient = [l for l in lines if l["kind"] == "ambient"]
        self.assertEqual(len(ambient), 45)
        for line in ambient:
            local = int(line["infoId"], 16) & 0xFFFFFF
            conds = [ctda(v) for v in self.infos[local]["subs"].get("CTDA", [])]
            self.assertTrue(conds, line["id"])
            self.assertTrue(any(c["func"] == GLOB_FUNC and c["param1"] == 0x07000809
                                for c in conds), line["id"])


    def test_follower_options_restored_for_posy(self):
        expected = {
            0x870: b"TIF__PSY_Follow",
            0x871: b"TIF__PSY_Wait",
            0x872: b"TIF__PSY_Lead",
            0x873: b"TIF__PSY_Dismiss",
        }
        for local, script in expected.items():
            info = self.infos[local]
            vmad = b"".join(info["subs"].get("VMAD", []))
            self.assertIn(script, vmad, hex(local))
            conds = [ctda(v) for v in info["subs"].get("CTDA", [])]
            self.assertTrue(any(c["func"] == 72 and c["param1"] == 0x07000803 for c in conds), hex(local))
            self.assertTrue(any(c["func"] == 71 and c["param1"] == 0x0005C84E for c in conds), hex(local))
        vmad = b"".join(self.infos[0x870]["subs"].get("VMAD", []))
        self.assertIn(b"pDialogueFollower", vmad)
        vmad = b"".join(self.infos[0x873]["subs"].get("VMAD", []))
        self.assertIn(b"pDialogueFollower", vmad)
        self.assertEqual([ctda(v)["value"] for v in self.infos[0x870]["subs"]["CTDA"] if ctda(v)["func"] == 71], [0.0])
        self.assertEqual([ctda(v)["value"] for v in self.infos[0x873]["subs"]["CTDA"] if ctda(v)["func"] == 71], [1.0])
        wait = [ctda(v) for v in self.infos[0x871]["subs"]["CTDA"]]
        lead = [ctda(v) for v in self.infos[0x872]["subs"]["CTDA"]]
        self.assertTrue(any(c["func"] == 14 and c["param1"] == 95 and c["flags"] == 0 for c in wait))
        self.assertTrue(any(c["func"] == 14 and c["param1"] == 95 and c["flags"] == 32 for c in lead))
        topics = {zstr(r["subs"]["EDID"][0]) for r in records_by_sig(self.records, "DIAL")}
        self.assertTrue({"PSY_v02_FollowMe", "PSY_v02_WaitHere",
                         "PSY_v02_LeadWay", "PSY_v02_Dismiss"} <= topics)

    def test_fragment_vmad(self):
        for local, script in ((0x824, "TIF__INTRO_ACCEPT"), (0x825, "TIF__INTRO_DECLINE")):
            vmad = b"".join(self.infos[local]["subs"].get("VMAD", []))
            self.assertIn(script.encode(), vmad)
            self.assertIn(b"PSY_v02_IntroState", vmad)
            self.assertIn(b"Fragment_0", vmad)

    def _flags(self, record):
        raw = record["subs"].get("ENAM", [b"\0\0\0\0"])[0]
        value = u32(raw)
        return {name for name, bit in (("invisibleContinue", 0x40),) if value & bit}


if __name__ == "__main__":
    unittest.main()
