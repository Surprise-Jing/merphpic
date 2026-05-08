import base64
import os
import struct
import tempfile
import zlib

from tools.image_tools import load_image_as_base64


def _create_minimal_png() -> bytes:
    signature = b'\x89PNG\r\n\x1a\n'
    ihdr_data = struct.pack('>IIBBBBB', 1, 1, 8, 2, 0, 0, 0)
    ihdr_crc = zlib.crc32(b'IHDR' + ihdr_data) & 0xffffffff
    ihdr = struct.pack('>I', 13) + b'IHDR' + ihdr_data + struct.pack('>I', ihdr_crc)
    raw = zlib.compress(b'\x00\xff\x00\x00')
    idat_crc = zlib.crc32(b'IDAT' + raw) & 0xffffffff
    idat = struct.pack('>I', len(raw)) + b'IDAT' + raw + struct.pack('>I', idat_crc)
    iend_crc = zlib.crc32(b'IEND') & 0xffffffff
    iend = struct.pack('>I', 0) + b'IEND' + struct.pack('>I', iend_crc)
    return signature + ihdr + idat + iend


def test_load_image_as_base64():
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
        f.write(_create_minimal_png())
        tmp_path = f.name
    try:
        result = load_image_as_base64(tmp_path)
        decoded = base64.b64decode(result)
        assert decoded[:4] == b'\x89PNG'
    finally:
        os.unlink(tmp_path)
