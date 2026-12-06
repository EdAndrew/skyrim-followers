#!/usr/bin/env python3
"""NPC_ / CSTY / RELA / OTFT record builders for build_esp.py.

Specimen method: byte layouts are copied verbatim from Creation Kit output.
  - NPC_  : 018Auri.esp NPC_ 0x05000D63 (83 subrecords), extracted by
            tools/esp/extract_npc_template.py into esp/src/npc_template.json
  - CSTY  : Skyrim.esm 0x0003BE1D csHumanMissile (ranged / bow-oriented)
  - RELA  : Skyrim.esm 0x00103AED HousecarlWhiterunPlayerRelationship
            DATA = parent / child / rank(1=Ally) / association(0=NONE)
  - OTFT  : Skyrim.esm 0x00106988 HunterOutfit01 (EDID + INAM array)

Nothing here guesses a subrecord order or a byte value: fixed bytes come from
the specimen, and only the fields explicitly named in the JSON spec are replaced.
"""
import json
import os
import struct
from collections import OrderedDict

from build_esp import sub, record, zstr


def load_template(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _group_subrecords(template):
    """Ordered tag -> list[bytes] from a CK specimen."""
    groups = OrderedDict()
    for item in template["subrecords"]:
        groups.setdefault(item["tag"], []).append(bytes.fromhex(item["hex"]))
    return groups


# ---------------------------------------------------------------------------
# CSTY: copy csHumanMissile (bow-oriented) and give it our own EditorID.
# CSME is the equipment-score multiplier block; the caller may override it.
# ---------------------------------------------------------------------------
CSTY_HUMAN_MISSILE = {
    "CSGD": "7b14ae3e8fc2753ef6281c3fe17a543f0000803fcdcc4c400000803f0000803f0000803fcdcc4c3e",
    "CSME": "3d0ad73e9a99993eec51383f5c8fc23e5c8fc23eae47e13dae47e13d",
    "CSCR": "6666e63e6666263fcdcc4c3ecdcc4c3e",
    "CSLR": "cdcc4c3e",
    "CSFL": "c3f5a83e0000803f0000003f0000003f0000003f",
    "DATA": "01000000",
}


def build_combat_style(spec, cs):
    body = sub("EDID", zstr(cs["edid"]))
    overrides = cs.get("subrecords", {})
    for tag, default_hex in CSTY_HUMAN_MISSILE.items():
        hex_value = overrides.get(tag, default_hex)
        body += sub(tag, bytes.fromhex(hex_value))
    return record("CSTY", spec.fid(cs["edid"]), body)


# ---------------------------------------------------------------------------
# RELA: DATA = parent, child, rank, association (uint32 x 4).
# ---------------------------------------------------------------------------
def build_relationship(spec, rela):
    # RELA/DATA is 16 bytes: parent(4) child(4) rank(uint16) flag(uint16)
    # association(4). UESP Mod File Format/RELA: raw rank 1 = Ally
    # (GetRelationshipRank 3); flag 0x8000 = secret.
    # Specimen Skyrim.esm 0x00103AED HousecarlWhiterunPlayerRelationship:
    #   8e2c0a00 07000000 0100 0000 00000000  (Lydia's Ally relationship)
    rank = rela.get("rank", 1)
    flag = rela.get("flag", 0)
    association = rela.get("association", 0)
    body = sub("EDID", zstr(rela["edid"]))
    body += sub("DATA", struct.pack("<IIHHI", spec.fid(rela["parent"]),
                                    spec.fid(rela["child"]), rank, flag, association))
    return record("RELA", spec.fid(rela["edid"]), body)


# ---------------------------------------------------------------------------
# OTFT: EDID + INAM (array of item FormIDs, 4 bytes each).
# ---------------------------------------------------------------------------
def build_outfit(spec, outfit):
    items = [spec.fid(i) for i in outfit["items"]]
    body = sub("EDID", zstr(outfit["edid"]))
    # Specimen (Skyrim.esm 0x00106988 HunterOutfit01): one INAM holding all
    # item FormIDs packed consecutively, NOT one INAM per item.
    body += sub("INAM", b"".join(struct.pack("<I", i) for i in items))
    return record("OTFT", spec.fid(outfit["edid"]), body)


# ---------------------------------------------------------------------------
# CLFM: a local colour form for HCLF. Layout copied verbatim from
# AtelierNPCFaceCore.pas HairColorRecord(): EDID + CNAM(RGBA) + FNAM(0).
# Creating it locally keeps HCLF independent of a RaceMenu runtime form.
# ---------------------------------------------------------------------------
def build_color_form(spec, cf):
    r, g, b = [int(v) for v in cf["rgb"]]
    body = sub("EDID", zstr(cf["edid"]))
    body += sub("CNAM", struct.pack("<4B", r, g, b, 0))
    body += sub("FNAM", struct.pack("<I", 0))
    return record("CLFM", spec.fid(cf["edid"]), body)


# ---------------------------------------------------------------------------
# NPC_: walk the specimen's subrecord order; replace only named fields.
# ---------------------------------------------------------------------------
def _json_ref(obj):
    """"Plugin.esp|0xXXXXXX" from an Atelier JSON {"plugin", "formID"} object."""
    return f"{obj['plugin']}|0x{obj['formID']}"


def build_npc(spec, npc, text, template, face=None):
    groups = _group_subrecords(template)
    overrides = {}

    def fid(ref):
        return struct.pack("<I", spec.fid(ref))

    overrides["EDID"] = [zstr(npc["edid"])]
    if "name" in npc:
        overrides["FULL"] = [text("strings", npc["name"])]
    if "shortName" in npc:
        overrides["SHRT"] = [text("strings", npc["shortName"])]
    if "voiceType" in npc:
        overrides["VTCK"] = [fid(npc["voiceType"])]
    if "race" in npc:
        overrides["RNAM"] = [fid(npc["race"])]
    if "class" in npc:
        overrides["CNAM"] = [fid(npc["class"])]
    if "combatStyle" in npc:
        overrides["ZNAM"] = [fid(npc["combatStyle"])]
    if "defaultOutfit" in npc:
        overrides["DOFT"] = [fid(npc["defaultOutfit"])]

    if "factions" in npc:
        # UESP NPC_/SNAM: formid + int8 rank + int8[3] unused. CK and mature
        # followers write -1 as FF 00 00 00, not int32 0xFFFFFFFF.
        overrides["SNAM"] = [
            struct.pack("<I", spec.fid(f["faction"])) +
            bytes([int(f.get("rank", 0)) & 0xFF, 0, 0, 0])
            for f in npc["factions"]
        ]
    if "packages" in npc:
        overrides["PKID"] = [fid(p) for p in npc["packages"]]
    if "perks" in npc:
        overrides["PRKZ"] = [struct.pack("<I", len(npc["perks"]))]
        overrides["PRKR"] = [struct.pack("<II", spec.fid(p), 1) for p in npc["perks"]]
    if "items" in npc:
        overrides["COCT"] = [struct.pack("<I", len(npc["items"]))]
        overrides["CNTO"] = [
            struct.pack("<II", spec.fid(i["item"]), int(i.get("count", 1)))
            for i in npc["items"]
        ]

    # Face / appearance fields belong to the Atelier pipeline (S4), not v0.1.
    # The specimen carries Auri's own head parts; drop them all for S3.
    drop = set(npc.get("drop", []))
    if "dropAppearance" in npc:
        drop.update(npc["dropAppearance"])
    for tag in ("WNAM", "ATKR", "ECOR"):
        drop.add(tag)  # specimen-specific: Auri's own skin / attack race / combat reaction

    # Numeric overrides from the spec (e.g. weight must match the preset's 70).
    if "height" in npc:
        overrides["NAM6"] = [struct.pack("<f", float(npc["height"]))]
    if "weight" in npc:
        overrides["NAM7"] = [struct.pack("<f", float(npc["weight"]))]
    if "skinRGB" in npc:
        overrides["QNAM"] = [struct.pack("<3f", *[float(v) for v in npc["skinRGB"]])]

    # Behaviour-field overrides (de-Lydia). Each entry is either {"hex": "..."}
    # for a full replacement, or {"prefixHex": "...", "replace": "..."} to swap a
    # leading byte range while keeping the rest of the CK specimen verbatim.
    for tag, rule in npc.get("subrecordOverrides", {}).items():
        base_list = overrides.get(tag, groups.get(tag, []))
        if not base_list:
            continue
        base = base_list[0]
        if "hex" in rule:
            new = bytes.fromhex(rule["hex"])
        elif "prefixHex" in rule:
            prefix = bytes.fromhex(rule["prefixHex"])
            repl = bytes.fromhex(rule["replace"])
            if len(repl) != len(prefix):
                raise ValueError(f"{tag}: prefix/replace length mismatch")
            new = repl + base[len(prefix):]
        else:
            continue
        overrides[tag] = [new]

    # --- Appearance from the archived RaceMenu Atelier JSON (S4) --------------
    # Byte layouts are verified against both the Lydia CK specimen and
    # AtelierNPCFaceCore.pas (ApplyFace / WriteTintLayers).
    tint_rows = []   # [(TINI bytes, TINC bytes, TINV bytes, TIAS bytes), ...]
    ftst = None
    if face is not None:
        rec = face["record"]

        # PNAM: one 4-byte master-indexed FormID per head part.
        overrides["PNAM"] = [fid(_json_ref(p)) for p in rec["headParts"]]

        # HCLF: point at the local CLFM created from colorForms in the spec.
        if "hairColor" in npc:
            overrides["HCLF"] = [fid(npc["hairColor"])]

        # FTST: the specimen has none; injected before NAM9 (xEdit canonical).
        if rec.get("faceTextureSet"):
            ftst = fid(_json_ref(rec["faceTextureSet"]))

        # QNAM: JSON skinTone is 0..255; the record stores 0..1 floats.
        # Verified: Lydia 0x3F4ECED0 (=0.81) <=> xEdit edit value 207.
        overrides["QNAM"] = [struct.pack("<3f", *[v / 255.0 for v in rec["skinTone"]])]

        # NAM9: exactly 19 floats; the last is FLT_MAX (unset sentinel).
        overrides["NAM9"] = [struct.pack(
            "<%df" % len(rec["morphs"]), *[float(v) for v in rec["morphs"]])]

        # NAMA: unsigned, signed, unsigned, unsigned (Atelier WriteUnsigned).
        fp = rec["faceParts"]
        overrides["NAMA"] = [struct.pack("<IiII", int(fp[0]), int(fp[1]),
                                         int(fp[2]), int(fp[3]))]

        # NAM6 / NAM7 come from the exported face, not the hand-written spec.
        overrides["NAM6"] = [struct.pack("<f", float(rec["height"]))]
        overrides["NAM7"] = [struct.pack("<f", float(rec["weight"]))]

        # Tint layers: TINI/TINC/TINV/TIAS are interleaved 4-tuples. Writing
        # all TINI then all TINC would break the engine's struct parser.
        for layer in rec["tintLayers"]:
            tint_rows.append((
                struct.pack("<H", int(layer["index"])),
                struct.pack("<4B", *[int(v) for v in layer["color"]], 0),
                struct.pack("<I", int(round(float(layer["value"]) * 100))),
                struct.pack("<H", int(layer["preset"]) & 0xFFFF),
            ))

    # When a face is supplied the appearance tags must not be dropped.
    if face is not None:
        for tag in ("PNAM", "HCLF", "QNAM", "NAM9", "NAMA",
                    "TINI", "TINC", "TINV", "TIAS"):
            drop.discard(tag)

    # The Lydia specimen has no perk subrecords (she is a plain housecarl).
    # CK places PRKZ/PRKR immediately before COCT/CNTO (verified against
    # 018Auri.esp NPC_ 0x05000D63), so inject them at that point instead of
    # silently dropping them.
    injected = set()
    tint_emitted = False

    def emit(tag, values):
        chunk = b""
        for value in values:
            chunk += sub(tag, value)
        return chunk

    body = b""
    for tag, defaults in groups.items():
        if tag in drop:
            continue
        if tag == "COCT" and "PRKZ" not in groups and "PRKZ" in overrides:
            body += emit("PRKZ", overrides["PRKZ"])
            body += emit("PRKR", overrides.get("PRKR", []))
            injected.update(("PRKZ", "PRKR"))
        # FTST lives between QNAM and NAM9 in xEdit's NPC_ layout.
        if tag == "NAM9" and ftst is not None and "FTST" not in injected:
            body += sub("FTST", ftst)
            injected.add("FTST")
        if tag in ("TINI", "TINC", "TINV", "TIAS"):
            if not tint_emitted:
                for row in tint_rows:
                    for t, v in zip(("TINI", "TINC", "TINV", "TIAS"), row):
                        body += sub(t, v)
                tint_emitted = True
            injected.add(tag)
            continue
        values = overrides.get(tag, defaults)
        body += emit(tag, values)
        if tag in overrides:
            injected.add(tag)

    # Robustness: if the specimen had no tint tags, emit them at the end.
    if tint_rows and not tint_emitted:
        for row in tint_rows:
            for t, v in zip(("TINI", "TINC", "TINV", "TIAS"), row):
                body += sub(t, v)
    if ftst is not None and "FTST" not in injected:
        body += sub("FTST", ftst)

    # Any override tag absent from the specimen (e.g. SHRT on some NPCs) still
    # has to be written; append in the order the spec declared them.
    for tag, values in overrides.items():
        if tag not in injected and tag not in drop:
            body += emit(tag, values)
    return record("NPC_", spec.fid(npc["edid"]), body)
