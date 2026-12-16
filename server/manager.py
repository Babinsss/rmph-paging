"""State manager, playback queue, and WebSocket hub for .250 <-> .39."""

from __future__ import annotations

import asyncio
import json
import time
import uuid
from dataclasses import asdict, dataclass
from datetime import datetime
from typing import Dict, List, Optional

from fastapi import WebSocket

from .config import AUTO_RESUME_CATEGORIES, DEFAULT_VOLUME, LOGS_DIR, MAX_HISTORY_ITEMS
from .library import resolve_audio_path, scan_library


@dataclass
class QueueItem:
    job_id: str
    rel_path: str
    title: str
    category: str
    subcategory: str
    file_url: str
    requested_by: str
    queued_at: str
    priority: bool = False
    start_sec: float = 0.0
    auto_resume: bool = False

    def to_dict(self) -> dict:
        return asdict(self)


class PagingManager:
    """Coordinates audio queue, receiver WebSocket (.39), and dashboard clients."""

    def __init__(self) -> None:
        self.lock = asyncio.Lock()
        self.library: dict = scan_library()
        self.track_index: Dict[str, dict] = {
            t["rel_path"]: t for t in self.library.get("tracks", [])
        }

        self.receiver_ws: Optional[WebSocket] = None
        self.receiver_info: Optional[dict] = None
        self.dashboards: set[WebSocket] = set()

        self.status: str = "idle"  # idle | playing | error
        self.current_job: Optional[QueueItem] = None
        self.current_started_mono: Optional[float] = None
        self.queue: List[QueueItem] = []
        self.volume: int = max(0, min(100, DEFAULT_VOLUME))
        self.history: List[dict] = []
        self.last_error: Optional[str] = None

    def _now_iso(self) -> str:
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def _append_history(self, item: QueueItem, outcome: str) -> None:
        entry = {
            "job_id": item.job_id,
            "title": item.title,
            "category": item.category,
            "rel_path": item.rel_path,
            "requested_by": item.requested_by,
            "played_at": self._now_iso(),
            "outcome": outcome,
        }
        self.history.insert(0, entry)
        if len(self.history) > MAX_HISTORY_ITEMS:
            self.history = self.history[:MAX_HISTORY_ITEMS]

        try:
            LOGS_DIR.mkdir(parents=True, exist_ok=True)
            log_file = LOGS_DIR / "paging_history.jsonl"
            with log_file.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
        except OSError:
            pass

    def get_state_snapshot(self) -> dict:
        return {
            "type": "state",
            "receiver_online": self.receiver_ws is not None,
            "receiver_info": self.receiver_info,
            "status": self.status,
            "volume": self.volume,
            "current_job": self.current_job.to_dict() if self.current_job else None,
            "queue": [q.to_dict() for q in self.queue],
            "history": self.history[:15],
            "last_error": self.last_error,
            "library_total": self.library.get("total", 0),
        }

    async def broadcast_state(self) -> None:
        payload = json.dumps(self.get_state_snapshot())
        dead: List[WebSocket] = []
        for ws in list(self.dashboards):
            try:
                await ws.send_text(payload)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.dashboards.discard(ws)

    async def rescan_library(self) -> dict:
        async with self.lock:
            self.library = scan_library()
            self.track_index = {
                t["rel_path"]: t for t in self.library.get("tracks", [])
            }
        await self.broadcast_state()
        return self.library

    async def register_dashboard(self, ws: WebSocket) -> None:
        await ws.accept()
        self.dashboards.add(ws)
        await ws.send_text(json.dumps(self.get_state_snapshot()))

    def unregister_dashboard(self, ws: WebSocket) -> None:
        self.dashboards.discard(ws)

    async def register_receiver(self, ws: WebSocket, info: dict) -> None:
        async with self.lock:
            old_ws = self.receiver_ws
            old_info = self.receiver_info or {}
            had_error = self.last_error is not None
            info_changed = (
                old_ws is None
                or old_info.get("ip") != info.get("ip")
                or old_info.get("hostname") != info.get("hostname")
                or old_info.get("device_name") != info.get("device_name")
            )
            self.receiver_ws = ws
            self.receiver_info = info
            self.last_error = None
            # Sync server volume down to receiver on connect
            sync_msg = json.dumps({"type": "set_volume", "volume": self.volume})

        if old_ws is not None and old_ws is not ws:
            try:
                # Non-1000 close code ensures older receiver_agent enters its 3s backoff
                await old_ws.close(code=4009, reason="Replaced by newer receiver connection")
            except Exception:
                pass

        try:
            await ws.send_text(sync_msg)
        except Exception:
            pass

        await self._dispatch_next_if_idle()
        if info_changed or had_error:
            await self.broadcast_state()

    async def unregister_receiver(self, ws: WebSocket) -> None:
        async with self.lock:
            if self.receiver_ws is not ws:
                return
            self.receiver_ws = None
            self.receiver_info = None
            if self.current_job is not None:
                self._append_history(self.current_job, "interrupted_receiver_offline")
                self.current_job = None
            self.current_started_mono = None
            self.status = "idle"
        await self.broadcast_state()

    async def _send_to_receiver(self, payload: dict) -> bool:
        ws = self.receiver_ws
        if ws is None:
            return False
        try:
            await ws.send_text(json.dumps(payload))
            return True
        except Exception:
            await self.unregister_receiver(ws)
            return False

    async def _dispatch_next_if_idle(self) -> None:
        play_payload: Optional[dict] = None
        async with self.lock:
            if self.receiver_ws is None:
                return
            if self.current_job is not None:
                return
            if not self.queue:
                self.status = "idle"
                return

            next_item = self.queue.pop(0)
            self.current_job = next_item
            self.current_started_mono = None
            self.status = "playing"
            self.last_error = None
            play_payload = {
                "type": "play",
                "job_id": next_item.job_id,
                "rel_path": next_item.rel_path,
                "title": next_item.title,
                "file_url": next_item.file_url,
                "volume": self.volume,
                "start_sec": next_item.start_sec,
            }

        if play_payload:
            sent = await self._send_to_receiver(play_payload)
            if not sent:
                async with self.lock:
                    if self.current_job and self.current_job.job_id == play_payload["job_id"]:
                        self.queue.insert(0, self.current_job)
                        self.current_job = None
                        self.status = "idle"
                        self.last_error = "Failed to send command to PA receiver."
            await self.broadcast_state()

    async def enqueue_track(
        self, rel_path: str, requested_by: str, interrupt: bool = False
    ) -> dict:
        # Validate file still exists on disk
        resolve_audio_path(rel_path)

        track = self.track_index.get(rel_path)
        if track is None:
            await self.rescan_library()
            track = self.track_index.get(rel_path)
            if track is None:
                raise FileNotFoundError("Track not found in library.")

        async with self.lock:
            if self.receiver_ws is None:
                raise RuntimeError(
                    "PA Receiver (192.168.1.39) is offline. Start receiver_agent.py on .39 first."
                )

            auto_resume = track["category"].strip().lower() in AUTO_RESUME_CATEGORIES
            item = QueueItem(
                job_id=uuid.uuid4().hex[:10],
                rel_path=track["rel_path"],
                title=track["title"],
                category=track["category"],
                subcategory=track["subcategory"],
                file_url=track["file_url"],
                requested_by=requested_by,
                queued_at=self._now_iso(),
                priority=interrupt,
                start_sec=0.0,
                auto_resume=auto_resume,
            )

            need_stop = False
            if interrupt:
                paused_item: Optional[QueueItem] = None
                if self.current_job is not None:
                    cur = self.current_job
                    if cur.auto_resume:
                        elapsed = (
                            max(0.0, time.monotonic() - self.current_started_mono)
                            if self.current_started_mono is not None
                            else 0.0
                        )
                        resume_sec = round(max(0.0, cur.start_sec + elapsed - 1.0), 2)
                        paused_item = QueueItem(
                            job_id=cur.job_id,
                            rel_path=cur.rel_path,
                            title=cur.title,
                            category=cur.category,
                            subcategory=cur.subcategory,
                            file_url=cur.file_url,
                            requested_by=cur.requested_by,
                            queued_at=cur.queued_at,
                            priority=False,
                            start_sec=resume_sec,
                            auto_resume=True,
                        )
                        self._append_history(cur, "paused_by_priority")
                    else:
                        self._append_history(cur, "interrupted_priority")
                    self.current_job = None
                    self.current_started_mono = None
                    need_stop = True
                self.queue.insert(0, item)
                if paused_item is not None:
                    insert_idx = 0
                    while insert_idx < len(self.queue) and self.queue[insert_idx].priority:
                        insert_idx += 1
                    self.queue.insert(insert_idx, paused_item)
                self.status = "idle"
            else:
                self.queue.append(item)

        if need_stop:
            await self._send_to_receiver({"type": "stop"})

        await self._dispatch_next_if_idle()
        await self.broadcast_state()
        return item.to_dict()

    async def stop_all(self, requested_by: str) -> None:
        async with self.lock:
            if self.current_job is not None:
                self._append_history(self.current_job, f"stopped_by_{requested_by}")
                self.current_job = None
            self.current_started_mono = None
            self.queue.clear()
            self.status = "idle"
            self.last_error = None

        await self._send_to_receiver({"type": "stop"})
        await self.broadcast_state()

    async def stop_current(self, requested_by: str) -> dict:
        stopped_title: Optional[str] = None
        async with self.lock:
            if self.current_job is not None:
                stopped_title = self.current_job.title
                self._append_history(
                    self.current_job, f"stopped_current_by_{requested_by}"
                )
                self.current_job = None
            self.current_started_mono = None
            self.status = "idle"
            self.last_error = None
            queue_remaining = len(self.queue)

        await self._send_to_receiver({"type": "stop"})
        await self.broadcast_state()
        return {
            "stopped_title": stopped_title,
            "queue_remaining": queue_remaining,
        }

    async def skip_current(self, requested_by: str) -> dict:
        skipped_title: Optional[str] = None
        need_stop = False
        async with self.lock:
            if self.receiver_ws is None:
                raise RuntimeError(
                    "PA Receiver (192.168.1.39) is offline. Start receiver_agent.py on .39 first."
                )
            if self.current_job is not None:
                skipped_title = self.current_job.title
                self._append_history(self.current_job, f"skipped_by_{requested_by}")
                self.current_job = None
                self.current_started_mono = None
                self.status = "idle"
                need_stop = True
            has_next = len(self.queue) > 0

        if need_stop:
            await self._send_to_receiver({"type": "stop"})

        if has_next:
            await self._dispatch_next_if_idle()
        else:
            await self.broadcast_state()

        return {
            "skipped_title": skipped_title,
            "current_job": self.current_job.to_dict() if self.current_job else None,
        }

    async def remove_from_queue(self, job_id: str) -> bool:
        removed = False
        async with self.lock:
            before = len(self.queue)
            self.queue = [q for q in self.queue if q.job_id != job_id]
            removed = len(self.queue) != before
        if removed:
            await self.broadcast_state()
        return removed

    async def set_volume(self, volume: int) -> int:
        clamped = max(0, min(100, int(volume)))
        async with self.lock:
            self.volume = clamped
        await self._send_to_receiver({"type": "set_volume", "volume": clamped})
        await self.broadcast_state()
        return clamped

    async def handle_receiver_message(self, ws: WebSocket, raw_text: str) -> None:
        try:
            msg = json.loads(raw_text)
        except json.JSONDecodeError:
            return

        msg_type = msg.get("type")
        if msg_type == "heartbeat":
            async with self.lock:
                if self.receiver_info is not None:
                    self.receiver_info["last_seen"] = self._now_iso()
                    if "device_name" in msg:
                        self.receiver_info["device_name"] = msg["device_name"]
            return

        if msg_type == "started":
            job_id = msg.get("job_id")
            async with self.lock:
                if self.current_job and (job_id is None or self.current_job.job_id == job_id):
                    self.current_started_mono = time.monotonic()
            await self.broadcast_state()
            return

        if msg_type == "paused":
            job_id = msg.get("job_id")
            pos = msg.get("position_sec")
            updated = False
            if job_id is not None and pos is not None:
                try:
                    resume_sec = round(max(0.0, float(pos) - 1.0), 2)
                except (TypeError, ValueError):
                    resume_sec = None
                if resume_sec is not None:
                    async with self.lock:
                        for q in self.queue:
                            if q.job_id == job_id:
                                q.start_sec = resume_sec
                                updated = True
                                break
            if updated:
                await self.broadcast_state()
            return

        if msg_type == "ended":
            job_id = msg.get("job_id")
            async with self.lock:
                if self.current_job and (job_id is None or self.current_job.job_id == job_id):
                    self._append_history(self.current_job, "completed")
                    self.current_job = None
                    self.current_started_mono = None
                    self.status = "idle"
            await self._dispatch_next_if_idle()
            await self.broadcast_state()
            return

        if msg_type == "error":
            job_id = msg.get("job_id")
            err = str(msg.get("message") or "Unknown playback error on receiver")
            async with self.lock:
                self.last_error = err
                if self.current_job and (job_id is None or self.current_job.job_id == job_id):
                    self._append_history(self.current_job, f"error: {err}")
                    self.current_job = None
                    self.current_started_mono = None
                    self.status = "idle"
            await self._dispatch_next_if_idle()
            await self.broadcast_state()
