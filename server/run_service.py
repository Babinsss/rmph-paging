"""Persistent background runner for the RMPH FastAPI Paging Server (no console window)."""

from __future__ import annotations

import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from server.config import HOST, LOGS_DIR, PORT  # noqa: E402

MAX_LOG_BYTES = 5 * 1024 * 1024


def _open_log(path: Path):
    """Rotate oversized log files on startup and open in UTF-8 line-buffered append mode."""
    if path.exists() and path.stat().st_size > MAX_LOG_BYTES:
        backup = path.with_suffix(path.suffix + ".1")
        if backup.exists():
            backup.unlink()
        path.replace(backup)
    return open(path, "a", encoding="utf-8", buffering=1)


def main() -> None:
    """Redirect stdout/stderr to logs/ and run Uvicorn."""
    os.chdir(BASE_DIR)
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    sys.stdout = _open_log(LOGS_DIR / "server.out.log")
    sys.stderr = _open_log(LOGS_DIR / "server.err.log")

    import uvicorn

    uvicorn.run("server.main:app", host=HOST, port=PORT, use_colors=False)


if __name__ == "__main__":
    main()
