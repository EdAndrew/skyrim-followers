#!/usr/bin/env python3
"""Extract NPC_ subrecord byte layout from a CK-made plugin into a JSON template.

The specimen method: instead of guessing subrecord order / byte values, take them
verbatim from a plugin produced by Creation Kit. build_esp.py then replaces only
the fields listed in the spec.

    python extract_npc_template.py <plugin.esp> <localFormID> <out.json>
"""
import argparse, json, os, sys

sys.path.insert(0, r"C:\Users\27045\.workbuddy\skills\skyrim-mod-dev\scripts")
from skyrim_common import Plugin, subrecords


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plugin")
    ap.add_argument("form_id", help="local form ID, e.g. 0x000D63")
    ap.add_argument("out")
    a = ap.parse_args()

    target = int(a.form_id, 16)
    plugin = Plugin(a.plugin)
    found = None
    for typ, rid, flags, body in plugin.records({b"NPC_"}):
        # rid carries the master index in the top byte; compare the local 24-bit part.
        if (rid & 0x00FFFFFF) == target:
            found = (rid, flags, body)
            break
    if found is None:
        sys.exit(f"NPC_ {a.form_id} not found in {a.plugin}")

    rid, flags, body = found
    subs = []
    for tag, value in subrecords(body):
        subs.append({"tag": tag.decode("latin1"), "hex": value.hex()})

    out = {
        "source": os.path.basename(a.plugin),
        "sourceFormID": f"0x{rid:08X}",
        "recordFlags": flags,
        "compressed": bool(flags & 0x40000),
        "subrecords": subs,
    }
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2, ensure_ascii=False)
    print(f"{a.plugin}: NPC_ 0x{rid:08X}, {len(subs)} subrecords -> {a.out}")
    for s in subs:
        print(f"  {s['tag']:5s} {len(s['hex']) // 2:4d} B  {s['hex'][:48]}")


if __name__ == "__main__":
    main()
