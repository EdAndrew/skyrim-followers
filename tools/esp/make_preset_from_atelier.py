#!/usr/bin/env python3
"""Build a RaceMenu .jslot preset from a RaceMenu Atelier face export, using an
existing preset as the skeleton for fields Atelier does not record (body morphs,
overrides, transforms, face textures, tint colours).

Purpose: reproduce the CURRENT follower face in RaceMenu so it can be loaded with
`showracemenu` -> Presets -> Load and tweaked. Atelier's guide states overlays and
sculpt are not carried over, so the generated preset keeps the base preset's tint
colours (author's original palette) and applies an explicit texture remap for
missing overlay packs (e.g. SFO -> local FRECKLES collection).

    python make_preset_from_atelier.py <base.jslot> <atelier.json> <out.jslot> \
        [--remap "old=substr::new=path"] ...
"""
import argparse
import json
import os
import sys


def apply_remaps(texture, remaps):
    low = texture.lower()
    for needle, replacement in remaps:
        if needle in low:
            return replacement
    return texture


def build(base, face, remaps):
    j = dict(base)
    rec = face["record"]

    # head parts: Atelier's live set (23 parts incl. Horns 11 / BDOr hair).
    old = {p.get("formIdentifier", "").lower(): p.get("formId", 0)
           for p in base.get("headParts", [])}
    new_parts = []
    for p in rec["headParts"]:
        ident = f"{p['plugin']}|{p['formID']}"
        new_parts.append({
            "formId": old.get(ident.lower(), int(p["formID"], 16)),
            "formIdentifier": ident,
            "type": int(p["type"]),
        })
    j["headParts"] = new_parts

    # tint layers: the base preset's 30 layers carry the author's original RGBA
    # and are the palette baked into the shipped FaceTint. Keep that list as-is
    # (do not union in Atelier's differently-numbered layers), only remap paths
    # of overlay packs that are absent on this machine.
    tints = []
    for t in base.get("tintInfo", []):
        nt = dict(t)
        nt["texture"] = apply_remaps(t.get("texture", ""), remaps)
        tints.append(nt)
    j["tintInfo"] = tints

    # morphs: Atelier's 19 default sliders + face parts; keep custom/sculpt.
    morphs = dict(base.get("morphs", {}))
    default = dict(morphs.get("default", {}))
    default["morphs"] = [float(v) for v in rec["morphs"]]
    default["presets"] = [int(v) & 0xFFFFFFFF for v in rec["faceParts"]]
    morphs["default"] = default
    j["morphs"] = morphs

    # actor: keep the author's hair colour/head texture from the base preset;
    # only take weight from the export (the preset's value is authoritative for
    # colour because Atelier's hairColor form cannot map back to an RGB int here).
    actor = dict(base.get("actor", {}))
    actor["weight"] = float(rec.get("weight", actor.get("weight", 70)))
    j["actor"] = actor

    j["_source"] = (
        "Generated from RaceMenu Atelier export "
        f"{face.get('npc', {}).get('plugin', '?')}|{face.get('npc', {}).get('formID', '?')} "
        "by make_preset_from_atelier.py. Atelier does not carry overlays/sculpt; "
        "tint colours are inherited from the base preset."
    )
    return j


def parse_remap(s):
    if "=>" not in s:
        raise ValueError(f'bad remap (expected "needle=>new path"): {s}')
    needle, path = s.split("=>", 1)
    return needle.strip().lower(), path.strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("base")
    ap.add_argument("atelier")
    ap.add_argument("out")
    ap.add_argument("--remap", action="append", default=[],
                    help='texture remap "needle=>new path" (repeatable)')
    a = ap.parse_args()
    base = json.load(open(a.base, encoding="utf-8"))
    face = json.load(open(a.atelier, encoding="utf-8"))
    if face.get("format") != "RaceMenuAtelier.NPCFace":
        sys.exit("not a RaceMenu Atelier face export")
    remaps = [parse_remap(x) for x in a.remap]
    out = build(base, face, remaps)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2, ensure_ascii=False)
    print(f"wrote {a.out}: {len(out['headParts'])} parts, "
          f"{len(out['tintInfo'])} tints, remaps={len(remaps)}")


if __name__ == "__main__":
    main()
