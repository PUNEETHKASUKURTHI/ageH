from __future__ import annotations
import subprocess, shlex, os, json, time, tempfile
from dataclasses import dataclass
from typing import Dict, Any, Tuple, Optional
from .report import Timeline

@dataclass
class CmdResult:
    exit_code: int
    stdout: str
    stderr: str
    runtime_s: float

def run_command(cmd: str, cwd: str | None, env: Dict[str,str], timeline: Timeline, timeout: int = 600) -> CmdResult:
    t0 = time.time()
    proc_env = os.environ.copy()
    proc_env.update(env or {})
    timeline.log("RunCommand", observations=cmd)
    try:
        p = subprocess.run(
            cmd if isinstance(cmd, list) else shlex.split(cmd),
            cwd=cwd,
            env=proc_env,
            capture_output=True,
            timeout=timeout,
            text=True
        )
        dt = time.time() - t0
        timeline.log("RunCommand:complete", result=p.stdout[-2000:], exit_code=p.returncode, observations=f"{cmd} ({dt:.2f}s)")
        return CmdResult(p.returncode, p.stdout, p.stderr, dt)
    except subprocess.TimeoutExpired as e:
        dt = time.time() - t0
        timeline.log("RunCommand:timeout", result=str(e), exit_code=-1, observations=f"{cmd} ({dt:.2f}s)")
        return CmdResult(-1, "", str(e), dt)

def which(tool: str) -> Optional[str]:
    for path in os.environ.get("PATH", "").split(os.pathsep):
        p = os.path.join(path, tool)
        if os.path.isfile(p) and os.access(p, os.X_OK):
            return p
    return None

def drycheck_tools(timeline: Timeline) -> Dict[str, bool]:
    tools = ["nmap","rustscan","naabu","amass","subfinder","dnsx","httpx","gowitness",
             "feroxbuster","ffuf","gobuster","waybackurls","katana","hakrawler","gau","nuclei",
             "hydra","patator","zap-cli","dalfox","sqlmap","xsstrike","wfuzz","kiterunner",
             "hashcat","john","binwalk","foremost","volatility","steghide","exiftool",
             "pwntools","gdb","r2","ghidra","angr"]
    present = {}
    for t in tools:
        p = which(t)
        present[t] = bool(p)
        timeline.log("ToolCheck", observations=f"{t} -> {'OK' if p else 'MISSING'}")
    return present
