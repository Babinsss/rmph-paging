"""Windows PA Audio Receiver Agent for 192.168.1.39.

Connects outbound via WebSocket to the FastAPI paging hub on 192.168.1.250:8085,
streams audio files to disk cache, and decodes/plays them via a prebuilt FFmpeg
binary (imageio-ffmpeg) into a pre-buffered sounddevice callback stream so even
large or fragmented (ftypdash) playlists play smoothly without pauses.
"""

from __future__ import annotations

import array
import asyncio
import ctypes
import hashlib
import json
import os
import socket
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Optional
from urllib.parse import urlencode, urlparse

import httpx
import imageio_ffmpeg
import sounddevice as sd
import websockets

BASE_DIR = Path(__file__).resolve().parent
CONFIG_PATH = BASE_DIR / "config.json"

CHANNELS = 2
BYTES_PER_FRAME = CHANNELS * 2  # 16-bit stereo = 4 bytes/sample-frame
READ_CHUNK_BYTES = 32768
BUFFER_SECONDS = 2.0
PREFILL_SECONDS = 0.35


def load_config() -> dict:
    with CONFIG_PATH.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def _hostapi_names() -> dict[int, str]:
    try:
        return {i: str(h.get("name", "")) for i, h in enumerate(sd.query_hostapis())}
    except Exception:
        return {}


def _hostapi_priority(api_name: str) -> int:
    low = api_name.lower()
    if "directsound" in low:
        return 0
    if "wasapi" in low:
        return 1
    if "mme" in low:
        return 2
    return 3


def list_output_devices() -> list[tuple[int, str, str, int]]:
    apis = _hostapi_names()
    devices = []
    try:
        for idx, dev in enumerate(sd.query_devices()):
            if int(dev.get("max_output_channels", 0)) > 0:
                api_name = apis.get(int(dev.get("hostapi", -1)), "")
                rate = int(dev.get("default_samplerate") or 44100)
                devices.append((idx, str(dev.get("name", f"Device {idx}")), api_name, rate))
    except Exception:
        pass
    return devices


def resolve_output_device(device_name: str = "") -> tuple[Optional[int], str, int]:
    target = device_name.strip()
    devices = list_output_devices()

    if target:
        target_low = target.lower()
        matches = [d for d in devices if d[1].lower() == target_low]
        if not matches:
            matches = [d for d in devices if target_low in d[1].lower()]
        if matches:
            matches.sort(key=lambda d: _hostapi_priority(d[2]))
            idx, name, api, rate = matches[0]
            return idx, f"{name} [{api}]" if api else name, rate

    # Match default Windows output device, preferring DirectSound/WASAPI over legacy MME
    try:
        default_out = sd.default.device[1]
        if default_out is not None and int(default_out) >= 0:
            info = sd.query_devices(int(default_out))
            def_name = str(info.get("name", "Windows Default Speakers"))
            def_rate = int(info.get("default_samplerate") or 44100)
            # MME truncates names at 31 chars; prefix-match against preferred host APIs
            prefix = def_name[:28].lower()
            better = [d for d in devices if d[1].lower().startswith(prefix)]
            if better:
                better.sort(key=lambda d: _hostapi_priority(d[2]))
                idx, name, api, rate = better[0]
                return idx, f"{name} [{api}]" if api else name, rate
            return int(default_out), def_name, def_rate
    except Exception:
        pass

    return None, "Windows Default Speakers", 44100


async def stream_download_audio(
    http_client: httpx.AsyncClient,
    server_http: str,
    file_url: str,
    rel_path: str,
    cache_dir: Path,
) -> Path:
    cache_dir.mkdir(parents=True, exist_ok=True)
    ext = Path(rel_path).suffix.lower() or ".mp3"
    key = hashlib.sha1(rel_path.encode("utf-8")).hexdigest()[:16]
    local_path = cache_dir / f"{key}{ext}"

    if local_path.exists() and local_path.stat().st_size > 0:
        return local_path

    part_path = cache_dir / f"{key}{ext}.part"
    full_url = f"{server_http.rstrip('/')}{file_url}"
    timeout = httpx.Timeout(connect=10.0, read=60.0, write=10.0, pool=10.0)

    try:
        async with http_client.stream("GET", full_url, timeout=timeout) as resp:
            resp.raise_for_status()
            with part_path.open("wb") as fh:
                async for chunk in resp.aiter_bytes(chunk_size=262144):
                    if chunk:
                        fh.write(chunk)
        part_path.replace(local_path)
    except BaseException:
        try:
            if part_path.exists():
                part_path.unlink()
        except OSError:
            pass
        raise

    return local_path


def _scale_s16_pcm(raw_bytes: bytes, volume_pct: int) -> bytes:
    if volume_pct >= 100:
        return raw_bytes
    if volume_pct <= 0:
        return b"\x00" * len(raw_bytes)
    gain = volume_pct / 100.0
    samples = array.array("h")
    samples.frombytes(raw_bytes)
    scaled = array.array(
        "h", (max(-32768, min(32767, int(s * gain))) for s in samples)
    )
    return scaled.tobytes()


class PcmRingBuffer:
    """Thread-safe byte buffer decoupling FFmpeg decoding from the audio callback."""

    def __init__(self, max_bytes: int) -> None:
        self.max_bytes = max_bytes
        self._buf = bytearray()
        self._cond = threading.Condition()
        self.eof = False
        self.closed = False

    def write(self, data: bytes, stop_ev: threading.Event) -> None:
        if not data:
            return
        with self._cond:
            while len(self._buf) >= self.max_bytes and not stop_ev.is_set() and not self.closed:
                self._cond.wait(timeout=0.05)
            if stop_ev.is_set() or self.closed:
                return
            self._buf.extend(data)
            self._cond.notify_all()

    def mark_eof(self) -> None:
        with self._cond:
            self.eof = True
            self._cond.notify_all()

    def close(self) -> None:
        with self._cond:
            self.closed = True
            self._buf.clear()
            self._cond.notify_all()

    def wait_prefill(self, target_bytes: int, stop_ev: threading.Event) -> None:
        with self._cond:
            while (
                len(self._buf) < target_bytes
                and not self.eof
                and not self.closed
                and not stop_ev.is_set()
            ):
                self._cond.wait(timeout=0.05)

    def read_exact_or_pad(self, nbytes: int) -> tuple[bytes, bool]:
        """Return exactly nbytes (zero-padded at EOF) and whether stream is finished."""
        with self._cond:
            avail = len(self._buf)
            if avail >= nbytes:
                chunk = bytes(self._buf[:nbytes])
                del self._buf[:nbytes]
                self._cond.notify_all()
                return chunk, False
            if self.eof or self.closed:
                chunk = bytes(self._buf)
                self._buf.clear()
                self._cond.notify_all()
                if len(chunk) < nbytes:
                    chunk += b"\x00" * (nbytes - len(chunk))
                return chunk, True
            # Brief underrun fallback: pad silence without blocking audio thread
            chunk = bytes(self._buf)
            self._buf.clear()
            self._cond.notify_all()
            return chunk + (b"\x00" * (nbytes - len(chunk))), False


class ReceiverPlayer:
    def __init__(self, config: dict) -> None:
        self.config = config
        self.server_http: str = config["server_url"].rstrip("/")
        self.token: str = config["token"]
        self.cache_dir: Path = BASE_DIR / config.get("cache_dir", "audio_cache")
        self.ffmpeg_exe: str = imageio_ffmpeg.get_ffmpeg_exe()
        self.device_index, self.device_label, self.sample_rate = resolve_output_device(
            config.get("device_name", "")
        )
        self.volume: int = max(0, min(100, int(config.get("default_volume", 85))))

        self.current_job_id: Optional[str] = None
        self.stop_event: Optional[threading.Event] = None
        self.play_thread: Optional[threading.Thread] = None
        self.active_job_task: Optional[asyncio.Task] = None

    def ws_url(self) -> str:
        parsed = urlparse(self.server_http)
        ws_scheme = "wss" if parsed.scheme == "https" else "ws"
        query = urlencode(
            {
                "token": self.token,
                "hostname": socket.gethostname(),
                "device_name": self.device_label,
            }
        )
        return f"{ws_scheme}://{parsed.netloc}/ws/receiver?{query}"

    def set_volume(self, volume: int) -> None:
        self.volume = max(0, min(100, int(volume)))

    def stop_audio_thread(self) -> None:
        self.current_job_id = None
        if self.stop_event is not None:
            self.stop_event.set()
        if self.play_thread is not None and self.play_thread.is_alive():
            self.play_thread.join(timeout=2.0)
        self.play_thread = None
        self.stop_event = None

    async def cancel_active_job(self) -> None:
        task = self.active_job_task
        self.active_job_task = None
        if task is not None and not task.done():
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                pass
            except Exception:
                pass
        self.stop_audio_thread()

    def _stream_decode_and_play(
        self,
        local_file: Path,
        job_id: str,
        start_sec: float,
        stop_ev: threading.Event,
        loop: asyncio.AbstractEventLoop,
        ws,
    ) -> None:
        err_msg: Optional[str] = None
        proc: Optional[subprocess.Popen] = None
        bytes_per_sec = self.sample_rate * BYTES_PER_FRAME
        pcm_buf = PcmRingBuffer(max_bytes=int(bytes_per_sec * BUFFER_SECONDS))
        finished_ev = threading.Event()
        decoder_error: list[str] = []
        frames_played = 0

        def decode_worker() -> None:
            nonlocal proc
            try:
                cmd = [
                    self.ffmpeg_exe,
                    "-hide_banner",
                    "-loglevel",
                    "error",
                ]
                if start_sec > 0.05:
                    cmd.extend(["-ss", f"{start_sec:.2f}"])
                cmd.extend(["-i", str(local_file), "-vn"])
                if start_sec > 0.05:
                    cmd.extend(["-af", "afade=t=in:ss=0:d=0.4"])
                cmd.extend([
                    "-f",
                    "s16le",
                    "-acodec",
                    "pcm_s16le",
                    "-ar",
                    str(self.sample_rate),
                    "-ac",
                    str(CHANNELS),
                    "pipe:1",
                ])
                creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
                proc = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    creationflags=creationflags,
                )
                assert proc.stdout is not None

                leftover = b""
                while not stop_ev.is_set():
                    chunk = proc.stdout.read(READ_CHUNK_BYTES)
                    if not chunk:
                        break
                    data = leftover + chunk
                    usable = (len(data) // BYTES_PER_FRAME) * BYTES_PER_FRAME
                    leftover = data[usable:]
                    if usable > 0:
                        pcm_buf.write(data[:usable], stop_ev)

                if stop_ev.is_set():
                    proc.kill()
                proc.wait(timeout=5)
                if not stop_ev.is_set() and proc.returncode != 0:
                    stderr_text = ""
                    if proc.stderr is not None:
                        stderr_text = (
                            proc.stderr.read().decode("utf-8", errors="replace").strip()
                        )
                    decoder_error.append(
                        stderr_text or f"FFmpeg exited with code {proc.returncode}"
                    )
            except Exception as exc:
                decoder_error.append(str(exc))
            finally:
                pcm_buf.mark_eof()
                if proc is not None and proc.poll() is None:
                    try:
                        proc.kill()
                        proc.wait(timeout=2)
                    except Exception:
                        pass

        def audio_callback(outdata, frames: int, time_info, status) -> None:
            nonlocal frames_played
            if stop_ev.is_set():
                outdata[:] = b"\x00" * len(outdata)
                finished_ev.set()
                raise sd.CallbackStop()
            needed = frames * BYTES_PER_FRAME
            chunk, done = pcm_buf.read_exact_or_pad(needed)
            outdata[:] = _scale_s16_pcm(chunk, self.volume)
            if not done:
                frames_played += frames
            if done:
                finished_ev.set()
                raise sd.CallbackStop()

        dec_thread = threading.Thread(target=decode_worker, daemon=True)
        dec_thread.start()

        try:
            pcm_buf.wait_prefill(int(bytes_per_sec * PREFILL_SECONDS), stop_ev)
            if not stop_ev.is_set():
                with sd.RawOutputStream(
                    samplerate=self.sample_rate,
                    channels=CHANNELS,
                    dtype="int16",
                    device=self.device_index,
                    latency=0.15,
                    callback=audio_callback,
                    finished_callback=finished_ev.set,
                ):
                    while not stop_ev.is_set() and not finished_ev.is_set():
                        time.sleep(0.05)
        except Exception as exc:
            err_msg = str(exc)
        finally:
            pcm_buf.close()
            if proc is not None and proc.poll() is None:
                try:
                    proc.kill()
                except Exception:
                    pass
            dec_thread.join(timeout=2.0)

        if decoder_error and not err_msg:
            err_msg = decoder_error[0]

        if stop_ev.is_set():
            paused_pos = round(start_sec + (frames_played / self.sample_rate), 2)
            try:
                asyncio.run_coroutine_threadsafe(
                    ws.send(json.dumps({"type": "paused", "job_id": job_id, "position_sec": paused_pos})),
                    loop,
                )
            except Exception:
                pass
            return

        if self.current_job_id == job_id:
            self.current_job_id = None

        if err_msg:
            print(f"[ERROR] Playback failed ({job_id}): {err_msg}")
            asyncio.run_coroutine_threadsafe(
                ws.send(json.dumps({"type": "error", "job_id": job_id, "message": err_msg})),
                loop,
            )
        else:
            print(f"[DONE] job={job_id}")
            asyncio.run_coroutine_threadsafe(
                ws.send(json.dumps({"type": "ended", "job_id": job_id})),
                loop,
            )

    async def start_job(
        self,
        ws,
        http_client: httpx.AsyncClient,
        msg: dict,
    ) -> None:
        job_id = msg["job_id"]
        rel_path = msg["rel_path"]
        file_url = msg["file_url"]
        title = msg.get("title", rel_path)
        start_sec = max(0.0, float(msg.get("start_sec") or 0.0))
        if "volume" in msg:
            self.set_volume(int(msg["volume"]))

        try:
            print(f"[FETCH] {title}")
            local_file = await stream_download_audio(
                http_client, self.server_http, file_url, rel_path, self.cache_dir
            )
        except asyncio.CancelledError:
            return
        except Exception as exc:
            print(f"[ERROR] Download failed: {exc}")
            await ws.send(
                json.dumps({"type": "error", "job_id": job_id, "message": str(exc)})
            )
            return

        loop = asyncio.get_running_loop()
        stop_ev = threading.Event()
        self.stop_event = stop_ev
        self.current_job_id = job_id

        thread = threading.Thread(
            target=self._stream_decode_and_play,
            args=(local_file, job_id, start_sec, stop_ev, loop, ws),
            daemon=True,
        )
        self.play_thread = thread
        thread.start()

        pos_note = f", resume={start_sec:.1f}s" if start_sec > 0.05 else ""
        print(f"[PLAY] {title} (job={job_id}, vol={self.volume}%{pos_note})")
        await ws.send(json.dumps({"type": "started", "job_id": job_id}))

    async def heartbeat_loop(self, ws) -> None:
        while True:
            await asyncio.sleep(10)
            await ws.send(
                json.dumps({"type": "heartbeat", "device_name": self.device_label})
            )

    async def run_forever(self) -> None:
        devices = list_output_devices()
        if devices:
            print("Available Windows audio output devices:")
            for _, d, api, rate in devices:
                print(f"  - {d} [{api}] ({rate} Hz)")
        print(f"Using audio output: {self.device_label} @ {self.sample_rate} Hz")
        print(f"FFmpeg binary: {self.ffmpeg_exe}")
        print(f"Connecting to paging server: {self.server_http}")

        async with httpx.AsyncClient() as http_client:
            while True:
                try:
                    async with websockets.connect(
                        self.ws_url(), ping_interval=20, ping_timeout=20
                    ) as ws:
                        print("[CONNECTED] Receiver is online and ready for PA audio.")
                        hb_task = asyncio.create_task(self.heartbeat_loop(ws))
                        try:
                            async for raw in ws:
                                msg = json.loads(raw)
                                mtype = msg.get("type")
                                if mtype == "play":
                                    await self.cancel_active_job()
                                    self.active_job_task = asyncio.create_task(
                                        self.start_job(ws, http_client, msg)
                                    )
                                elif mtype == "stop":
                                    print("[STOP] Playback stopped by server.")
                                    await self.cancel_active_job()
                                elif mtype == "set_volume":
                                    self.set_volume(int(msg.get("volume", 85)))
                                    print(f"[VOLUME] Set to {self.volume}%")
                        finally:
                            hb_task.cancel()
                            await self.cancel_active_job()
                except Exception as exc:
                    print(f"[RECONNECT] Lost connection ({exc}); retrying in 3s...")
                else:
                    print("[RECONNECT] Connection closed by server; retrying in 3s...")
                await asyncio.sleep(3)


_SINGLETON_MUTEX = None


def _acquire_single_instance_lock() -> bool:
    """Prevent multiple receiver_agent.py instances from fighting over /ws/receiver."""
    global _SINGLETON_MUTEX
    if os.name != "nt":
        return True
    kernel32 = ctypes.windll.kernel32
    handle = kernel32.CreateMutexW(None, False, "Local\\RMPH_Paging_Receiver_Lock")
    if not handle:
        return True
    ERROR_ALREADY_EXISTS = 183
    if kernel32.GetLastError() == ERROR_ALREADY_EXISTS:
        kernel32.CloseHandle(handle)
        return False
    _SINGLETON_MUTEX = handle
    return True


def main() -> None:
    if os.name == "nt":
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass
    if not _acquire_single_instance_lock():
        print("[EXIT] Another receiver_agent.py instance is already running on this PC.")
        return
    config = load_config()
    player = ReceiverPlayer(config)
    asyncio.run(player.run_forever())


if __name__ == "__main__":
    main()
