"""Run the web app so a phone on the same Wi-Fi can open it. Shows a QR code.

Start the worker as usual in another terminal:  uv run generate_process.py
Then start this file:                           uv run run_on_phone.py
"""
import socket

import qrcode

from main import app

PORT = 5000
QR_FILE = "phone_qr.png"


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
    qr = qrcode.QRCode(border=2)
    qr.add_data(url)
    qr.make(fit=True)
    qr.print_ascii(invert=True)
    qr.make_image().save(QR_FILE)


if __name__ == "__main__":
    url = f"http://{lan_ip()}:{PORT}"
    print(f"\nScan this QR code with your phone (same Wi-Fi): {url}")
    print(f"The QR code is also saved as {QR_FILE}\n")
    show_qr(url)
    # debug is off on purpose: debug mode must never be open to the network
    app.run(host="0.0.0.0", port=PORT, debug=False)
