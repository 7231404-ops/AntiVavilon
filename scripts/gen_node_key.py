#!/usr/bin/env python3
"""Генерация Ed25519-пары для узла (cryptography, без pynacl).
Приватный ключ — на узле (chmod 600), публичный — аудитору (chmod 644).
Raw-формат: 32 байта приватного, 32 байта публичного.
"""
import os, base64
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization

out = os.path.expanduser("~/AntiVavilon/keys")
os.makedirs(out, exist_ok=True)
os.chmod(out, 0o700)

sk = Ed25519PrivateKey.generate()
raw_sk = sk.private_bytes(
    encoding=serialization.Encoding.Raw,
    format=serialization.PrivateFormat.Raw,
    encryption_algorithm=serialization.NoEncryption(),
)
raw_vk = sk.public_key().public_bytes(
    encoding=serialization.Encoding.Raw,
    format=serialization.PublicFormat.Raw,
)

sk_path = os.path.join(out, "tch20.ed25519.key")
vk_path = os.path.join(out, "tch20.ed25519.pub")

with open(sk_path, "wb") as f:
    f.write(raw_sk)
os.chmod(sk_path, 0o600)
with open(vk_path, "wb") as f:
    f.write(raw_vk)
os.chmod(vk_path, 0o644)

print("private:", sk_path)
print("public :", vk_path)
print("pubkey_b64:", base64.b64encode(raw_vk).decode())
print("pubkey_hex:", raw_vk.hex())
