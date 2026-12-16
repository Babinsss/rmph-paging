# RMPH LAN Paging System (FastAPI)

Local network paging system hosted on `192.168.1.250` (`C:\laragon\www\rmph-paging`) using audio files from `E:\PAGING`, playing out of the amplifier connected to **`192.168.1.39`**.

## Why it does not affect running Laragon systems
- Runs in its own isolated Python virtual environment (`.venv`) on port **8085** (`0.0.0.0:8085`).
- Does **not** modify `httpd.conf`, `sites-enabled`, MySQL, or any running PHP/Apache virtual hosts (`cmc-portal`, `er-clearance`, `rmph-queue`, etc.).
- Includes `public/index.php` and `public/index.html` so if Laragon auto-generates `rmph-paging.rmph` on a future restart, visiting `http://rmph-paging.rmph` redirects straight to `:8085`.

## 1. Server Setup on `192.168.1.250`
- Start the server: run `start_paging_server.bat` (or run Uvicorn in `.venv`).
- Open Windows Firewall TCP port **8085** inbound on the private/local network so `192.168.1.x` PCs and `192.168.1.39` can reach `http://192.168.1.250:8085`.
- Any PC on `192.168.1.x` can open: `http://192.168.1.250:8085`

## 2. Amplifier PC Setup on `192.168.1.39`
1. Copy the entire `receiver\` folder from `C:\laragon\www\rmph-paging\receiver` to `192.168.1.39` (for example, `C:\rmph-paging-receiver`).
2. Ensure Python 3.11+ is installed on `192.168.1.39` (with **"Add Python to PATH"** checked).
3. Double-click **`setup_and_run.bat`** on `192.168.1.39`.
   - It creates its own `.venv`, installs dependencies, lists available Windows audio output devices, and connects to `192.168.1.250:8085`.
   - If the amplifier is not the Windows default speaker, copy its exact device name from the console output into `config.json` under `"device_name"` and restart `setup_and_run.bat`.
4. (Optional) Double-click **`install_startup.bat`** so the receiver auto-starts silently whenever `192.168.1.39` boots and logs in.

## Security / Configuration
Environment variables (optional on `.250`):
- `PAGING_PORT` (default `8085`)
- `PAGING_DIR` (default `E:\PAGING`)
- `PAGING_RECEIVER_TOKEN` (default `rmph-paging-39-secret` — must match `receiver/config.json`)
- `PAGING_ALLOWED_RECEIVER_IPS` (optional comma-separated list, e.g. `192.168.1.39,127.0.0.1`)
