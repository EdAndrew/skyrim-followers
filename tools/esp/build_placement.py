#!/usr/bin/env python3
"""Generate a standalone world-placement patch ESP from a JSON spec.

Places NPC references (ACHR) into an existing vanilla cell without overriding
the CELL record itself. The placed references live in the cell's temporary
children GRUP (type 9, labelled with the CELL FormID), which is how the engine
associates them with the cell.

The main plugin (PSY_Posy.esp) is an ESPFE produced by build_esp.py and must
never be opened/saved by CK. This patch is a separate regular ESP so CK and
the JSON-as-single-source-of-truth invariant both stay intact.

Layout verified against Skyrim.esm specimens in WhiterunTempleofKynareth:
  T03MauriceREF  ACHR: EDID, NAME, XLCN, DATA(pos3f+rot3f)
  CELL 0x000165A7 children GRUP: type 8 (persistent) + type 9 (temporary)

Usage:
    python build_placement.py esp/placement/plugin.json \
        --loadorder E:/games/mo2/profiles/Default/loadorder.txt \
        --out build/placement
"""
import argparse
import json
import os
import struct

FORM_VERSION = 44
VC = 0x357D
HEDR_VERSION = 1.71


def die(msg):
    raise SystemExit("ERROR: " + msg)


def zstr(text):
    return text.encode("utf-8") + b"\0"


def sub(tag, data):
    if len(data) > 0xFFFF:
        return b"XXXX" + struct.pack("<HI", 4, len(data)) + tag.encode() + struct.pack("<H", 0) + data
    return tag.encode("ascii") + struct.pack("<H", len(data)) + data


def record(tag, form_id, body, flags=0):
    return tag.encode("ascii") + struct.pack("<IIIIHH", len(body), flags, form_id, VC, FORM_VERSION, 0) + body


def group(label, gtype, content):
    label = label.encode("ascii") if isinstance(label, str) else struct.pack("<I", label)
    return b"GRUP" + struct.pack("<I4sIII", 24 + len(content), label, gtype, VC, 0) + content


def load_order(path):
    names = []
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            names.append(line)
    return names


_cache_plugin_paths = {}
_data_dir = None


def register_data_dir(path):
    global _data_dir
    _data_dir = path


def find_plugin(mods_dir, name):
    """Resolve a plugin to an actual file under MO2 mods or the game Data dir."""
    if name in _cache_plugin_paths:
        return _cache_plugin_paths[name]
    for root in (mods_dir, _data_dir):
        if not root:
            continue
        direct = os.path.join(root, name)
        if os.path.isfile(direct):
            _cache_plugin_paths[name] = direct
            return direct
    target = name.lower()
    for root in (mods_dir, _data_dir):
        if not root:
            continue
        for dirpath, _dirs, files in os.walk(root):
            for f in files:
                if f.lower() == target:
                    path = os.path.join(dirpath, f)
                    _cache_plugin_paths[name] = path
                    return path
    return None


def plugin_flags(path):
    """Read TES4 flags. Returns None if file missing."""
    if not path or not os.path.isfile(path):
        return None
    with open(path, "rb") as fh:
        head = fh.read(24)
    if len(head) < 24 or head[:4] != b"TES4":
        return None
    return struct.unpack_from("<I", head, 8)[0]


def esl_slot(loadorder_path, mods_dir, plugin_name):
    """Compute the FE slot for an ESL-flagged plugin.

    ESL compacted slots are assigned in load-order among ESL plugins only.
    The runtime FormID is 0xFE000000 | (slot << 12) | (local & 0xFFF).
    """
    names = load_order(loadorder_path)
    slot = -1
    for name in names:
        flags = plugin_flags(find_plugin(mods_dir, name))
        if flags is None:
            continue
        if flags & 0x200:  # ESL flag
            slot += 1
            if name.lower() == plugin_name.lower():
                return slot
    die(f"ESL plugin {plugin_name} not found (or not ESL-flagged) in load order")


def npc_form_id(spec_fid, loadorder_path, mods_dir):
    """Resolve the NPC reference to a full load-order FormID."""
    plugin = spec_fid["plugin"]
    local = int(spec_fid["localId"], 16)
    flags = plugin_flags(find_plugin(mods_dir, plugin))
    if flags is None:
        die(f"master plugin not found in mods dir: {plugin}")
    if flags & 0x200:
        slot = esl_slot(loadorder_path, mods_dir, plugin)
        fid = 0xFE000000 | (slot << 12) | (local & 0xFFF)
        return fid, f"ESL slot=0x{slot:03X}"
    names = load_order(loadorder_path)
    try:
        idx = names.index(plugin)
    except ValueError:
        die(f"{plugin} not in load order")
    return (idx << 24) | (local & 0xFFFFFF), f"full plugin index=0x{idx:02X}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--loadorder", required=True)
    ap.add_argument("--mods", required=True, help="MO2 mods directory (to read plugin flags)")
    ap.add_argument("--data", default="E:/steam/steamapps/common/Skyrim Special Edition/Data",
                    help="game Data directory (for base/CC plugins not in mods)")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    # Register the game Data dir as a second root for plugin lookup.
    register_data_dir(args.data)

    with open(args.spec, encoding="utf-8") as fh:
        s = json.load(fh)

    masters = s["masters"]
    own_index = len(masters)
    cell_fid = int(s["cell"]["formId"], 16)

    # Build ACHR records
    achrs = b""
    records = 0
    for p in s["placements"]:
        fid, how = npc_form_id(p["npc"], args.loadorder, args.mods)
        print(f"  {p['editorId']}: NPC FormID 0x{fid:08X} ({how})")
        body = sub("EDID", zstr(p["editorId"]))
        body += sub("NAME", struct.pack("<I", fid))
        body += sub("XLCN", struct.pack("<I", int(s["cell"]["locationFormId"], 16)))
        body += sub("DATA", struct.pack("<6f", *p["position"], *p["rotation"]))
        achrs += record("ACHR", (own_index << 24) | int(p["localId"], 16), body, flags=p.get("flags", 0))
        records += 1

    # TES4 header
    flags = (0x80 if s.get("localized") else 0) | (0x200 if s.get("light") else 0)
    next_object = max([int(p["localId"], 16) for p in s["placements"]]) + 1
    header = sub("HEDR", struct.pack("<fII", HEDR_VERSION, records + 1, next_object))
    header += sub("CNAM", zstr(s.get("author", "DEFAULT")))
    for m in masters:
        header += sub("MAST", zstr(m)) + sub("DATA", struct.pack("<Q", 0))
    header += sub("INTV", struct.pack("<I", 1))
    tes4 = b"TES4" + struct.pack("<IIIIHH", len(header), flags, 0, 0, FORM_VERSION, 0) + header

    # CELL block: one top-level CELL group containing a type-9 children GRUP.
    # No CELL record of our own: we reference the vanilla cell by GRUP label.
    cell_group = group(cell_fid, 9, achrs)
    out = group("CELL", 0, cell_group)

    os.makedirs(args.out, exist_ok=True)
    path = os.path.join(args.out, s["plugin"])
    with open(path, "wb") as fh:
        fh.write(tes4 + out)
    print(f"{s['plugin']}: {len(tes4 + out)} bytes, {records} ACHR, {len(out)} bytes payload -> {path}")


if __name__ == "__main__":
    main()
