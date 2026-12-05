#!/usr/bin/env python3
"""Patch a RaceMenu .jslot's headPart formId values to proper load-order form IDs.

RaceMenu loads a head part by formId (32-bit load-order ID); the high byte must be
the plugin's load-order index (or 0xFE for ESL compacted). formIdentifier alone is
not enough. Atelier exports only local IDs, so a preset generated from it needs
this patch before it can be loaded.

    python fix_preset_formids.py <preset.jslot> <loadorder.txt> <mods_dir> <out.jslot>

Algorithm:
  - loadorder.txt: skip '#' lines; index = line position (Skyrim.esm = 0).
  - ESL flag (TES4 flags bit 0x200):
      - non-ESL: formId = (index << 24) | (local & 0xFFFFFF)
      - ESL:      formId = 0xFE000000 | (slot << 12) | (local & 0xFFF)
        where slot = ordinal among ALL ESL-flagged plugins in load order.
  - formIdentifier = "<plugin>|<lowercase 6-hex local ID>"  (kept as-is; it is
    what humans read, the formId is what the engine resolves).
"""
import argparse
import glob
import json
import os
import struct
import sys


def read_loadorder(path):
    return [ln.strip() for ln in open(path, encoding="utf-8-sig")
            if ln.strip() and not ln.lstrip().startswith("#")]


def find_plugin_file(mods_dir, name):
    if not name.lower().endswith((".esp", ".esm", ".esl")):
        return None
    direct = os.path.join(mods_dir, name)
    if os.path.isfile(direct):
        return direct
    for depth in (2, 3):
        pattern = os.path.join(mods_dir, *(["*"] * (depth - 1)), name)
        hits = [h for h in glob.glob(pattern) if os.path.isfile(h)]
        if hits:
            return hits[0]
    hits = [h for h in glob.glob(os.path.join(mods_dir, "**", name), recursive=True)
            if os.path.isfile(h)]
    return hits[0] if hits else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("preset")
    ap.add_argument("loadorder")
    ap.add_argument("mods_dir")
    ap.add_argument("out")
    a = ap.parse_args()

    plugins = read_loadorder(a.loadorder)
    idx = {name.lower(): i for i, name in enumerate(plugins)}

    # Determine ESL flag and FE slot for every plugin in load order.
    esl, slot = {}, 0
    for name in plugins:
        f = find_plugin_file(a.mods_dir, name)
        flag = False
        if f:
            with open(f, "rb") as fh:
                head = fh.read(12)
            if len(head) >= 12:
                flag = bool(struct.unpack_from("<I", head, 8)[0] & 0x200)
        esl[name.lower()] = flag
        if flag:
            slot += 1

    j = json.load(open(a.preset, encoding="utf-8"))
    for p in j.get("headParts", []):
        ident = p.get("formIdentifier", "")
        if "|" not in ident:
            continue
        plugin, hexid = ident.split("|", 1)
        key = plugin.strip().lower()
        if key not in idx:
            print(f"WARN plugin not in load order: {plugin}")
            continue
        local = int(hexid, 16)
        if esl.get(key):
            # recompute the FE slot ordinal for this plugin
            s = 0
            for n in plugins[:idx[key]]:
                if esl.get(n.lower()):
                    s += 1
            new_id = 0xFE000000 | (s << 12) | (local & 0xFFF)
        else:
            new_id = (idx[key] << 24) | (local & 0xFFFFFF)
        p["formId"] = new_id
        print(f"{plugin}|{hexid} -> 0x{new_id:08X}  (idx=0x{idx[key]:02X}, esl={esl.get(key)})")

    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(j, fh, indent=2, ensure_ascii=False)
    print(f"wrote {a.out}")


if __name__ == "__main__":
    main()
