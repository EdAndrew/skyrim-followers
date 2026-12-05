#!/usr/bin/env python3
"""Look up EditorIDs for a set of FormIDs in a Bethesda plugin.

Reads record headers/subrecords directly (no external libs). Only scans uncompressed
records; Skyrim.esm's PERK/NPC_/PACK/CLAS records are not compressed.

    python inspect_forms.py <plugin> 0x000BABED 0x00058F61 ...
"""
import struct
import sys
import zlib


def unpack_body(body, raw_size):
    """Decompress a TES4 compressed record body (first 4 bytes = uncompressed size)."""
    return zlib.decompress(body[4:]) if raw_size >= 4 else body


def scan(buf, found, wanted, base=0):
    p, n = 0, len(buf)
    while p + 24 <= n:
        sig = buf[p:p + 4]
        if sig == b"GRUP":
            size = struct.unpack_from("<I", buf, p + 4)[0]
            scan(buf[p + 24:p + size], found, wanted, base + p + 24)
            p += size
            continue
        size = struct.unpack_from("<I", buf, p + 4)[0]
        flags = struct.unpack_from("<I", buf, p + 8)[0]
        fid = struct.unpack_from("<I", buf, p + 12)[0] & 0x00FFFFFF
        if fid in wanted and fid not in found:
            body = buf[p + 24:p + 24 + size]
            if flags & 0x40000:
                body = unpack_body(body, size)
            edid = ""
            if body[:4] == b"EDID":
                ln = struct.unpack_from("<H", body, 4)[0]
                edid = body[6:6 + ln].split(b"\0")[0].decode("latin1", "ignore")
            found[fid] = (sig.decode("latin1", "ignore"), edid)
        p += 24 + size


def main():
    plugin = sys.argv[1]
    wanted = {int(x, 16) & 0x00FFFFFF for x in sys.argv[2:]}
    data = open(plugin, "rb").read()
    # TES4 is a record: 24-byte header + variable-size body (HEDR/CNAM/MAST/...).
    header_end = 24 + struct.unpack_from("<I", data, 4)[0]
    found = {}
    scan(data[header_end:], found, wanted, header_end)
    for fid in sorted(wanted):
        sig, edid = found.get(fid, ("?", ""))
        print(f"0x{fid:08X}  {sig:5s}  {edid}")


if __name__ == "__main__":
    main()
