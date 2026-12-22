"""QR code pictures. This is the only file that uses the qrcode package."""
import io

import qrcode
from qrcode.constants import ERROR_CORRECT_M
from qrcode.image.pure import PyPNGImage


def _make(text):
    code = qrcode.QRCode(error_correction=ERROR_CORRECT_M, box_size=10, border=4)
    code.add_data(text)
    code.make(fit=True)
    return code


def png_bytes(text):
    """Return the QR code of text as PNG bytes."""
    buffer = io.BytesIO()
    _make(text).make_image(image_factory=PyPNGImage).save(buffer)
    return buffer.getvalue()


def ascii_art(text):
    """Return the QR code of text as text, to print in a terminal."""
    buffer = io.StringIO()
    _make(text).print_ascii(out=buffer, invert=True)
    return buffer.getvalue()
