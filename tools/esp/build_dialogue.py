#!/usr/bin/env python3
"""Merge dialogue/v0.2 data into the plugin spec for build_esp.py.

Reads config.json + lines.json and produces an augmented spec with:
  globals, quests, topics (DIAL/INFO), response voiceFile/actions/conditions.

This module is imported by build_esp.py when --dialogue/--config are supplied.
It can also be run standalone to write a merged spec for inspection.
"""
import json
from pathlib import Path

# GetActorValue params by name (CK actor value enum). Extend here, not with bare numbers in config.json.
ACTOR_VALUES = {"WaitingForPlayer": 95}


def load_pair(config_path, lines_path):
    config = json.loads(Path(config_path).read_text(encoding="utf-8"))
    lines = json.loads(Path(lines_path).read_text(encoding="utf-8"))["lines"]
    return config, lines


def normalize_conditions(conditions):
    """Allow named ActorValue params in config instead of bare magic numbers."""
    out = []
    for cond in conditions:
        c = dict(cond)
        if isinstance(c.get("param"), str):
            if c["param"] not in ACTOR_VALUES:
                raise ValueError(f"unknown ActorValue name {c['param']!r}; add it to ACTOR_VALUES")
            c["param"] = ACTOR_VALUES[c["param"]]
        out.append(c)
    return out


def merge_spec(spec, config, lines):
    spec = json.loads(json.dumps(spec))  # deep copy
    spec.setdefault("globals", [])
    spec.setdefault("voiceTypes", [])
    spec.setdefault("quests", [])
    spec.setdefault("topics", [])
    if "voiceType" in config:
        spec["voiceTypes"].append(config["voiceType"])

    for edid, g in config["globals"].items():
        value = g["value"]
        if edid == "PSY_v02_NoTriggerPermille":
            value = config["ambient"]["noTriggerPermille"]
        elif edid == "PSY_v02_CombatNoTriggerPermille":
            value = config["ambient"]["combatNoTriggerPermille"]
        elif edid == "PSY_v02_CooldownSeconds":
            value = config["ambient"]["cooldownSeconds"]
        spec["globals"].append({"edid": edid, "id": g["id"], "type": g["type"], "value": value})

    q = config["quest"]
    qname = q["edid"]
    masters = spec.get("masters") or [spec.get("master", "Skyrim.esm")]
    own_index = len(masters)
    def ownref(local):
        """Full on-disk FormID for one of this plugin's own records.

        own_index is the master-slot byte used in ESP records (0x07 here);
        CTDA and VMAD must agree. Runtime ESPFE compaction to FE:xxx is
        handled by the engine.
        """
        return f"0x{(own_index << 24) | int(local, 16):08X}"

    topic_values = [config["sceneTopics"][s]["id"] for s in
                    ["combat_start", "combat_victory", "sneak", "tavern", "campfire",
                     "wilderness", "town", "night", "follow_travel"]]
    spec["quests"].append({
        "edid": qname, "id": q["id"], "name": {"en": "Posy dialogue", "zh": "珀西对话"},
        "startGameEnabled": True,
        "script": "PSY_v02_DialogueQuestScript",
        "scriptProperties": [
            {"name": p, "form": ownref(g["id"])} for p, g in config["globals"].items()
            if p in ("PSY_v02_AmbientScene", "PSY_v02_AmbientLine", "PSY_v02_NoTriggerPermille",
                     "PSY_v02_CooldownSeconds", "PSY_v02_ConfigVersion", "PSY_v02_Debug",
                     "PSY_v02_CombatNoTriggerPermille")
        ] + [
            {"name": "GameHour", "form": "0x00000038"},
            {"name": "LocTypeInn", "form": "0x0001CB87"},
            {"name": "LocTypeCity", "form": "0x00013168"},
            {"name": "LocTypeTown", "form": "0x00013166"},
            {"name": "CampKeywords", "type": "arrayObject", "values": [
                "0x000130DF", "0x000130E5", "0x000130E8", "0x000130EE", "0x000130E9"
            ]},
            {"name": "Posy", "form": ownref("0x806")},
        ] + [
            {"name": "PSY_v02_Topic_" + s, "form": ownref(meta["id"])}
            for s, meta in config["sceneTopics"].items()
        ],
    })

    by_id = {l["id"]: l for l in lines}
    ambient = [l for l in lines if l["kind"] == "ambient"]
    intro = {l["id"]: l for l in lines if l["kind"] != "ambient"}

    def response(line, key=None, extra_conditions=None, topic_edid=None, topic_conditions=None, rnam=None):
        r = {"key": key or line["id"], "id": line["infoId"], "text": line["text"]}
        if line.get("voice", {}).get("file"):
            r["voiceFile"] = line["voice"]["file"]
        if line.get("flags"):
            r["flags"] = list(line["flags"])
        if line.get("linkTo"):
            r["linkTo"] = f"INFO:{topic_edid}:{line['linkTo']}"
        if line.get("actions"):
            r["actions"] = line["actions"]
            r["scriptName"] = "TIF__" + line["id"]
            r["scriptProperties"] = [
                {"name": a["global"], "form": ownref(config["globals"][a["global"]]["id"])}
                for a in line["actions"] if a.get("type") == "SetGlobal"
            ]
        if rnam:
            r["rnam"] = rnam
        # build_esp.py writes CTDA from INFO conditions; DIAL-level conditions
        # are metadata only. Every INFO must be scoped to Posy or it leaks to
        # every NPC with the same voice type.
        conds = [{"func": "GetIsID", "form": "PSY_Posy", "op": "==", "value": 1}]
        conds += list(topic_conditions or [])
        conds += list(line.get("conditions", []))
        if extra_conditions:
            conds += extra_conditions
        r["conditions"] = conds
        return r

    branch = {"edid": "PSY_v02_IntroBranch", "id": "0x910"}
    intro_pending = [{"func": "GetGlobalValue", "form": "PSY_v02_IntroState", "op": "==", "value": 0}]
    not_allowed = [{"func": "GetGlobalValue", "form": "PSY_v02_IntroState", "op": "!=", "value": 1}]
    declined = [{"func": "GetGlobalValue", "form": "PSY_v02_IntroState", "op": "==", "value": 2}]
    choice_topics = ["PSY_v02_IntroYes", "PSY_v02_IntroNo"]

    # Each intro line is its own linked topic. TCLT must point at the next
    # DIAL topic, not at the next INFO; the latter makes the engine replay the
    # first response. Layout verified against FDE Lydia aaLydiaIntro1/102.
    intro_steps = [
        ("PSY_v02_IntroAsk", "INTRO_01", "PSY_v02_Intro02"),
        ("PSY_v02_Intro02", "INTRO_02", "PSY_v02_Intro03"),
        ("PSY_v02_Intro03", "INTRO_03", "PSY_v02_Intro04"),
        ("PSY_v02_Intro04", "INTRO_04", None),
    ]
    for idx, (edid, line_id, next_topic) in enumerate(intro_steps):
        row = response(intro[line_id], topic_conditions=intro_pending)
        if next_topic:
            row["flags"] = ["invisibleContinue"]
            row["linkTo"] = next_topic
        else:
            row["flags"] = []
            row["linkTo"] = choice_topics
        topic = {
            "edid": edid,
            "id": (config["topics"]["PSY_v02_IntroAsk"]["id"] if idx == 0
                   else config["topics"][edid]["id"]),
            "kind": "custom", "quest": qname, "priority": 60 - idx,
            "branchRef": branch["edid"], "responses": [row],
        }
        if idx == 0:
            topic.pop("branchRef")
            topic["branch"] = branch
            topic["prompt"] = config["topics"]["PSY_v02_IntroAsk"]["prompt"]
        spec["topics"].append(topic)
    # Declined state: re-entry topic with same linked choice set.
    reask = response(intro["INTRO_REASK"], topic_conditions=declined)
    reask["flags"] = []
    reask["linkTo"] = choice_topics
    spec["topics"].append({
        "edid": "PSY_v02_IntroReask", "id": config["topics"]["PSY_v02_IntroReask"]["id"],
        "kind": "custom", "quest": qname,
        "prompt": config["topics"]["PSY_v02_IntroReask"]["prompt"], "priority": 59,
        "branchRef": branch["edid"], "responses": [reask],
    })
    # Linked choice topics: no FULL prompt; RNAM is the player option.
    for lid, edid in (("INTRO_ACCEPT", "PSY_v02_IntroYes"), ("INTRO_DECLINE", "PSY_v02_IntroNo")):
        choice = response(intro[lid], topic_conditions=not_allowed)
        spec["topics"].append({
            "edid": edid, "id": config["topics"][edid]["id"], "kind": "custom",
            "quest": qname, "prompt": intro[lid]["prompt"], "priority": 50,
            "branchRef": branch["edid"], "responses": [choice],
        })

    # Restore vanilla follower commands with custom VoiceType. Each menu entry
    # is a custom topic scoped to Posy and reuses a CK-made vanilla TIF fragment
    # so DialogueFollowerScript still handles recruit/wait/follow/dismiss.
    for opt in config.get("followerOptions", []):
        props = []
        if opt["script"] in ("TIF__PSY_Follow", "TIF__PSY_Wait",
                             "TIF__PSY_Lead", "TIF__PSY_Dismiss"):
            props.append({"name": "pDialogueFollower", "form": "Skyrim.esm|0x000750BA"})
        row = {
            "key": opt["edid"], "id": opt["infoId"], "text": opt["text"],
            "scriptName": opt["script"], "scriptProperties": props,
            "conditions": [
                {"func": "GetIsID", "form": "PSY_Posy", "op": "==", "value": 1},
            ] + [dict(x) for x in normalize_conditions(opt["conditions"])],
        }
        topic = {
            "edid": opt["edid"], "id": opt["id"], "kind": "custom",
            "quest": qname, "prompt": opt["prompt"], "priority": 50,
            "responses": [row],
        }
        topic["branch"] = opt["branch"]
        spec["topics"].append(topic)

    # Ambient idle topics: one per scene, five INFOs gated on AmbientLine
    scene_ids = config["sceneTopics"]
    for scene, meta in scene_ids.items():
        rows = [l for l in ambient if l["scene"] == scene]
        assert len(rows) == 5, (scene, len(rows))
        spec["topics"].append({
            "edid": "PSY_v02_Ambient_" + scene, "id": meta["id"],
            "kind": meta.get("kind", "custom"),
            "quest": qname, "priority": 50,
            "branch": meta.get("branch"),
            "responses": [response(l, key=l["id"]) for l in rows],
        })

    spec["_dialogue"] = {"config": str(config), "lines": len(lines)}
    return spec


def voice_file_map(config, lines):
    """FUZ names follow Skyrim's quest[:10]_dial[:15]_INFOID_1 convention.

    Verified against RovanMarketStall.esp, nwsFollowerFramework.esp, Toccata.esp,
    Auri, Sofia and FDE Lydia CK-made voice folders.
    """
    follower_topic = {
        "FOLLOW_AGREE": "PSY_v02_FollowMe", "WAIT_AGREE": "PSY_v02_WaitHere",
        "LEAD_AGREE": "PSY_v02_LeadWay", "DISMISS_AGREE": "PSY_v02_Dismiss",
    }
    intro_topic = {
        "INTRO_01": "PSY_v02_IntroAsk", "INTRO_02": "PSY_v02_Intro02",
        "INTRO_03": "PSY_v02_Intro03", "INTRO_04": "PSY_v02_Intro04",
        "INTRO_REASK": "PSY_v02_IntroReask",
        "INTRO_ACCEPT": "PSY_v02_IntroYes", "INTRO_DECLINE": "PSY_v02_IntroNo",
    }
    quest_prefix = config["quest"]["edid"][:10]
    result = {}
    for line in lines:
        topic = intro_topic.get(line["id"]) or follower_topic.get(line["id"])
        if not topic:
            topic = "PSY_v02_Ambient_" + line["scene"]
        local = int(line["infoId"], 16) & 0x00FFFFFF
        result[line["id"]] = {
            "topic": topic,
            "infoId": line["infoId"],
            "fuz": f"{quest_prefix}_{topic[:15]}_{local:08X}_1.fuz",
        }
    return result


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True)
    ap.add_argument("--config", default="dialogue/v0.2/config.json")
    ap.add_argument("--lines", default="dialogue/v0.2/lines.json")
    ap.add_argument("--out", required=True)
    ap.add_argument("--voice-map", help="write line ID -> FUZ filename map")
    a = ap.parse_args()
    base = json.loads(Path(a.spec).read_text(encoding="utf-8"))
    cfg, lines = load_pair(a.config, a.lines)
    merged = merge_spec(base, cfg, lines)
    Path(a.out).write_text(json.dumps(merged, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"merged spec: {a.out} (topics={len(merged['topics'])})")
    if a.voice_map:
        vmap = voice_file_map(cfg, lines)
        Path(a.voice_map).write_text(json.dumps(vmap, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"voice map: {a.voice_map} ({len(vmap)} lines)")


if __name__ == "__main__":
    main()
