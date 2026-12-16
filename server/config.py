"""Configuration for the RMPH FastAPI Paging Server."""

from __future__ import annotations

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = Path(__file__).resolve().parent / "static"
LOGS_DIR = BASE_DIR / "logs"

# Network binding: localhost-only behind Apache reverse proxy (rmph-paging.rmph)
HOST: str = os.getenv("PAGING_HOST", "127.0.0.1")
PORT: int = int(os.getenv("PAGING_PORT", "8085"))

# Audio source folder
PAGING_ROOT: Path = Path(os.getenv("PAGING_DIR", r"E:\PAGING"))
ALLOWED_EXTENSIONS: frozenset[str] = frozenset({".mp3", ".wav", ".ogg", ".m4a", ".flac"})

# Shared token between .250 server and .39 audio receiver agent
RECEIVER_TOKEN: str = os.getenv("PAGING_RECEIVER_TOKEN", "rmph-paging-39-secret")

# Optional restriction: leave empty to allow any IP with valid token,
# or set e.g. "192.168.1.39,127.0.0.1"
_raw_ips = os.getenv("PAGING_ALLOWED_RECEIVER_IPS", "")
ALLOWED_RECEIVER_IPS: tuple[str, ...] = tuple(
    ip.strip() for ip in _raw_ips.split(",") if ip.strip()
)

DEFAULT_VOLUME: int = int(os.getenv("PAGING_DEFAULT_VOLUME", "85"))
MAX_HISTORY_ITEMS: int = 50

# Categories whose currently playing track automatically pauses and resumes
# from its timestamp after a priority "Play Now" interruption finishes.
AUTO_RESUME_CATEGORIES: tuple[str, ...] = tuple(
    c.strip().lower()
    for c in os.getenv(
        "PAGING_AUTO_RESUME_CATEGORIES", "music for admitting christmas"
    ).split(",")
    if c.strip()
)
