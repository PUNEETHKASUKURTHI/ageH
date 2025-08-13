from __future__ import annotations
import os, datetime as dt
from typing import List, Dict
from .redaction import redact
from .artifacts import list_artifacts

class Timeline:
    def __init__(self, path: str, secrets: Dict[str,str]):
        self.path = path
        self.secrets = secrets
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(self.path, "a", encoding="utf-8") as f:
            f.write("# Timeline.log (UTC)\n")

    def log(self, action: str, result: str = "", exit_code: int | None = None, observations: str = ""):
        ts = dt.datetime.utcnow().isoformat() + "Z"
        line = f"{ts} | {action} | exit={exit_code if exit_code is not None else '-'} | {observations}\n"
        safe = redact(line + (("\n" + result) if result else ""), self.secrets)
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(safe + "\n")

def render_report(template_path: str, out_path: str, ctx: Dict, secrets: Dict[str,str]):
    with open(template_path, "r", encoding="utf-8") as f:
        tpl = f.read()
    report = tpl.format(**ctx)
    safe = redact(report, secrets)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(safe)

def summarize_artifacts(root: str) -> str:
    items = list_artifacts(root)
    if not items:
        return "- None"
    lines = []
    for path, sha in items:
        rel = os.path.relpath(path)
        lines.append(f"- `{rel}` — SHA256 `{sha}`")
    return "\n".join(lines)
