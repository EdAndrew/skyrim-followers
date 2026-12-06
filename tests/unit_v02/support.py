"""Shared helpers for the v0.2 unit tests (stdlib only)."""
import json
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC = ROOT / "esp/src/plugin.json"
LINES = ROOT / "dialogue/v0.2/lines.json"
CONFIG = ROOT / "dialogue/v0.2/config.json"
VOICE_MAP = ROOT / "dialogue/v0.2/voice_files.json"
BUILD_ESP = ROOT / "tools/esp/build_esp.py"
VERIFY_VOICE = ROOT / "tools/voice/verify_voice.py"
DEPLOY = ROOT / "tools/voice/deploy_v02.py"


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def build_v02(tmp: Path, dialogue=True):
    """Build the plugin into tmp/main and return the ESP path."""
    main = tmp / "main"
    cmd = [sys.executable, str(BUILD_ESP), str(SPEC), "--out", str(main),
           "--forms", str(tmp / "forms.json")]
    if dialogue:
        cmd += ["--dialogue", str(LINES), "--config", str(CONFIG),
                "--l10n-out", str(tmp / "l10n")]
    subprocess.run(cmd, cwd=ROOT, check=True, capture_output=True, text=True)
    return main / "PSY_Posy.esp"


def iter_records(data: bytes, start=0, end=None, parent=None):
    """Yield (sig, formid, flags, body, parent) from a plugin byte buffer."""
    if end is None:
        end = len(data)
    pos = start
    while pos + 24 <= end:
        sig = data[pos:pos + 4]
        size, flags, formid = struct.unpack_from("<III", data, pos + 4)
        if size < 0 or pos + size > end:
            return
        if sig == b"GRUP":
            # GRUP size includes its 24-byte header; its second header field
            # is the group label (the second field in a record is flags).
            group_body = data[pos + 24:pos + size]
            yield from iter_records(group_body, 0, len(group_body), flags)
            pos += size
        else:
            # Record size excludes the 24-byte header.
            body = data[pos + 24:pos + 24 + size]
            yield sig.decode("ascii", "replace"), formid, flags, body, parent
            pos += 24 + size


def subrecords(body: bytes):
    """Yield (tag, data) with XXXX extended-size support."""
    pos = 0
    extended = None
    while pos + 6 <= len(body):
        tag = body[pos:pos + 4]
        size = struct.unpack_from("<H", body, pos + 4)[0]
        pos += 6
        if tag == b"XXXX":
            extended = struct.unpack_from("<I", body, pos)[0]
            pos += 4
            continue
        actual = extended if extended is not None else size
        extended = None
        if pos + actual > len(body):
            return
        yield tag.decode("ascii", "replace"), body[pos:pos + actual]
        pos += actual


def parse_plugin(path: Path):
    records = []
    for sig, formid, flags, body, parent in iter_records(Path(path).read_bytes()):
        subs = {}
        for tag, value in subrecords(body):
            subs.setdefault(tag, []).append(value)
        records.append({"sig": sig, "formid": formid, "flags": flags,
                        "subs": subs, "parent": parent})
    return records


def zstr(value: bytes) -> str:
    return value.split(b"\0", 1)[0].decode("utf-8")


def u32(value: bytes) -> int:
    return struct.unpack("<I", value)[0]


def f32(value: bytes) -> float:
    return struct.unpack("<f", value)[0]


def ctda(value: bytes):
    """Decode a CTDA conditional into flags, function id, value, param1."""
    if len(value) < 32:
        raise ValueError("short CTDA")
    return {
        "flags": value[0],
        "value": struct.unpack_from("<f", value, 4)[0],
        "func": struct.unpack_from("<H", value, 8)[0],
        "param1": struct.unpack_from("<I", value, 12)[0],
    }


def records_by_sig(records, sig):
    return [r for r in records if r["sig"] == sig]


def info_by_local(records):
    return {r["formid"] & 0xFFFFFF: r for r in records_by_sig(records, "INFO")}


def dial_edids(records):
    return {
        r["formid"]: zstr(r["subs"]["EDID"][0])
        for r in records_by_sig(records, "DIAL")
    }


def parse_strings(path: Path, kind="ilstrings"):
    data = Path(path).read_bytes()
    count, blob_len = struct.unpack_from("<II", data, 0)
    entries = []
    offset = 8
    for _ in range(count):
        sid, blob_offset = struct.unpack_from("<II", data, offset)
        offset += 8
        entries.append((sid, blob_offset))
    blob = data[offset:offset + blob_len]
    result = {}
    for sid, blob_offset in entries:
        if kind.lower() == "strings":
            raw = blob[blob_offset:].split(b"\0", 1)[0]
        else:
            length = struct.unpack_from("<I", blob, blob_offset)[0]
            raw = blob[blob_offset + 4:blob_offset + 4 + length]
        result[sid] = raw.decode("utf-8").rstrip("\0")
    return result


def write_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
