# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Hospital/clinic operators and nurses accessing the paging console from shared ward and reception PCs on the local LAN (`192.168.1.x`).

## Product Purpose

Provide fast, standardized pre-recorded audio announcements and emergency alerts from any LAN workstation to the facility's physical PA amplifier (`192.168.1.39`), powered by the central audio library on `E:\PAGING` and hosted at `192.168.1.250:8085`. Success means operators can locate and dispatch routine or urgent pages immediately without walking to the amplifier PC, while preventing accidental live broadcasts.

## Positioning

Unlike general-purpose desktop audio players or single-workstation intercom software, the console decouples browser control across the hospital LAN from the dedicated PA output PC (`.39`), enforces centralized queueing and priority interruption over WebSocket, lets staff preview clips locally before broadcasting, and runs isolated on port `8085` alongside existing Laragon clinical systems without modifying Apache or MySQL.

## Operating Context

- **Network topology:** FastAPI server on `192.168.1.250:8085` (`C:\laragon\www\rmph-paging`) communicating over WebSocket (`/ws/receiver`) with a Python receiver agent on `192.168.1.39` connected to the PA amplifier, and broadcasting live state to all open browsers over `/ws/dashboard`.
- **Audio library:** Directory tree at `E:\PAGING` supporting `.mp3`, `.wav`, `.ogg`, `.m4a`, and `.flac` clips; top-level folders map to categories (files in root map to `General / Root`; nested folders map to subcategories).
- **Workstation workflow:** Operators filter by category (with `emergency` categories flagged for urgency) or search by keyword (`/` shortcut, `Esc` to clear), preview locally on their workstation speakers if unsure, then dispatch via `Play on PA` (queued) or `Now` (priority interrupt), adjust PA volume (`0–100%`), or halt playback with `Stop All`.
- **Audit trail:** Session broadcast outcomes (completed, interrupted, stopped, receiver offline, or error, along with caller IP) are recorded in memory and appended to `logs/paging_history.jsonl`.

## Capabilities and Constraints

- **Confirmed capabilities:** Real-time receiver online/offline and audio device status; master PA volume control (`0–100%`, default `85`); queued playback (`Play on PA`), priority interrupt (`Now`), queue item removal, and `Stop All`; quiet local browser `<audio>` preview; category and keyword search; library rescan (`E:\PAGING`); and audio clip upload into existing or root category folders (duplicate filenames rejected with HTTP `409`).
- **Broadcast safety constraint:** Future interface work must preserve an unmistakable functional and visual separation between silent local `Preview`, queued `Play on PA`, and immediate priority `Now` interrupt to prevent accidental live broadcasts across wards.
- **Stack & deployment constraint:** Runs in an isolated Python `.venv` (`FastAPI`, `uvicorn`, `pydantic`) serving static HTML/CSS/JS from `server/static/` on port `8085`, with no Node/frontend build pipeline and without altering adjacent Laragon services (`cmc-portal`, `er-clearance`, `rmph-queue`).
- **Auth & caller attribution:** No login gate on the LAN dashboard; requests attribute `requested_by` via client IP (`X-Forwarded-For` or socket host). Receiver connections require a shared token (`PAGING_RECEIVER_TOKEN`) and optional IP allowlist (`PAGING_ALLOWED_RECEIVER_IPS`).
- **Undecided product facts:** Full institutional expansion of the "RMPH" acronym is not documented in the repository; whether high-impact actions (`Now` interrupt, `Stop All`, or emergency clips) should require an explicit confirmation step has not been decided.

## Brand Commitments

- **Product name:** "RMPH LAN Paging Console" (page/UI) / "RMPH LAN Paging System" (docs/API).
- **Existing mark:** Compact `PA` monogram badge in the header; no external brand guidelines, logo assets, or marketing copy exist in the repository.

## Evidence on Hand

- Application server and state hub: `server/main.py`, `server/manager.py`, `server/library.py`, `server/config.py`.
- Existing web console UI: `server/static/index.html`, `server/static/styles.css`, `server/static/app.js`.
- PA amplifier receiver agent: `receiver/receiver_agent.py`, `receiver/config.json`.
- Deployment & setup documentation: `README.md`, `start_paging_server.bat`.
- Runtime-only artifacts (not stored in repository): `E:\PAGING` audio library and `logs/paging_history.jsonl`. No customer testimonials, benchmarks, or external media assets exist; future work must not fabricate them.

## Product Principles

1. **Safety through clear action separation:** Silent local preview, queued PA playback, and immediate priority interrupt (`Now`) must never be ambiguous or easy to trigger by mistake.
2. **Low-friction readiness on shared stations:** Operators under time pressure must be able to check PA receiver health, search/filter clips, dispatch, or `Stop All` immediately without navigation overhead.
3. **Shared live state across the LAN:** Every open browser console stays synchronized with the `.250` hub so ward and reception staff always see what is currently playing, queued, and recently broadcast.
4. **Self-contained, non-disruptive footprint:** Keep the lightweight FastAPI + static asset delivery model on port `8085` so deployment, updates, and troubleshooting remain simple and isolated from Laragon clinical apps.
