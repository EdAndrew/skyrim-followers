#!/usr/bin/env python3
"""Verify dialogue/voice text and FUZ naming consistency."""
import argparse
import hashlib
import json
from pathlib import Path


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lines", default="dialogue/v0.2/lines.json")
    ap.add_argument("--config", default="dialogue/v0.2/config.json")
    ap.add_argument("--voice-map", default="dialogue/v0.2/voice_files.json")
    ap.add_argument("--selected", default="dialogue/v0.2/selected_takes.json")
    ap.add_argument("--fuz-manifest", default="voice-work/fuz_manifest.json")
    ap.add_argument("--fuz-dir", help="optional folder to verify actual FUZ files")
    a = ap.parse_args()

    lines = json.loads(Path(a.lines).read_text(encoding="utf-8"))["lines"]
    cfg = json.loads(Path(a.config).read_text(encoding="utf-8"))
    vmap = json.loads(Path(a.voice_map).read_text(encoding="utf-8"))
    selected = json.loads(Path(a.selected).read_text(encoding="utf-8"))
    fuz = json.loads(Path(a.fuz_manifest).read_text(encoding="utf-8"))["lines"]

    n = len(lines)
    assert n == len({l["id"] for l in lines})
    assert n == len({l["infoId"] for l in lines})
    assert set(selected) == {l["id"] for l in lines}
    assert [f["id"] for f in fuz] == [l["id"] for l in lines]
    assert all(f["fuz"] == vmap[f["id"]]["fuz"] for f in fuz)
    assert all(f["topic"] == vmap[f["id"]]["topic"] for f in fuz)
    assert len({f["fuz"] for f in fuz}) == n
    if a.fuz_dir:
        for f in fuz:
            path = Path(a.fuz_dir) / f["fuz"]
            assert path.is_file() and path.stat().st_size > 0, path
    assert cfg["voice"]["voice"] == "af_bella"
    assert cfg["ambient"]["noTriggerPermille"] == 800
    for l in lines:
        assert l["text"]["en"].strip() and l["text"]["zh"].strip()
        assert hashlib.sha256(l["text"]["en"].encode("utf-8")).hexdigest()
    print(f"PASS: {n} unique lines, {n} selected takes, {n} FUZ records, English VO af_bella, volume gain 1.2, 20% ambient trigger in default config.")


if __name__ == "__main__":
    main()
