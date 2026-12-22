"""Start the app for a demo and show a QR code that phones can scan.

Normal use (works on any network, uses a free Cloudflare Quick Tunnel):
    uv run run_demo.py
Same Wi-Fi only (no tunnel, no extra program):
    uv run run_demo.py --wifi

Start the worker in another terminal first:  uv run generate_process.py
Do NOT run main.py at the same time. This file starts the web app by itself.
"""
import os
import queue
import re
import shutil
import socket
import subprocess
import sys
import threading
import time

from werkzeug.serving import make_server

from core import demo_link
from main import app
from services import qrcode_png

PORT = 5000
QR_FILE = "demo_qr.png"
TUNNEL_URL = re.compile(r"https://[a-z0-9-]+\.trycloudflare\.com")
TUNNEL_WAIT_SECONDS = 60


def find_cloudflared():
    """Return the path of the cloudflared program, or None."""
    for name in ("cloudflared", "cloudflared.exe", "cloudflared-windows-amd64.exe"):
        found = shutil.which(name) or (os.path.abspath(name) if os.path.isfile(name) else None)
        if found:
            return found
    return None


def lan_ip():
    """Return the IP address of this computer on the local network."""
    probe = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        probe.connect(("10.255.255.255", 1))  # no data is sent
        return probe.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        probe.close()


def show_qr(url):
    """Tell the web app its address (the home page shows the QR code) and print the code."""
    demo_link.set_url(url)
    print(qrcode_png.ascii_art(url))
    with open(QR_FILE, "wb") as file:
        file.write(qrcode_png.png_bytes(url))
    print(f"\nScan the QR code with a phone, or open: {url}")
    print(f"The QR code is also saved as {QR_FILE}, and the home page shows it.\n")


def port_in_use(host="127.0.0.1"):
    """Return True when another program (for example main.py) already uses the port."""
    probe = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    probe.settimeout(1)
    try:
        return probe.connect_ex((host, PORT)) == 0
    finally:
        probe.close()


def start_server(host):
    """Run the Flask app in a background thread. Debug mode stays off."""
    server = make_server(host, PORT, app, threaded=True)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def start_tunnel(program):
    """Start cloudflared. Return (process, public_url)."""
    process = subprocess.Popen(
        [program, "tunnel", "--no-autoupdate", "--url", f"http://127.0.0.1:{PORT}"],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
    )
    lines = queue.Queue()

    def read_output():
        for line in process.stdout:  # keep reading, or cloudflared can block
            lines.put(line)

    threading.Thread(target=read_output, daemon=True).start()
    deadline = time.time() + TUNNEL_WAIT_SECONDS
    while time.time() < deadline:
        try:
            line = lines.get(timeout=1)
        except queue.Empty:
            if process.poll() is not None:
                break
            continue
        match = TUNNEL_URL.search(line)
        if match:
            return process, match.group(0)
    process.terminate()
    raise RuntimeError("cloudflared did not give a public link. Check the internet connection.")


def warn_about_keys():
    if os.getenv("ELEVENLABS_API_KEY"):
        print("WARNING: ELEVENLABS_API_KEY is set. Visitors can use your ElevenLabs credits.")
        print("         Remove the key from .env for the demo if you want free voices only.\n")


def main():
    if port_in_use():
        sys.exit(f"Port {PORT} is already in use. Close main.py (or any other copy of the app) "
                 "and start run_demo.py again. run_demo.py starts the web app by itself.")
    warn_about_keys()
    if "--wifi" in sys.argv:
        start_server("0.0.0.0")
        show_qr(f"http://{lan_ip()}:{PORT}")
        threading.Event().wait()  # run until Ctrl+C
        return

    program = find_cloudflared()
    if program is None:
        sys.exit("cloudflared was not found. Install it first (see the steps in the guide), "
                 "or run with --wifi.")
    start_server("127.0.0.1")  # only the tunnel can reach the app
    process, url = start_tunnel(program)
    show_qr(url)
    print("Keep this window open during the demo. Press Ctrl+C to stop.")
    try:
        process.wait()
    finally:
        process.terminate()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nStopped.")
