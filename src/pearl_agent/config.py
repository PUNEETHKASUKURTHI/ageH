from __future__ import annotations
import os, json, yaml, dataclasses
from dataclasses import dataclass, field
from typing import List, Dict, Any

@dataclass
class Scope:
    platform: str
    challenge: str
    targets: List[str]
    rules: str = ""
    time_budget: int = 120
    concurrency: int = 2
    wordlists_permitted: bool = True
    external_services_allowed: bool = False

@dataclass
class TaskConfig:
    scope: Scope
    env: Dict[str,str] = field(default_factory=dict)
    workspace: str = "workspace"
    reports_dir: str = "reports"

def load_task(path: str) -> TaskConfig:
    with open(path, "r", encoding="utf-8") as f:
        y = yaml.safe_load(f)
    scope = Scope(**y["scope"])
    env = y.get("env", {})
    return TaskConfig(scope=scope, env=env)
