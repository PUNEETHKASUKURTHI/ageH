from __future__ import annotations
import os, shutil, datetime as dt
from typing import List, Dict, Tuple
from .redaction import hash_file

ART_DIRS = ["artifacts", "loot", "pcaps", "screenshots", "wordlists", "scripts", "burp"]

def ensure_workspace(root: str):
    for d in ART_DIRS:
        os.makedirs(os.path.join(root, d), exist_ok=True)

def save_text(path: str, content: str):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

def list_artifacts(root: str) -> List[Tuple[str,str]]:
    out = []
    for d in ART_DIRS:
        p = os.path.join(root, d)
        if os.path.isdir(p):
            for dirpath, _, filenames in os.walk(p):
                for fn in filenames:
                    fp = os.path.join(dirpath, fn)
                    try:
                        out.append((fp, hash_file(fp)))
                    except Exception:
                        pass
    return out
