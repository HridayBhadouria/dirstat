"""Command-line interface for dirstat."""
from __future__ import annotations

import argparse
import json
import sys

from .core import DEFAULT_IGNORES, ScanResult, scan, human_bytes


def _render(result: ScanResult, count_lines: bool) -> str:
    rows = sorted(result.by_ext.values(), key=lambda s: s.bytes, reverse=True)
    lines = [
        f"{result.root}  —  {result.total_files} files, {human_bytes(result.total_bytes)}"
        + (f", {result.total_lines:,} lines" if count_lines else ""),
        "",
    ]
    header = f"{'ext':<10}{'files':>8}{'size':>12}" + (f"{'lines':>12}" if count_lines else "")
    lines.append(header)
    lines.append("-" * len(header))
    for s in rows:
        row = f"{s.ext:<10}{s.files:>8}{human_bytes(s.bytes):>12}"
        if count_lines:
            row += f"{s.lines:>12,}"
        lines.append(row)
    if result.largest:
        lines.append("")
        lines.append("largest files:")
        for path, size in result.largest:
            lines.append(f"  {human_bytes(size):>10}  {path}")
    return "\n".join(lines)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="dirstat",
        description="Summarise a directory: files, sizes and lines by extension.",
    )
    parser.add_argument("path", nargs="?", default=".", help="directory or file to scan")
    parser.add_argument("--json", action="store_true", help="output JSON instead of a table")
    parser.add_argument("--top", type=int, default=5, help="how many largest files to show")
    parser.add_argument("--no-lines", action="store_true", help="skip line counting (faster)")
    parser.add_argument("--ignore", action="append", metavar="DIR",
                        help="extra directory name to ignore (repeatable)")
    args = parser.parse_args(argv)

    ignores = DEFAULT_IGNORES | set(args.ignore) if args.ignore else None
    result = scan(args.path, ignores=ignores, count_lines=not args.no_lines, top=args.top)

    if args.json:
        payload = {
            "root": str(result.root),
            "total_files": result.total_files,
            "total_bytes": result.total_bytes,
            "total_lines": result.total_lines,
            "by_ext": {
                s.ext: {"files": s.files, "bytes": s.bytes, "lines": s.lines}
                for s in result.by_ext.values()
            },
            "largest": [{"path": str(p), "bytes": b} for p, b in result.largest],
        }
        print(json.dumps(payload, indent=2))
    else:
        print(_render(result, not args.no_lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
