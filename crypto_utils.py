import os
import base64
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

_KEY_FILE = "edge_demo.key"

def get_key():
    if not os.path.exists(_KEY_FILE):
        with open(_KEY_FILE, "wb") as f:
            f.write(AESGCM.generate_key(bit_length=256))
    with open(_KEY_FILE, "rb") as f:
        return f.read()

def encrypt_text(text):
    key = get_key()
    nonce = os.urandom(12)
    ciphertext = AESGCM(key).encrypt(nonce, text.encode("utf-8"), None)
    return base64.b64encode(nonce + ciphertext).decode("ascii")
