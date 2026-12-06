"""Behavioural model of the ambient controller (scripts/Source/PSY_v02_DialogueQuestScript.psc).

Papyrus cannot run in CI, so this file keeps a small Python mirror of the two decisions that
went wrong in review: the cooldown timing (combat lines swallowed) and the scene priority
(wilderness unreachable). The mirror reads its constants from the .psc, so changing a number
in the script without revisiting these tests fails here. Structural asserts pin the pieces of
the script the mirror depends on.
"""
import random
import re
import unittest
from pathlib import Path

from tests.unit_v02.support import ROOT, load_json

SCRIPT = (ROOT / "scripts/Source/PSY_v02_DialogueQuestScript.psc").read_text(encoding="utf-8")


def script_float(function):
    m = re.search(rf"float Function {function}\(\)\s+(?:;[^\n]*\s+)*return ([0-9.]+)", SCRIPT)
    assert m, function
    return float(m.group(1))


POLL = float(re.search(r"RegisterForSingleUpdate\(([0-9.]+)\)", SCRIPT).group(1))
COMBAT_COOLDOWN = script_float("CombatCooldown")
TRAVEL_SECONDS = script_float("TravelSeconds")


def simulate(ambient_cooldown, indoor, fight=40.0, hours=20, seed=1, shared=False, combat_trigger=0.5, detail=False):
    """Mirror of OnUpdate/TrySay timing. Returns (start_reach, victory_reach, ambient_attempts).

    shared=True models the rejected design where combat lines use the ambient stamp and cooldown."""
    rng = random.Random(seed)
    t, last_ambient, last_combat, was = 0.0, -1e5, -1e5, False
    combat_until, next_combat = -1.0, rng.uniform(60, 300)
    starts = victories = start_ok = victory_ok = ambient = 0
    spoke_start = spoke_victory = 0
    while t < 3600 * hours:
        t += POLL
        in_combat = t < combat_until
        if not in_combat and t >= next_combat:
            combat_until, in_combat = t + fight, True
            next_combat = combat_until + rng.uniform(60, 300)
        scene = None
        if in_combat and not was:
            scene, starts = "start", starts + 1
        elif not in_combat and was:
            scene, victories = "victory", victories + 1
        elif not in_combat and not indoor:
            scene = "ambient"
        if scene in ("start", "victory"):
            gate, cooldown = (last_ambient, ambient_cooldown) if shared else (last_combat, COMBAT_COOLDOWN)
            if t - gate >= cooldown:
                start_ok += scene == "start"
                victory_ok += scene == "victory"
                if rng.random() < combat_trigger:   # stamps happen only on a spoken line
                    last_combat = last_ambient = t
                    spoke_start += scene == "start"
                    spoke_victory += scene == "victory"
        elif scene == "ambient" and t - last_ambient >= ambient_cooldown:
            last_ambient = t
            ambient += 1
        was = in_combat
    if detail:
        return spoke_start / starts, spoke_victory / victories
    return start_ok / starts, victory_ok / victories, ambient


def detect_scene(*, sneak=False, inn=False, camp=False, town=False, hour=12.0,
                 interior=False, outdoor_secs=0.0, waiting=False):
    """Mirror of DetectScene() priority: sneak, tavern, campfire, town, night, then outdoors."""
    if sneak:
        return 2
    if inn:
        return 3
    if camp:
        return 4
    if town:
        return 6
    if hour >= 22.0 or hour < 5.0:
        return 7
    if interior:
        return -1
    if outdoor_secs >= TRAVEL_SECONDS and not waiting:
        return 8
    return 5


class AmbientTimingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cooldown = float(load_json("dialogue/v0.2/config.json")["ambient"]["cooldownSeconds"])

    def test_combat_lines_reach_the_roll_outdoors(self):
        start, victory, ambient = simulate(self.cooldown, indoor=False)
        self.assertGreater(start, 0.95)
        self.assertGreater(victory, 0.95)
        self.assertGreater(ambient, 100)   # ambient chatter keeps trying, it just does not block combat

    def test_combat_lines_reach_the_roll_indoors(self):
        start, victory, _ = simulate(self.cooldown, indoor=True)
        self.assertGreater(start, 0.95)
        self.assertGreater(victory, 0.95)

    def test_short_fights_speak_at_roughly_the_configured_rate(self):
        """Regression guard: a roll skipped by chance must not burn the combat cooldown.

        With 8s fights the old "stamp on every attempt" rule dropped the spoken rate far below 50%.
        """
        rate = 1 - load_json("dialogue/v0.2/config.json")["ambient"]["combatNoTriggerPermille"] / 1000
        start, victory = simulate(self.cooldown, indoor=False, fight=8.0, hours=60, detail=True)
        self.assertGreater(start, rate - 0.08)
        # A victory 8s after a spoken start is held back on purpose (no overlap): expect about rate * (1 - rate).
        self.assertGreater(victory, rate * (1 - rate) - 0.06)

    def test_a_shared_cooldown_would_fail_this_model(self):
        """Regression guard for the review finding: with one shared 75s stamp most combat lines are lost."""
        start, _, _ = simulate(self.cooldown, indoor=False, shared=True)
        self.assertLess(start, 0.95)

    def test_script_keeps_the_pieces_the_model_assumes(self):
        self.assertIn("TrySay(0, true)", SCRIPT)
        self.assertIn("TrySay(1, true)", SCRIPT)
        self.assertIn("lastCombatTime", SCRIPT)
        # the combat stamp is written only right before Say, never before the roll
        trysay = SCRIPT[SCRIPT.index("Function TrySay"):SCRIPT.index("int Function WeightedLine")]
        self.assertEqual(trysay.count("lastCombatTime = now"), 1)
        self.assertGreater(trysay.index("lastCombatTime = now"), trysay.index("if roll < noTrigger"))
        self.assertIn("lastAmbientTime", SCRIPT)
        # renew the poll before any work, so an error can never end the chain
        self.assertLess(SCRIPT.index("RegisterForSingleUpdate(2.0)", SCRIPT.index("Event OnUpdate")),
                        SCRIPT.index("NeedsRebind()", SCRIPT.index("Event OnUpdate")))
        self.assertIn("noTrigger = PSY_v02_CombatNoTriggerPermille.GetValueInt()", SCRIPT)
        self.assertEqual(SCRIPT.count("RegisterForSingleUpdate("), 2)   # OnInit + OnUpdate
        self.assertLess(COMBAT_COOLDOWN, self.cooldown)


class SceneDecisionTests(unittest.TestCase):
    def test_truth_table(self):
        rows = [
            (dict(sneak=True, inn=True), 2),
            (dict(inn=True, camp=True), 3),
            (dict(camp=True, town=True), 4),
            (dict(town=True, hour=23.0), 6),
            (dict(hour=22.0), 7),
            (dict(hour=4.99), 7),
            (dict(hour=5.0), 5),
            (dict(interior=True), -1),
            (dict(interior=True, hour=23.0), 7),
            (dict(outdoor_secs=10), 5),                       # wilderness is reachable
            (dict(outdoor_secs=TRAVEL_SECONDS), 8),           # long trek -> follow_travel
            (dict(outdoor_secs=TRAVEL_SECONDS + 600, waiting=True), 5),
        ]
        for kwargs, expected in rows:
            self.assertEqual(detect_scene(**kwargs), expected, kwargs)

    def test_both_outdoor_scenes_are_reachable(self):
        reachable = {detect_scene(outdoor_secs=s) for s in (0, 30, TRAVEL_SECONDS, 1000)}
        self.assertEqual(reachable, {5, 8})

    def test_script_priority_order_matches_the_mirror(self):
        body = SCRIPT[SCRIPT.index("int Function DetectScene"):SCRIPT.index("Function TrySay")]
        markers = ["Posy.IsSneaking()", "HasKeyword(LocTypeInn)", "CampKeywords.Length",
                   "HasKeyword(LocTypeCity)", "GameHour.GetValue()", "akPlayer.IsInInterior()",
                   "TravelSeconds()", "return 5"]
        positions = [body.index(m) for m in markers]
        self.assertEqual(positions, sorted(positions))
        self.assertIn('Posy.GetActorValue("WaitingForPlayer") == 0.0', body)

    def test_follow_travel_is_not_gated_on_the_teammate_flag(self):
        """OnUpdate already returns for non-teammates, so re-checking it in DetectScene made wilderness unreachable."""
        body = SCRIPT[SCRIPT.index("int Function DetectScene"):SCRIPT.index("Function TrySay")]
        self.assertNotIn("IsPlayerTeammate", body)


class RobustnessTests(unittest.TestCase):
    def test_rebind_covers_every_property_added_after_the_first_save(self):
        need = SCRIPT[SCRIPT.index("bool Function NeedsRebind"):SCRIPT.index("Function RebindRuntimeForms")]
        for prop in ("Posy", "PSY_v02_ConfigVersion", "PSY_v02_Debug", "PSY_v02_CombatNoTriggerPermille", "GameHour", "LocTypeInn",
                     "LocTypeCity", "LocTypeTown", "CampKeywords", "PSY_v02_Topic_combat_start",
                     "PSY_v02_Topic_follow_travel"):
            self.assertIn(prop, need, prop)

    def test_combat_state_is_reset_or_tracked_on_every_early_return(self):
        update = SCRIPT[SCRIPT.index("Event OnUpdate"):SCRIPT.index("Function TrackOutdoor")]
        self.assertEqual(update.count("wasInCombat = false"), 2)   # actor skip + distance skip
        self.assertIn("wasInCombat = inCombat", update)             # menu / dialogue path

    def test_every_psylog_concatenation_is_guarded_by_the_debug_flag(self):
        for m in re.finditer(r'PSYLog\("[^"]*" \+', SCRIPT):
            before = SCRIPT[:m.start()].rstrip().splitlines()[-1].strip()
            self.assertEqual(before, "if debugOn", m.group(0))


if __name__ == "__main__":
    unittest.main()
