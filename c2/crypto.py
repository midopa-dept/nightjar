"""AES-256-GCM 암호화/복호화. C2 서버와 임플란트가 공용."""
import os
import base64
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def generate_key() -> bytes:
    """32바이트 AES-256 키 생성."""
    return AESGCM.generate_key(bit_length=256)


def encrypt(key: bytes, plaintext: bytes) -> bytes:
    """AES-256-GCM 암호화. 반환: nonce(12B) + ciphertext + tag(16B)."""
    aesgcm = AESGCM(key)
    nonce = os.urandom(12)
    ct = aesgcm.encrypt(nonce, plaintext, None)
    return nonce + ct


def decrypt(key: bytes, data: bytes) -> bytes:
    """AES-256-GCM 복호화. data = nonce(12B) + ciphertext + tag(16B)."""
    aesgcm = AESGCM(key)
    nonce = data[:12]
    ct = data[12:]
    return aesgcm.decrypt(nonce, ct, None)


def encrypt_b64(key: bytes, plaintext: bytes) -> str:
    """암호화 후 base64 문자열 반환 (JSON 전송용)."""
    return base64.b64encode(encrypt(key, plaintext)).decode()


def decrypt_b64(key: bytes, data_b64: str) -> bytes:
    """base64 문자열 복호화."""
    return decrypt(key, base64.b64decode(data_b64))
