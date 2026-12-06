#!/usr/bin/env python3
"""Encode selected WAVs to FUZ with local Skyrim LipGen tools.

Verified tools on this machine:
  LipGenerator.exe wav text -Language:USEnglish -OutputFileName:<lip>
  xWMAEncode.exe <wav> <xwm>
  fuz_extractor.exe -c <fuz> <lip> <xwm>
"""
import argparse
import os
import hashlib
import json
import subprocess
from pathlib import Path

DEFAULT_TOOLS = {
    "lip": "E:/steam/steamapps/common/Skyrim Special Edition/Tools/LipGen/LipGenerator/LipGenerator.exe",
    "xwm": "E:/steam/steamapps/common/Skyrim Special Edition/Tools/Audio/xwmaencode.exe",
    "fuz": "E:/steam/steamapps/common/Skyrim Special Edition/Tools/LipGen/LipGenerator/fuz_extractor.exe",
}
LIP_GENERATOR = DEFAULT_TOOLS["lip"]
XWMA_ENCODE = DEFAULT_TOOLS["xwm"]
FUZ_EXTRACTOR = DEFAULT_TOOLS["fuz"]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    global LIP_GENERATOR, XWMA_ENCODE, FUZ_EXTRACTOR
    ap = argparse.ArgumentParser()
    ap.add_argument("--lines", default="dialogue/v0.2/lines.json")
    ap.add_argument("--voice-map", default="dialogue/v0.2/voice_files.json")
    ap.add_argument("--selected", default="voice-work/selected")
    ap.add_argument("--out", default="voice-work/fuz")
    ap.add_argument("--manifest", default="voice-work/fuz_manifest.json")
    ap.add_argument("--limit", type=int)
    # Precedence: CLI argument > environment variable > built-in default.
    ap.add_argument("--lip-generator")
    ap.add_argument("--xwma-encode")
    ap.add_argument("--fuz-extractor")
    a = ap.parse_args()
    LIP_GENERATOR = a.lip_generator or os.environ.get("SKYRIM_LIP_GENERATOR") or DEFAULT_TOOLS["lip"]
    XWMA_ENCODE = a.xwma_encode or os.environ.get("SKYRIM_XWMA_ENCODE") or DEFAULT_TOOLS["xwm"]
    FUZ_EXTRACTOR = a.fuz_extractor or os.environ.get("SKYRIM_FUZ_EXTRACTOR") or DEFAULT_TOOLS["fuz"]

    lines = json.loads(Path(a.lines).read_text(encoding="utf-8"))["lines"]
    vmap = json.loads(Path(a.voice_map).read_text(encoding="utf-8"))
    if a.limit:
        lines = lines[:a.limit]
    selected = Path(a.selected)
    out = Path(a.out)
    work = out / "work"
    for p in (out, work):
        p.mkdir(parents=True, exist_ok=True)

    for tool in (LIP_GENERATOR, XWMA_ENCODE, FUZ_EXTRACTOR):
        if not Path(tool).is_file():
            raise SystemExit(f"missing required tool: {tool}")

    records = []
    for line in lines:
        lid = line["id"]
        wav = selected / f"{lid}.wav"
        if not wav.is_file():
            raise SystemExit(f"missing normalized WAV: {wav}")
        lip = work / f"{lid}.lip"
        xwm = work / f"{lid}.xwm"
        fuz = out / vmap[lid]["fuz"]

        subprocess.run([
            LIP_GENERATOR, str(wav), line["text"]["en"],
            "-Language:USEnglish", f"-OutputFileName:{lip}",
        ], check=True)
        subprocess.run([XWMA_ENCODE, str(wav), str(xwm)], check=True)
        subprocess.run([FUZ_EXTRACTOR, "-c", str(fuz), str(lip), str(xwm)], check=True)
        if not fuz.is_file() or fuz.stat().st_size == 0:
            raise SystemExit(f"FUZ not created: {fuz}")

        records.append({
            "id": lid, "topic": vmap[lid]["topic"], "infoId": vmap[lid]["infoId"],
            "fuz": fuz.name, "sha256": sha256(fuz),
        })
        print(f"{lid}: {fuz.name} ({fuz.stat().st_size} bytes)")

    manifest = {
        "model": "hexgrad/Kokoro-82M", "voice": "af_bella",
        "tools": {"lip": LIP_GENERATOR, "xwm": XWMA_ENCODE, "fuz": FUZ_EXTRACTOR},
        "lines": records,
    }
    Path(a.manifest).write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
