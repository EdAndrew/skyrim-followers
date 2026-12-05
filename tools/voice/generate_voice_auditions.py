#!/usr/bin/env python3
"""Generate Posy voice audition clips with Kokoro-82M.

The four lines are the frozen English VO text from v0.2 requirements §3–§4.
Each output WAV is one candidate voice reading all four lines with short gaps.

Usage:
  .venv-voice312/Scripts/python.exe tools/voice/generate_voice_auditions.py \
    --voice-set all-female \
    --out voice-poc/auditions-full \
    --manifest voice-poc/manifest-full.json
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

SHORTLIST_VOICES = [
    {"id": "af_heart", "lang": "a", "note": "Official trait: heart; highest overall grade A"},
    {"id": "af_bella", "lang": "a", "note": "Official trait: fire; overall grade A-, long training"},
    {"id": "af_nicole", "lang": "a", "note": "Official trait: headphones; overall grade B-"},
    {"id": "af_aoede", "lang": "a", "note": "Bright female voice; overall grade C+"},
    {"id": "af_kore", "lang": "a", "note": "Female voice; overall grade C+"},
    {"id": "af_sarah", "lang": "a", "note": "Female voice; overall grade C+"},
]

FULL_FEMALE_VOICES = [
    {"id": "af_heart", "lang": "a", "note": "US female, official grade A"},
    {"id": "af_alloy", "lang": "a", "note": "US female, official grade C"},
    {"id": "af_aoede", "lang": "a", "note": "US female, official grade C+"},
    {"id": "af_bella", "lang": "a", "note": "US female, fire trait, official grade A-"},
    {"id": "af_jessica", "lang": "a", "note": "US female, official grade D"},
    {"id": "af_kore", "lang": "a", "note": "US female, official grade C+"},
    {"id": "af_nicole", "lang": "a", "note": "US female, headphones trait, official grade B-"},
    {"id": "af_nova", "lang": "a", "note": "US female, official grade C"},
    {"id": "af_river", "lang": "a", "note": "US female, official grade D"},
    {"id": "af_sarah", "lang": "a", "note": "US female, official grade C+"},
    {"id": "af_sky", "lang": "a", "note": "US female, official grade C-, very short training"},
    {"id": "bf_alice", "lang": "b", "note": "UK female, official grade D"},
    {"id": "bf_emma", "lang": "b", "note": "UK female, official grade B-"},
    {"id": "bf_isabella", "lang": "b", "note": "UK female, official grade C"},
    {"id": "bf_lily", "lang": "b", "note": "UK female, official grade D"},
]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--voice-set", choices=["shortlist", "all-female"], default="shortlist")
    ap.add_argument("--out", default="voice-poc/auditions")
    ap.add_argument("--manifest", default="voice-poc/manifest.json")
    ap.add_argument("--gap-ms", type=int, default=450)
    args = ap.parse_args()

    voices = FULL_FEMALE_VOICES if args.voice_set == "all-female" else SHORTLIST_VOICES
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = Path(args.manifest)
    manifest_path.parent.mkdir(parents=True, exist_ok=True)

    torch.manual_seed(SEED)
    pipelines = {}
    gap = torch.zeros(int(SAMPLE_RATE * args.gap_ms / 1000))

    records = []
    for voice in voices:
        lang = voice["lang"]
        if lang not in pipelines:
            pipelines[lang] = KPipeline(lang_code=lang)
        pipeline = pipelines[lang]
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
                "lang_code": lang,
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
        "voice_set": args.voice_set,
        "lang_codes": sorted({v["lang"] for v in voices}),
        "seed": SEED,
        "speed": 1.0,
        "sample_rate": SAMPLE_RATE,
        "torch_version": torch.__version__,
        "selection_status": "expanded_audition" if args.voice_set == "all-female" else "pending_user_choice",
        "voices": records,
    }
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"manifest: {manifest_path}")


if __name__ == "__main__":
    main()
