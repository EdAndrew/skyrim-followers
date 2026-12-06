#!/usr/bin/env python3
"""Encode selected WAVs to FUZ (LIP -> XWM -> FUZ).

Requires:
  - lip_tool: CK -GenerateLips or FaceFXWrapper command template
  - xwmaencode: xWMAEncode.exe path
  - fuz_tool: fuz_extractor.exe or LIPFuzer command template

Command templates use {wav}, {xwm}, {lip}, {fuz}, {text} placeholders.
No binary tool paths are guessed; pass them explicitly.
"""
import argparse
import hashlib
import json
import shlex
import subprocess
from pathlib import Path


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def run(template: str, **kw) -> None:
    if not template:
        return
    cmd = template.format(**kw)
    subprocess.run(shlex.split(cmd, posix=False), check=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lines", default="dialogue/v0.2/lines.json")
    ap.add_argument("--selected", default="voice-work/selected")
    ap.add_argument("--out", default="voice-work/fuz")
    ap.add_argument("--lip-template", default="", help="e.g. FaceFXWrapper.exe -i {wav} -t {text} -o {lip}")
    ap.add_argument("--xwmaencode", default="E:/games/tools/xTranslator 1.3.9a/_xTranslator/Tools/xWMAEncode.exe")
    ap.add_argument("--fuz-template", default="", help="e.g. fuz_extractor.exe -c {fuz} {xwm} {lip}")
    ap.add_argument("--manifest", default="voice-work/fuz_manifest.json")
    ap.add_argument("--limit", type=int)
    a = ap.parse_args()

    lines = json.loads(Path(a.lines).read_text(encoding="utf-8"))["lines"]
    if a.limit:
        lines = lines[:a.limit]
    selected = Path(a.selected)
    out = Path(a.out)
    work = out / "work"
    for p in (out, work):
        p.mkdir(parents=True, exist_ok=True)

    records = []
    for line in lines:
        lid = line["id"]
        wav = selected / f"{lid}.wav"
        if not wav.is_file():
            raise SystemExit(f"missing normalized WAV: {wav}")
        lip = work / f"{lid}.lip"
        xwm = work / f"{lid}.xwm"
        fuz = out / f"{lid}.fuz"
        run(a.lip_template, wav=str(wav), lip=str(lip), text=line["text"]["en"], fuz=str(fuz))
        if not a.lip_template:
            raise SystemExit("lip template required; no guessing LIP generator")
        subprocess.run([a.xwmaencode, str(wav), str(xwm)], check=True)
        run(a.fuz_template, fuz=str(fuz), xwm=str(xwm), lip=str(lip), wav=str(wav))
        if not a.fuz_template:
            raise SystemExit("FUZ template required; no guessing packer")
        records.append({"id": lid, "fuz": fuz.name, "sha256": sha256(fuz)})
        print(f"{lid}: {fuz.name}")

    manifest = {"lines": records}
    Path(a.manifest).write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
