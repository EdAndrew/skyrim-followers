#!/usr/bin/env python3
"""Extract an NPC_ record from a (compressed) Bethesda plugin into the JSON template
format used by build_esp.py. Self-contained: handles GRUP recursion and zlib-compressed
records, unlike the old skill-script version that truncated DNAM to 48 bytes.

    python extract_npc_from_esm.py <plugin> <localFormID> <out.json>
"""
import argparse
import json
import os
import struct
import sys
import zlib


def subrecords(body):
    out, p, n = [], 0, len(body)
    while p + 6 <= n:
        tag = body[p:p + 4].decode("latin1", "ignore")
        size = struct.unpack_from("<H", body, p + 4)[0]
        out.append({"tag": tag, "hex": body[p + 6:p + 6 + size].hex()})
        p += 6 + size
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plugin")
    ap.add_argument("form_id")
    ap.add_argument("out")
    a = ap.parse_args()
    target = int(a.form_id, 16) & 0x00FFFFFF
    data = open(a.plugin, "rb").read()
    he = 24 + struct.unpack_from("<I", data, 4)[0]
    result = []

    def walk(buf):
        p, n = 0, len(buf)
        while p + 24 <= n and not result:
            sig = buf[p:p + 4]
            if sig == b"GRUP":
                size = struct.unpack_from("<I", buf, p + 4)[0]
                walk(buf[p + 24:p + size])
                p += size
                continue
            size = struct.unpack_from("<I", buf, p + 4)[0]
            flags = struct.unpack_from("<I", buf, p + 8)[0]
            fid = struct.unpack_from("<I", buf, p + 12)[0] & 0x00FFFFFF
            if sig == b"NPC_" and fid == target:
                body = buf[p + 24:p + 24 + size]
                if flags & 0x40000:
                    body = zlib.decompress(body[4:])
                result.append((fid, flags, subrecords(body)))
                return
            p += 24 + size

    walk(data[he:])
    if not result:
        sys.exit(f"NPC_ {a.form_id} not found in {a.plugin}")
    fid, flags, subs = result[0]
    out = {
        "source": os.path.basename(a.plugin),
        "sourceFormID": f"0x{fid:08X}",
        "recordFlags": flags,
        "compressed": bool(flags & 0x40000),
        "subrecords": subs,
    }
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2, ensure_ascii=False)
    print(f"{a.plugin}: NPC_ 0x{fid:08X}, {len(subs)} subrecords, "
          f"DNAM={next((s['hex'] for s in subs if s['tag']=='DNAM'), '')[:8]}... -> {a.out}")


if __name__ == "__main__":
    main()
