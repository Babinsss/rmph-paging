"""FastAPI application for the RMPH LAN Paging System."""

from __future__ import annotations

import mimetypes
import re
from contextlib import asynccontextmanager
from datetime import datetime
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, File, Form, HTTPException, Query, Request, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .config import (
    ALLOWED_EXTENSIONS,
    ALLOWED_RECEIVER_IPS,
    PAGING_ROOT,
    RECEIVER_TOKEN,
    STATIC_DIR,
)
from .library import resolve_audio_path
from .manager import PagingManager

manager = PagingManager()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Ensure initial library scan is fresh at startup
    await manager.rescan_library()
    yield


app = FastAPI(
    title="RMPH LAN Paging System",
    version="1.0.0",
    lifespan=lifespan,
)

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


class PlayRequest(BaseModel):
    rel_path: str = Field(..., min_length=1)
    interrupt: bool = False


class VolumeRequest(BaseModel):
    volume: int = Field(..., ge=0, le=100)


def _client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


@app.get("/", response_class=HTMLResponse)
async def serve_dashboard() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/health")
async def health_check() -> dict:
    return {
        "ok": True,
        "paging_root": str(PAGING_ROOT),
        "paging_root_exists": PAGING_ROOT.exists(),
        "receiver_online": manager.receiver_ws is not None,
        "status": manager.status,
    }


@app.get("/api/library")
async def get_library() -> dict:
    return manager.library


@app.post("/api/library/rescan")
async def rescan_library() -> dict:
    return await manager.rescan_library()


@app.post("/api/library/upload")
async def upload_audio(
    file: UploadFile = File(...),
    category: str = Form("General / Root"),
) -> dict:
    if not file.filename:
        raise HTTPException(status_code=400, detail="Missing filename.")

    ext = Path(file.filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{ext}'. Allowed: {', '.join(sorted(ALLOWED_EXTENSIONS))}",
        )

    safe_name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", Path(file.filename).name).strip()
    if not safe_name:
        raise HTTPException(status_code=400, detail="Invalid filename.")

    root_resolved = PAGING_ROOT.resolve()
    if category == "General / Root" or not category.strip():
        target_dir = root_resolved
    else:
        safe_cat = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", category.strip())
        target_dir = (root_resolved / safe_cat).resolve()
        if not target_dir.is_relative_to(root_resolved):
            raise HTTPException(status_code=400, detail="Invalid category folder.")
        target_dir.mkdir(parents=True, exist_ok=True)

    target_file = (target_dir / safe_name).resolve()
    if not target_file.is_relative_to(root_resolved):
        raise HTTPException(status_code=400, detail="Invalid destination path.")
    if target_file.exists():
        raise HTTPException(
            status_code=409,
            detail=f"File '{safe_name}' already exists in '{category}'. Rename it before uploading.",
        )

    contents = await file.read()
    target_file.write_bytes(contents)
    library = await manager.rescan_library()
    return {
        "ok": True,
        "saved_as": target_file.relative_to(root_resolved).as_posix(),
        "total": library.get("total", 0),
    }


@app.get("/api/audio/file")
async def get_audio_file(path: str = Query(..., min_length=1)) -> FileResponse:
    try:
        resolved = resolve_audio_path(path)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    mime_type, _ = mimetypes.guess_type(str(resolved))
    return FileResponse(
        path=resolved,
        media_type=mime_type or "audio/mpeg",
        filename=resolved.name,
    )


@app.get("/api/state")
async def get_state() -> dict:
    return manager.get_state_snapshot()


@app.post("/api/play")
async def play_track(body: PlayRequest, request: Request) -> dict:
    caller = _client_ip(request)
    try:
        job = await manager.enqueue_track(
            rel_path=body.rel_path,
            requested_by=caller,
            interrupt=body.interrupt,
        )
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    return {"ok": True, "job": job}


@app.post("/api/stop")
async def stop_playback(request: Request) -> dict:
    caller = _client_ip(request)
    await manager.stop_all(requested_by=caller)
    return {"ok": True}


@app.post("/api/stop-current")
async def stop_current_playback(request: Request) -> dict:
    caller = _client_ip(request)
    result = await manager.stop_current(requested_by=caller)
    return {"ok": True, **result}


@app.post("/api/next")
async def skip_to_next(request: Request) -> dict:
    caller = _client_ip(request)
    try:
        result = await manager.skip_current(requested_by=caller)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    return {"ok": True, **result}


@app.delete("/api/queue/{job_id}")
async def delete_queue_item(job_id: str) -> dict:
    removed = await manager.remove_from_queue(job_id)
    if not removed:
        raise HTTPException(status_code=404, detail="Queue item not found.")
    return {"ok": True}


@app.post("/api/volume")
async def update_volume(body: VolumeRequest) -> dict:
    vol = await manager.set_volume(body.volume)
    return {"ok": True, "volume": vol}


@app.websocket("/ws/dashboard")
async def ws_dashboard(websocket: WebSocket) -> None:
    await manager.register_dashboard(websocket)
    try:
        while True:
            # Keep socket alive; dashboard actions go over REST API
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.unregister_dashboard(websocket)
    except Exception:
        manager.unregister_dashboard(websocket)


@app.websocket("/ws/receiver")
async def ws_receiver(
    websocket: WebSocket,
    token: str = Query(""),
    hostname: Optional[str] = Query("PA-PC"),
    device_name: Optional[str] = Query("Default Speakers"),
) -> None:
    forwarded = websocket.headers.get("x-forwarded-for")
    if forwarded:
        client_ip = forwarded.split(",")[0].strip()
    else:
        client_ip = websocket.client.host if websocket.client else "unknown"

    if token != RECEIVER_TOKEN:
        await websocket.close(code=4001, reason="Invalid receiver token")
        return

    if ALLOWED_RECEIVER_IPS and client_ip not in ALLOWED_RECEIVER_IPS:
        await websocket.close(code=4003, reason="Receiver IP not allowed")
        return

    await websocket.accept()
    info = {
        "ip": client_ip,
        "hostname": hostname,
        "device_name": device_name,
        "connected_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "last_seen": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    await manager.register_receiver(websocket, info)

    try:
        while True:
            text = await websocket.receive_text()
            await manager.handle_receiver_message(websocket, text)
    except WebSocketDisconnect:
        await manager.unregister_receiver(websocket)
    except Exception:
        await manager.unregister_receiver(websocket)
