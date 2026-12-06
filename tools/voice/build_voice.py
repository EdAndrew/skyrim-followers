#!/usr/bin/env python3
"""Generate candidate WAV takes for all frozen English VO lines with Kokoro.

Usage:
  .venv-voice312/Scripts/python.exe tools/voice/build_voice.py \
    --lines dialogue/v0.2/lines.json --config dialogue/v0.2/config.json \
    --candidates voice-work/candidates --takes 4
"""
import argparse
import hashlib
import json
from pathlib import Path

import soundfile as sf
import torch
from kokoro import KPipeline


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lines", default="dialogue/v0.2/lines.json")
    ap.add_argument("--config", default="dialogue/v0.2/config.json")
    ap.add_argument("--candidates", default="voice-work/candidates")
    ap.add_argument("--manifest", default="voice-work/candidate_manifest.json")
    ap.add_argument("--takes", type=int, default=4)
    ap.add_argument("--limit", type=int, help="only first N lines (smoke test)")
    a = ap.parse_args()

    cfg = json.loads(Path(a.config).read_text(encoding="utf-8"))["voice"]
    lines = json.loads(Path(a.lines).read_text(encoding="utf-8"))["lines"]
    if a.limit:
        lines = lines[:a.limit]
    torch.manual_seed(cfg["seed"])
    pipeline = KPipeline(lang_code=cfg["lang_code"])
    root = Path(a.candidates)
    root.mkdir(parents=True, exist_ok=True)
    records = []
    for line in lines:
        lid = line["id"]
        text = line["text"]["en"]
        folder = root / lid
        folder.mkdir(parents=True, exist_ok=True)
        files = []
        for take in range(1, a.takes + 1):
            pieces = []
            for _gs, _ps, audio in pipeline(text, voice=cfg["voice"], speed=cfg["speed"]):
                pieces.append(audio)
            if not pieces:
                raise RuntimeError(f"no audio for {lid}")
            wav = folder / f"take_{take}.wav"
            sf.write(wav, torch.cat(pieces).numpy(), cfg["sample_rate"])
            files.append({"take": take, "path": wav.as_posix(), "sha256": sha256(wav)})
        records.append({
            "id": lid, "text": text, "text_hash": hashlib.sha256(text.encode("utf-8")).hexdigest(),
            "files": files,
        })
        print(f"{lid}: {len(files)} takes")

    manifest = {
        "model": cfg["model"], "voice": cfg["voice"], "seed": cfg["seed"],
        "speed": cfg["speed"], "sample_rate": cfg["sample_rate"],
        "torch_version": torch.__version__, "takes_per_line": a.takes,
        "selection_status": "pending_manual_selection", "lines": records,
    }
    Path(a.manifest).write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"manifest: {a.manifest} ({len(records)} lines)")


if __name__ == "__main__":
    main()
