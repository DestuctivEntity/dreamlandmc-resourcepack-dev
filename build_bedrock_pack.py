"""Build DreamLandMC_Bedrock_DEV.mcpack from bedrock/ source directory.

Run from the repository root:
    python build_bedrock_pack.py
"""
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "bedrock"
OUT = ROOT / "DreamLandMC_Bedrock_DEV.mcpack"


def main() -> None:
    if not SRC.is_dir():
        raise SystemExit("bedrock/ source directory missing")
    files = sorted(p for p in SRC.rglob("*") if p.is_file())
    with zipfile.ZipFile(OUT, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for file in files:
            zf.write(file, file.relative_to(SRC).as_posix())
    print(f"Built {OUT.name} ({OUT.stat().st_size} bytes, {len(files)} files)")


if __name__ == "__main__":
    main()
