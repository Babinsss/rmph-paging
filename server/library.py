"""Audio library scanner and safe file resolver for E:\\PAGING."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import List
from urllib.parse import quote

from .config import ALLOWED_EXTENSIONS, PAGING_ROOT


@dataclass(frozen=True)
class AudioTrack:
    """Represents a single playable audio file under PAGING_ROOT."""

    rel_path: str
    title: str
    filename: str
    category: str
    subcategory: str
    extension: str
    size_bytes: int
    file_url: str

    def to_dict(self) -> dict:
        return asdict(self)


def _format_title(filename: str) -> str:
    stem = Path(filename).stem
    # Strip leading dots like ".COVID transport alarm" cleanly for display
    return stem.lstrip(".").strip() or stem


def scan_library(root: Path = PAGING_ROOT) -> dict:
    """Recursively scan PAGING_ROOT for supported audio files."""
    if not root.exists() or not root.is_dir():
        return {
            "root": str(root),
            "exists": False,
            "total": 0,
            "categories": [],
            "tracks": [],
        }

    root_resolved = root.resolve()
    tracks: List[AudioTrack] = []
    category_counts: dict[str, int] = {}

    for item in sorted(root_resolved.rglob("*"), key=lambda p: str(p).lower()):
        if not item.is_file():
            continue
        ext = item.suffix.lower()
        if ext not in ALLOWED_EXTENSIONS:
            continue

        rel = item.relative_to(root_resolved)
        parts = rel.parts
        if len(parts) == 1:
            category = "General / Root"
            subcategory = ""
        elif len(parts) == 2:
            category = parts[0]
            subcategory = ""
        else:
            category = parts[0]
            subcategory = " / ".join(parts[1:-1])

        rel_posix = rel.as_posix()
        track = AudioTrack(
            rel_path=rel_posix,
            title=_format_title(item.name),
            filename=item.name,
            category=category,
            subcategory=subcategory,
            extension=ext.lstrip(".").upper(),
            size_bytes=item.stat().st_size,
            file_url=f"/api/audio/file?path={quote(rel_posix, safe='')}",
        )
        tracks.append(track)
        category_counts[category] = category_counts.get(category, 0) + 1

    # Order categories alphabetically, putting "General / Root" first if present
    categories = [
        {"name": name, "count": count}
        for name, count in sorted(
            category_counts.items(),
            key=lambda kv: ("" if kv[0] == "General / Root" else kv[0].lower()),
        )
    ]

    return {
        "root": str(root),
        "exists": True,
        "total": len(tracks),
        "categories": categories,
        "tracks": [t.to_dict() for t in tracks],
    }


def resolve_audio_path(rel_path: str, root: Path = PAGING_ROOT) -> Path:
    """Safely resolve a relative audio path inside PAGING_ROOT."""
    if not rel_path or rel_path.startswith("/") or "\\" in rel_path and ":" in rel_path:
        raise ValueError("Invalid audio path.")

    root_resolved = root.resolve()
    candidate = (root_resolved / rel_path).resolve()

    if not candidate.is_relative_to(root_resolved):
        raise ValueError("Path escapes paging directory.")
    if not candidate.exists() or not candidate.is_file():
        raise FileNotFoundError(f"Audio file not found: {rel_path}")
    if candidate.suffix.lower() not in ALLOWED_EXTENSIONS:
        raise ValueError("Unsupported file extension.")

    return candidate
