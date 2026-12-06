#!/usr/bin/env python3
"""Compile every scripts/Source/*.psc to build/scripts/*.pex with the local PapyrusCompiler.

The repository only ships minimal engine stubs (tools/papyrus/minstub), so the compiler needs no CK
source tree. Native signatures in the stubs must match the engine exactly (e.g. Actor.Say has default
arguments); a wrong stub silently changes the compiled call.

    python tools/papyrus/compile.py [--compiler <PapyrusCompiler.exe>] [--out build/scripts]

The compiler path can also come from SKYRIM_PAPYRUS_COMPILER.
"""
import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_COMPILER = "E:/steam/steamapps/common/Skyrim Special Edition/Papyrus Compiler/PapyrusCompiler.exe"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--compiler")
    ap.add_argument("--source", default=str(ROOT / "scripts/Source"))
    ap.add_argument("--out", default=str(ROOT / "build/scripts"))
    a = ap.parse_args()
    compiler = a.compiler or os.environ.get("SKYRIM_PAPYRUS_COMPILER") or DEFAULT_COMPILER
    if not Path(compiler).is_file():
        print(f"PapyrusCompiler not found: {compiler}", file=sys.stderr)
        return 2
    source, out = Path(a.source), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    flags = ROOT / "tools/papyrus/TESV_Papyrus_Flags.flg"
    includes = ";".join([str(source), str(ROOT / "tools/papyrus/minstub"), str(ROOT / "tools/papyrus/stubs")])
    failed = 0
    for psc in sorted(source.glob("*.psc")):
        r = subprocess.run([compiler, str(psc), f"-f={flags}", f"-i={includes}", f"-o={out}"],
                           capture_output=True, text=True)
        ok = r.returncode == 0 and (out / (psc.stem + ".pex")).is_file()
        print(f"{'OK  ' if ok else 'FAIL'} {psc.name}")
        if not ok:
            failed += 1
            print((r.stdout + r.stderr).strip())
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
