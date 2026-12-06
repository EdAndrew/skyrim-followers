#!/usr/bin/env python3
"""Normalize selected WAV takes to 44.1kHz / 16-bit / mono, peak <= -1 dBFS.

Usage:
  .venv-voice312/Scripts/python.exe tools/voice/normalize_wav.py \
    --selected dialogue/v0.2/selected_takes.json \
    --candidates voice-work/candidates --out voice-work/selected
"""
import argparse
import json
from pathlib import Path

import numpy as np
import soundfile as sf

TARGET_RATE = 44100
CEILING = 10 ** (-1.0 / 20.0)


def resample(data, src, dst):
    if src == dst:
        return data
    n = int(round(len(data) * dst / src))
    x = np.linspace(0, len(data) - 1, n)
    return np.interp(x, np.arange(len(data)), data).astype(np.float32)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--selected", default="dialogue/v0.2/selected_takes.json")
    ap.add_argument("--candidates", default="voice-work/candidates")
    ap.add_argument("--out", default="voice-work/selected")
    ap.add_argument("--sample-rate", type=int, default=TARGET_RATE)
    ap.add_argument("--gain", type=float, default=1.0,
                    help="linear gain before peak protection (1.2 = +20%%)")
    a = ap.parse_args()

    selected = json.loads(Path(a.selected).read_text(encoding="utf-8"))
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    manifest = []
    for lid, take in selected.items():
        src = Path(a.candidates) / lid / f"take_{take}.wav"
        data, rate = sf.read(src, dtype="float32")
        if data.ndim > 1:
            data = data.mean(axis=1)
        data = resample(data, rate, a.sample_rate)
        # Soft limiter keeps peaks under -1 dBFS while preserving the requested
        # loudness increase below the knee. A plain peak normalize would undo
        # the gain entirely for already-normalized source takes.
        knee = CEILING * 0.70
        data = data * a.gain
        abs_data = np.abs(data)
        over = abs_data > knee
        if np.any(over):
            excess = abs_data[over] - knee
            limited = knee + (CEILING - knee) * np.tanh(excess / (CEILING - knee))
            data[over] = np.sign(data[over]) * limited
        peak = float(np.max(np.abs(data))) if len(data) else 0.0
        if peak > CEILING:
            data = data * (CEILING / peak)
        rms = float(np.sqrt(np.mean(np.square(data)))) if len(data) else 0.0
        dst = out / f"{lid}.wav"
        sf.write(dst, data, a.sample_rate, subtype="PCM_16")
        manifest.append({
            "id": lid, "take": take, "path": dst.as_posix(),
            "gain": a.gain, "rms": round(rms, 6),
            "peak": round(float(np.max(np.abs(data))), 6),
        })
        print(f"{lid}: take {take} -> {a.sample_rate}Hz")
    Path(out / "normalize_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
