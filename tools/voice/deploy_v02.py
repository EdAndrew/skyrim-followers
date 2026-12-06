#!/usr/bin/env python3
"""Deploy v0.2 ESP, SEQ, STRINGS, FUZ and compiled scripts to an MO2 mod."""
import argparse
import hashlib
import shutil
from pathlib import Path


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def copy_tree(src: Path, dst: Path) -> int:
    n = 0
    for p in sorted(src.rglob("*")):
        if p.is_file():
            target = dst / p.relative_to(src)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, target)
            n += 1
    return n


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", default="build/v02")
    ap.add_argument("--l10n", default="build/v02_l10n")
    ap.add_argument("--fuz", default="voice-work/fuz")
    ap.add_argument("--scripts", default="build/scripts")
    ap.add_argument("--mod", required=True)
    ap.add_argument("--voice-type", default="FemaleYoungEager",
                    help="VoiceType folder name used by the NPC VTCK record")
    a = ap.parse_args()

    build, mod = Path(a.build), Path(a.mod)
    mod.mkdir(parents=True, exist_ok=True)
    esp = build / "PSY_Posy.esp"
    shutil.copy2(esp, mod / esp.name)
    print(f"ESP sha256={sha256(esp)}")
    n = copy_tree(build / "Strings", mod / "Strings")
    print(f"base STRINGS copied: {n}")
    if Path(a.l10n).is_dir():
        for lang in sorted(Path(a.l10n).iterdir()):
            if lang.is_dir() and (lang / "Strings").is_dir():
                k = copy_tree(lang / "Strings", mod / "Strings")
                print(f"l10n [{lang.name}] copied: {k}")
    if (build / "SEQ").is_dir():
        copy_tree(build / "SEQ", mod / "SEQ")
    if Path(a.fuz).is_dir():
        fuzdir = mod / "Sound" / "Voice" / "PSY_Posy.esp" / a.voice_type
        fuzdir.mkdir(parents=True, exist_ok=True)
        for old in fuzdir.glob("*.fuz"):
            old.unlink()
        for f in sorted(Path(a.fuz).glob("*.fuz")):
            shutil.copy2(f, fuzdir / f.name)
        print(f"FUZ copied: {len(list(fuzdir.glob('*.fuz')))}")
    if Path(a.scripts).is_dir():
        copy_tree(Path(a.scripts), mod / "Scripts")
    print(f"deployed: {mod}")


if __name__ == "__main__":
    main()
