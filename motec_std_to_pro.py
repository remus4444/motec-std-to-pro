#!/usr/bin/env python3
"""
Convert MoTeC i2 Standard .ld log files to Pro-enabled format.

Uses the community ldparser library (gotzl/ldparser) to fully read the
log and rewrite it with the Pro logging flag set. This allows the files
to open in MoTeC i2 Pro without the official "Open MoTeC Standard Log
Files" Feature Licence.

Usage:
  python motec_std_to_pro.py input.ld
  python motec_std_to_pro.py input.ld -o output.ld
  python motec_std_to_pro.py ./logs/ -o ./pro_logs/
  python motec_std_to_pro.py file1.ld file2.ld -o ./out/

.ldx sidecar files (if present next to the .ld) are copied alongside
the converted files.
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

# Prefer local vendored copy, fall back to installed package
try:
    from ldparser import ldData
except ImportError:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from ldparser import ldData


def convert_file(src: Path, dst: Path) -> None:
    """Read a Standard .ld and rewrite it as Pro-enabled."""
    data = ldData.fromfile(str(src))
    data.write(str(dst))

    # Copy matching .ldx if it exists
    ldx_src = src.with_suffix(".ldx")
    if ldx_src.is_file():
        ldx_dst = dst.with_suffix(".ldx")
        shutil.copy2(ldx_src, ldx_dst)


def collect_inputs(paths: list[Path]) -> list[Path]:
    """Expand directories into lists of .ld files; keep explicit .ld paths."""
    files: list[Path] = []
    for p in paths:
        if p.is_dir():
            files.extend(sorted(p.glob("*.ld")))
            files.extend(sorted(p.glob("**/*.ld")))  # recursive
        elif p.is_file() and p.suffix.lower() == ".ld":
            files.append(p)
        else:
            print(f"Skipping (not a .ld file or directory): {p}", file=sys.stderr)
    # de-duplicate while preserving order
    seen = set()
    unique = []
    for f in files:
        rp = f.resolve()
        if rp not in seen:
            seen.add(rp)
            unique.append(f)
    return unique


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Convert MoTeC i2 Standard .ld files to Pro-enabled format.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "inputs",
        nargs="+",
        type=Path,
        help="Input .ld file(s) or directory containing .ld files",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        help="Output file or directory. "
        "If a single input file is given, this can be a file path. "
        "Otherwise it is treated as a directory (created if needed). "
        "Default: write next to the source with '_pro' suffix.",
    )
    parser.add_argument(
        "-q",
        "--quiet",
        action="store_true",
        help="Only print errors",
    )
    args = parser.parse_args()

    files = collect_inputs(args.inputs)
    if not files:
        print("No .ld files found.", file=sys.stderr)
        return 1

    out = args.output
    single_file_mode = len(files) == 1 and out is not None and (
        not out.exists() or out.is_file() or out.suffix.lower() == ".ld"
    )

    if out is not None and not single_file_mode:
        out.mkdir(parents=True, exist_ok=True)

    ok = 0
    for src in files:
        if single_file_mode:
            dst = out
            if dst.suffix.lower() != ".ld":
                dst = dst.with_suffix(".ld")
        elif out is not None:
            # preserve relative structure when input was a directory? keep simple: basename
            dst = out / src.name
        else:
            dst = src.with_name(src.stem + "_pro" + src.suffix)

        try:
            if not args.quiet:
                print(f"{src}  ->  {dst}")
            convert_file(src, dst)
            ok += 1
        except Exception as e:
            print(f"FAILED {src}: {e}", file=sys.stderr)

    if not args.quiet:
        print(f"Converted {ok}/{len(files)} file(s).")
    return 0 if ok == len(files) else 1


if __name__ == "__main__":
    sys.exit(main())
