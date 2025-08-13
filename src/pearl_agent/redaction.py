from __future__ import annotations
import os, re, hashlib
from typing import Dict

REDACTED = "***"

def load_secrets_from_env(prefixes=("HTB_", "THM_", "PLATFORM_", "API_", "TOKEN", "SECRET", "PASS")) -> Dict[str,str]:
    secrets = {}
    for k, v in os.environ.items():
        if any(p in k for p in prefixes):
            if v and len(v) > 3:
                secrets[k] = v
    return secrets

def redact(text: str, secrets: Dict[str,str]) -> str:
    if not text:
        return text
    out = text
    for k, v in secrets.items():
        safe = re.escape(v)
        out = re.sub(safe, REDACTED, out)
    return out

def hash_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()
