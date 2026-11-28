import tempfile
import unittest
from pathlib import Path
import base64
from cryptography.hazmat.primitives import serialization
from wallet import generate

class WalletTests(unittest.TestCase):
    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            public, path = generate("test-password-123", Path(tmp))
            key = serialization.load_pem_private_key(path.read_bytes(), b"test-password-123")
            raw = key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
            self.assertEqual(public, base64.urlsafe_b64encode(raw).rstrip(b"=").decode())
            key.public_key().verify(key.sign(b"test"), b"test")
    def test_short_password(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                generate("short", Path(tmp))
