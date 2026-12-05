#!/usr/bin/env python3
"""Generate Posy voice audition clips with Kokoro-82M.

The four lines are the frozen English VO text from v0.2 requirements §3–§4.
Each output WAV is one candidate voice reading all four lines with short gaps.

Usage:
  .venv-voice/Scripts/python.exe tools/voice/generate_voice_auditions.py \
    --out voice-poc/auditions \
    --manifest voice-poc/manifest.json
"""
import argparse
import hashlib
import json
from pathlib import Path

import soundfile as sf
import torch
from kokoro import KPipeline

SAMPLE_RATE = 24000
SEED = 0

LINES = [
    {
        "id": "INTRO_04",
        "text": "So, where are you headed next? Take me along. I promise I won't pick the most sensible road.",
    },
    {
        "id": "TAVERN_01",
        "text": "If there's no seat, nobody's written 'no sitting' on the rafters.",
    },
    {
        "id": "COMBAT_01",
        "text": "Out of the way—I've got this!",
    },
    {
        "id": "SNEAK_01",
        "text": "I'm crouching fine. The ground's just uneven.",
    },
]

VOICES = [
    {"id": "af_heart", "note": "Official trait: heart; highest overall grade A"},
    {"id": "af_bella", "note": "Official trait: fire; overall grade A-, long training"},
    {"id": "af_nicole", "note": "Official trait: headphones; overall grade B-"},
    {"id": "af_aoede", "note": "Bright female voice; overall grade C+"},
    {"id": "af_kore", "note": "Female voice; overall grade C+"},
    {"id": "af_sarah", "note": "Female voice; overall grade C+"},
]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="voice-poc/auditions")
    ap.add_argument("--manifest", default="voice-poc/manifest.json")
    ap.add_argument("--gap-ms", type=int, default=450)
    args = ap.parse_args()

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = Path(args.manifest)
    manifest_path.parent.mkdir(parents=True, exist_ok=True)

    torch.manual_seed(SEED)
    pipeline = KPipeline(lang_code="a")
    gap = torch.zeros(int(SAMPLE_RATE * args.gap_ms / 1000))

    records = []
    for voice in VOICES:
        clips = []
        line_info = []
        for line in LINES:
            pieces = []
            for _gs, _ps, audio in pipeline(line["text"], voice=voice["id"], speed=1.0):
                pieces.append(audio)
            if not pieces:
                raise RuntimeError(f"No audio produced for {voice['id']} / {line['id']}")
            audio = torch.cat(pieces)
            clips.append(audio)
            clips.append(gap)
            line_info.append({"id": line["id"], "text": line["text"], "samples": int(audio.numel())})

        clip = torch.cat(clips[:-1])
        wav_path = out_dir / f"{voice['id']}.wav"
        sf.write(wav_path, clip.numpy(), SAMPLE_RATE)
        records.append(
            {
                "voice": voice["id"],
                "note": voice["note"],
                "path": wav_path.as_posix(),
                "sha256": sha256(wav_path),
                "sample_rate": SAMPLE_RATE,
                "duration_seconds": round(clip.numel() / SAMPLE_RATE, 3),
                "lines": line_info,
            }
        )
        print(f"{voice['id']}: {wav_path} ({records[-1]['duration_seconds']}s)")

    manifest = {
        "purpose": "Posy v0.2 voice audition",
        "model": "hexgrad/Kokoro-82M",
        "lang_code": "a",
        "seed": SEED,
        "speed": 1.0,
        "sample_rate": SAMPLE_RATE,
        "torch_version": torch.__version__,
        "selection_status": "pending_user_choice",
        "voices": records,
    }
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"manifest: {manifest_path}")


if __name__ == "__main__":
    main()
