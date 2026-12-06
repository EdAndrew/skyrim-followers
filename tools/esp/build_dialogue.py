#!/usr/bin/env python3
"""Merge dialogue/v0.2 data into the plugin spec for build_esp.py.

Reads config.json + lines.json and produces an augmented spec with:
  globals, quests, topics (DIAL/INFO), response voiceFile/actions/conditions.

This module is imported by build_esp.py when --dialogue/--config are supplied.
It can also be run standalone to write a merged spec for inspection.
"""
import json
from pathlib import Path


def load_pair(config_path, lines_path):
    config = json.loads(Path(config_path).read_text(encoding="utf-8"))
    lines = json.loads(Path(lines_path).read_text(encoding="utf-8"))["lines"]
    return config, lines


def merge_spec(spec, config, lines):
    spec = json.loads(json.dumps(spec))  # deep copy
    spec.setdefault("globals", [])
    spec.setdefault("quests", [])
    spec.setdefault("topics", [])

    for edid, g in config["globals"].items():
        spec["globals"].append({"edid": edid, "id": g["id"], "type": g["type"], "value": g["value"]})

    q = config["quest"]
    qname = q["edid"]
    def ownref(local):
        return f"0x{(int(q['id'], 16) & 0xFF000000) | int(local, 16):08X}"

    topic_values = [config["sceneTopics"][s]["id"] for s in
                    ["combat_start", "combat_victory", "sneak", "tavern", "campfire",
                     "wilderness", "town", "night", "follow_travel"]]
    spec["quests"].append({
        "edid": qname, "id": q["id"], "name": {"en": "Posy dialogue", "zh": "珀西对话"},
        "startGameEnabled": True,
        "script": "PSY_v02_DialogueQuestScript",
        "scriptProperties": [
            {"name": p, "form": ownref(g["id"])} for p, g in config["globals"].items()
            if p in ("PSY_v02_AmbientScene", "PSY_v02_AmbientLine", "PSY_v02_NoTriggerPermille", "PSY_v02_CooldownSeconds")
        ] + [
            {"name": "GameHour", "form": "0x00000038"},
            {"name": "LocTypeInn", "form": "0x0001CB87"},
            {"name": "LocTypeCity", "form": "0x00013168"},
            {"name": "LocTypeTown", "form": "0x00013166"},
            {"name": "LocTypeDungeon", "form": "0x000130DB"},
            {"name": "Posy", "form": ownref("0x803")},
        ] + [
            {"name": "PSY_v02_Topic_" + s, "form": ownref(meta["id"])}
            for s, meta in config["sceneTopics"].items()
        ],
    })

    by_id = {l["id"]: l for l in lines}
    ambient = [l for l in lines if l["kind"] == "ambient"]
    intro = {l["id"]: l for l in lines if l["kind"] != "ambient"}

    def response(line, key=None, extra_conditions=None, topic_edid=None, topic_conditions=None):
        r = {"key": key or line["id"], "id": line["infoId"], "text": line["text"]}
        if line.get("voice", {}).get("file"):
            r["voiceFile"] = line["voice"]["file"]
        if line.get("flags"):
            r["flags"] = line["flags"]
        if line.get("linkTo"):
            r["linkTo"] = f"INFO:{topic_edid}:{line['linkTo']}"
        if line.get("actions"):
            r["actions"] = line["actions"]
            r["scriptName"] = "TIF__" + line["id"]
            r["scriptProperties"] = [
                {"name": a["global"], "form": ownref(config["globals"][a["global"]]["id"])}
                for a in line["actions"] if a.get("type") == "SetGlobal"
            ]
        # build_esp.py writes CTDA from INFO conditions; DIAL-level conditions
        # are metadata only. Merge topic conditions into every response so the
        # game actually enforces the IntroState gate.
        conds = list(topic_conditions or [])
        conds += list(line.get("conditions", []))
        if extra_conditions:
            conds += extra_conditions
        if conds:
            r["conditions"] = conds
        return r

    not_allowed = [{"func": "GetGlobalValue", "form": "PSY_v02_IntroState", "op": "!=", "value": 1}]
    declined = [{"func": "GetGlobalValue", "form": "PSY_v02_IntroState", "op": "==", "value": 2}]

    # Intro hello: state != 1, first four INFOs chained
    spec["topics"].append({
        "edid": "PSY_v02_IntroHello", "id": config["topics"]["PSY_v02_IntroHello"]["id"],
        "kind": "hello", "quest": qname, "priority": 95,
        "conditions": not_allowed,
        "responses": [response(intro[f"INTRO_0{i}"], topic_edid="PSY_v02_IntroHello",
                               topic_conditions=not_allowed) for i in range(1, 5)],
    })
    # Reask hello: state == 2
    spec["topics"].append({
        "edid": "PSY_v02_IntroReask", "id": config["topics"]["PSY_v02_IntroReask"]["id"],
        "kind": "hello", "quest": qname, "priority": 94,
        "conditions": declined,
        "responses": [response(intro["INTRO_REASK"], topic_conditions=declined)],
    })
    # Player choice topics: also hide once the player has allowed.
    for lid, edid, tid in (("INTRO_ACCEPT", "PSY_v02_IntroYes", "0x811"),
                           ("INTRO_DECLINE", "PSY_v02_IntroNo", "0x812")):
        spec["topics"].append({
            "edid": edid, "id": config["topics"][edid]["id"], "kind": "custom",
            "quest": qname, "prompt": intro[lid]["prompt"], "priority": 50,
            "branch": {"edid": edid + "Branch", "id": hex(int(tid, 16) + 0x100)},
            "responses": [response(intro[lid], topic_conditions=not_allowed)],
        })

    # Ambient idle topics: one per scene, five INFOs gated on AmbientLine
    scene_ids = config["sceneTopics"]
    for scene, meta in scene_ids.items():
        rows = [l for l in ambient if l["scene"] == scene]
        assert len(rows) == 5, (scene, len(rows))
        spec["topics"].append({
            "edid": "PSY_v02_Ambient_" + scene, "id": meta["id"], "kind": "idle",
            "quest": qname, "priority": 50,
            "responses": [response(l, key=l["id"]) for l in rows],
        })

    spec["_dialogue"] = {"config": str(config), "lines": len(lines)}
    return spec


def voice_file_map(config, lines):
    """FUZ names follow Skyrim's TopicEDID__INFOID_1 convention.

    INFO has no editorID in generated records; the engine resolves voice by
    parent DIAL editorID + local INFO formID. Verified against Sofia Follower.
    """
    intro_topic = {
        "INTRO_01": "PSY_v02_IntroHello", "INTRO_02": "PSY_v02_IntroHello",
        "INTRO_03": "PSY_v02_IntroHello", "INTRO_04": "PSY_v02_IntroHello",
        "INTRO_REASK": "PSY_v02_IntroReask",
        "INTRO_ACCEPT": "PSY_v02_IntroYes", "INTRO_DECLINE": "PSY_v02_IntroNo",
    }
    result = {}
    for line in lines:
        topic = intro_topic.get(line["id"])
        if not topic:
            topic = "PSY_v02_Ambient_" + line["scene"]
        local = int(line["infoId"], 16) & 0x00FFFFFF
        result[line["id"]] = {
            "topic": topic,
            "infoId": line["infoId"],
            "fuz": f"{topic}__{local:08X}_1.fuz",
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
