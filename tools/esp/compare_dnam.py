#!/usr/bin/env python3
"""Print DNAM/CombatStyle/AIDT/voice for NPCs matching a signature filter, for use as
specimens. Reads Skyrim.esm NPC_ records directly.

    python compare_dnam.py <plugin> --class <formid> [--name <substr>]
"""
import argparse
import struct
import zlib


def subrecords(body):
    out, p, n = [], 0, len(body)
    while p + 6 <= n:
        tag = body[p:p + 4].decode("latin1", "ignore")
        size = struct.unpack_from("<H", body, p + 4)[0]
        out.append((tag, body[p + 6:p + 6 + size]))
        p += 6 + size
    return out


def walk(buf, cb, base=0):
    p, n = 0, len(buf)
    while p + 24 <= n:
        sig = buf[p:p + 4]
        if sig == b"GRUP":
            size = struct.unpack_from("<I", buf, p + 4)[0]
            walk(buf[p + 24:p + size], cb, base + p + 24)
            p += size
            continue
        size = struct.unpack_from("<I", buf, p + 4)[0]
        flags = struct.unpack_from("<I", buf, p + 8)[0]
        fid = struct.unpack_from("<I", buf, p + 12)[0] & 0x00FFFFFF
        if sig == b"NPC_":
            body = buf[p + 24:p + 24 + size]
            if flags & 0x40000:
                body = zlib.decompress(body[4:])
            cb(fid, subrecords(body))
        p += 24 + size


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plugin")
    ap.add_argument("--class", dest="cls", default="0x00013181")
    ap.add_argument("--race", dest="race", default="")
    ap.add_argument("--voice", dest="voice", default="")
    ap.add_argument("--name", default="")
    ap.add_argument("--limit", type=int, default=12)
    ap.add_argument("--dnam-len", type=int, default=0)
    a = ap.parse_args()
    data = open(a.plugin, "rb").read()
    he = 24 + struct.unpack_from("<I", data, 4)[0]
    cls = (int(a.cls, 16) & 0x00FFFFFF) if a.cls.strip() else 0
    rows = []

    def cb(fid, subs):
        d = {}
        for t, v in subs:
            d.setdefault(t, v)
        cnam = struct.unpack("<I", d["CNAM"])[0] & 0x00FFFFFF if "CNAM" in d else 0
        if a.cls and cnam != cls:
            return
        if a.race:
            rnam = struct.unpack("<I", d["RNAM"])[0] & 0x00FFFFFF if "RNAM" in d else 0
            if rnam != int(a.race, 16) & 0x00FFFFFF:
                return
        if a.voice:
            vtck = struct.unpack("<I", d["VTCK"])[0] & 0x00FFFFFF if "VTCK" in d else 0
            if vtck != int(a.voice, 16) & 0x00FFFFFF:
                return
        edid = d.get("EDID", b"").split(b"\0")[0].decode("latin1", "ignore")
        if a.name.lower() not in edid.lower():
            return
        if a.dnam_len and len(d.get("DNAM", b"")) != a.dnam_len:
            return
        rows.append((fid, edid, d))

    walk(data[he:], cb, he)
    print(f"matched {len(rows)} NPC_ with class 0x{cls:08X}")
    for fid, edid, d in rows[:a.limit]:
        vtck = struct.unpack("<I", d["VTCK"])[0] & 0x00FFFFFF if "VTCK" in d else 0
        zn = struct.unpack("<I", d["ZNAM"])[0] & 0x00FFFFFF if "ZNAM" in d else 0
        acbs = struct.unpack("<I", d["ACBS"][:4])[0] if "ACBS" in d else 0
        print(f"\n0x{fid:08X} {edid}  acbs=0x{acbs:08X} vtck=0x{vtck:08X} csty=0x{zn:08X}")
        print("  DNAM:", d.get("DNAM", b"").hex())
        print("  AIDT:", d.get("AIDT", b"").hex())


if __name__ == "__main__":
    main()
