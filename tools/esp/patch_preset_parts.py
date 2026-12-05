#!/usr/bin/env python3
"""Patch specific head parts in a .jslot by EditorID/identifier, then recompute
load-order formIds. Used to repair the shipped Posy preset against this machine:
  - PraedysHornsRMIntegration.esp (absent) -> PraedysHorns_RaceMenu.esp RmPHorns11
  - stale BDOr hair FormID -> _BDO_Wavey

    python patch_preset_parts.py <in.jslot> <out.jslot> \
        --replace '2=PraedysHorns_RaceMenu.esp|0000080F' \
        --replace '5=[Dint999] BDOr_Hairstyles.esp|00003EAB'
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fix_preset_formids import find_plugin_file, read_loadorder


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inp")
    ap.add_argument("out")
    ap.add_argument("--replace", action="append", default=[],
                    help="index=newPlugin|newLocalHex (0-based headParts index)")
    ap.add_argument("--loadorder", required=True)
    ap.add_argument("--mods", required=True)
    a = ap.parse_args()

    j = json.load(open(a.inp, encoding="utf-8"))
    for r in a.replace:
        idx_s, ident = r.split("=", 1)
        idx = int(idx_s)
        j["headParts"][idx]["formIdentifier"] = ident

    plugins = read_loadorder(a.loadorder)
    pidx = {n.lower(): i for i, n in enumerate(plugins)}
    esl = {}
    slot_of = {}
    slot = 0
    for name in plugins:
        f = find_plugin_file(a.mods, name)
        flag = False
        if f:
            with open(f, "rb") as fh:
                head = fh.read(12)
            if len(head) >= 12:
                flag = bool(int.from_bytes(head[8:12], "little") & 0x200)
        esl[name.lower()] = flag
        if flag:
            slot_of[name.lower()] = slot
            slot += 1

    for p in j["headParts"]:
        ident = p.get("formIdentifier", "")
        if "|" not in ident:
            continue
        plugin, hexid = ident.split("|", 1)
        key = plugin.strip().lower()
        if key not in pidx:
            print(f"WARN not in load order: {plugin}")
            continue
        local = int(hexid, 16)
        if esl.get(key):
            p["formId"] = 0xFE000000 | (slot_of[key] << 12) | (local & 0xFFF)
        else:
            p["formId"] = (pidx[key] << 24) | (local & 0xFFFFFF)
        print(f"{plugin}|{hexid} -> 0x{p['formId']:08X}")

    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(j, fh, indent=2, ensure_ascii=False)
    print(f"wrote {a.out}")


if __name__ == "__main__":
    main()
