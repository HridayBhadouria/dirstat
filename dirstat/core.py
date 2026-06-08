"""Directory scanning: count files, bytes and lines by extension.

Pure standard library — no third-party dependencies.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Iterator

DEFAULT_IGNORES = {
    ".git", "node_modules", "__pycache__", ".venv", "venv",
    ".mypy_cache", ".pytest_cache", "dist", "build", ".idea",
}

# Extensions we count lines for (text/source files).
TEXT_EXTS = {
    ".py", ".js", ".ts", ".tsx", ".jsx", ".java", ".c", ".cpp", ".h", ".hpp",
    ".cs", ".go", ".rs", ".rb", ".php", ".swift", ".kt", ".html", ".css",
    ".scss", ".md", ".txt", ".json", ".yml", ".yaml", ".toml", ".ini",
    ".sh", ".ps1", ".sql",
}


@dataclass
class ExtStat:
    ext: str
    files: int = 0
    bytes: int = 0
    lines: int = 0


@dataclass
class ScanResult:
    root: Path
    by_ext: dict[str, ExtStat]
    largest: list[tuple[Path, int]]
    total_files: int
    total_bytes: int
    total_lines: int


def _walk(root: Path, ignores: set[str]) -> Iterator[Path]:
    if root.is_file():
        yield root
        return
    for path in root.rglob("*"):
        if path.is_dir():
            continue
        if any(part in ignores for part in path.parts):
            continue
        yield path


def _count_lines(path: Path) -> int:
    try:
        with open(path, "rb") as fh:
            return sum(1 for _ in fh)
    except OSError:
        return 0


def scan(path, ignores: Iterable[str] | None = None,
         count_lines: bool = True, top: int = 5) -> ScanResult:
    """Scan ``path`` and aggregate file counts, sizes and (optionally) lines."""
    root = Path(path)
    ignore_set = DEFAULT_IGNORES if ignores is None else set(ignores)

    by_ext: dict[str, ExtStat] = {}
    sizes: list[tuple[Path, int]] = []

    for file in _walk(root, ignore_set):
        ext = file.suffix.lower() or "<none>"
        stat = by_ext.setdefault(ext, ExtStat(ext))
        try:
            size = file.stat().st_size
        except OSError:
            continue
        stat.files += 1
        stat.bytes += size
        if count_lines and file.suffix.lower() in TEXT_EXTS:
            stat.lines += _count_lines(file)
        sizes.append((file, size))

    sizes.sort(key=lambda item: item[1], reverse=True)
    return ScanResult(
        root=root,
        by_ext=by_ext,
        largest=sizes[:top],
        total_files=sum(s.files for s in by_ext.values()),
        total_bytes=sum(s.bytes for s in by_ext.values()),
        total_lines=sum(s.lines for s in by_ext.values()),
    )


def human_bytes(n: int) -> str:
    """Format a byte count as a short human-readable string."""
    size = float(n)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if size < 1024 or unit == "TB":
            return f"{size:.0f}{unit}" if unit == "B" else f"{size:.1f}{unit}"
        size /= 1024
    return f"{size:.1f}TB"
