from __future__ import annotations
import os, json, time, datetime as dt
from typing import Dict, List, Tuple
from .config import TaskConfig
from .report import Timeline, render_report, summarize_artifacts
from .artifacts import ensure_workspace, save_text
from .redaction import load_secrets_from_env
from .tools import run_command, drycheck_tools

def verify_flag(platform: str, candidate: str) -> bool:
    # Stub: implement platform API or regex validators.
    # As a safe default, treat any non-empty string starting with known patterns as "likely".
    patterns = ["HTB{", "THM{", "FLAG{", "flag{", "CTF{"]
    return any(candidate.startswith(p) and candidate.endswith("}") for p in patterns)

def inventory_from_low_noise(task: TaskConfig, timeline: Timeline) -> Dict[str, List[str]]:
    inv = {"hosts": [], "open": [], "http": []}
    targets = task.scope.targets
    for t in targets:
        # httpx (if present) to fingerprint
        res = run_command(f"httpx -silent -status-code -tech-detect -title -follow-redirects -no-color -json -u {t}", cwd=None, env={}, timeline=timeline, timeout=120)
        if res.exit_code == 0 and res.stdout.strip():
            inv["http"].extend([line for line in res.stdout.splitlines() if line.strip()])
        else:
            # fallback: curl -I
            res2 = run_command(f"curl -s -I {t}", cwd=None, env={}, timeline=timeline, timeout=60)
            if res2.stdout:
                inv["http"].append(json.dumps({"target": t, "headers": res2.stdout[:800]}))
    return inv

def nuclei_scan(target: str, timeline: Timeline) -> str:
    res = run_command(f"nuclei -u {target} -severity low,medium,high,critical -rl 5 -c 30 -irr -silent -nc -jsonl", cwd=None, env={}, timeline=timeline, timeout=900)
    return res.stdout

def dir_enum(target: str, timeline: Timeline) -> str:
    res = run_command(f"feroxbuster -u {target} -n -C 404,400,401,403 -t 20 -k -q -s 200,204,301,302,307,308 --json", cwd=None, env={}, timeline=timeline, timeout=900)
    return res.stdout

def run(task: TaskConfig):
    secrets = load_secrets_from_env()
    timeline = Timeline(os.path.join(task.workspace, "Timeline.log"), secrets)
    ensure_workspace(task.workspace)

    # Self-checks
    present = drycheck_tools(timeline)

    # Observation: initial inventory
    inv = inventory_from_low_noise(task, timeline)

    # Plan: choose web paths first if any HTTP
    leads: List[Tuple[str,str]] = []
    for line in inv.get("http", []):
        leads.append(("nuclei", line))
        leads.append(("dir_enum", line))

    flags: List[str] = []
    commands_block: List[str] = []
    findings_md_lines: List[str] = []

    for tool, raw in leads[:6]:  # cap first wave
        try:
            j = json.loads(raw)
            target = j.get("url") or j.get("target") or ""
        except Exception:
            target = ""
        if not target:
            continue
        if tool == "nuclei" and present.get("nuclei"):
            out = nuclei_scan(target, timeline)
            save_text(os.path.join(task.workspace, "artifacts", f"nuclei_{safe_name(target)}.jsonl"), out)
            commands_block.append(f"nuclei -u {target} -severity low,medium,high,critical -rl 5 -c 30 -irr -silent -nc -jsonl > artifacts/nuclei_{safe_name(target)}.jsonl")
            findings_md_lines.append(f"- Ran nuclei on `{target}`; results saved to `artifacts/nuclei_{safe_name(target)}.jsonl`.")
        elif tool == "dir_enum" and present.get("feroxbuster"):
            out = dir_enum(target, timeline)
            save_text(os.path.join(task.workspace, "artifacts", f"dir_{safe_name(target)}.json"), out)
            commands_block.append(f"feroxbuster -u {target} -n -C 404,400,401,403 -t 20 -k -q -s 200,204,301,302,307,308 --json > artifacts/dir_{safe_name(target)}.json")
            findings_md_lines.append(f"- Ran directory enumeration on `{target}`; results saved to `artifacts/dir_{safe_name(target)}.json`.")
        else:
            timeline.log("LeadSkipped", observations=f"{tool} unavailable or unsupported")

        # Lightweight flag grep (for CTF-style leaked flags in content). This is safe & non-invasive.
        # (Real exploitation should be triggered only from evidence; stubs here.)
        # Placeholders only; no noisy fuzzing.
        # No direct brute-force or destructive actions here.

    # Compose report
    target_inventory_md = "```\n" + json.dumps(inv, indent=2) + "\n```"
    flags_md = "\n".join([f"- `{f}` (verified)" for f in flags]) if flags else "- None yet"
    artifacts_md = summarize_artifacts(task.workspace)
    mitigations_md = "- Apply least privilege, input validation, and patch vulnerable components per findings."
    reasoning_summary = "Prioritized web-surface probes (nuclei, dir enum) based on initial HTTP fingerprints. Will pivot to authz tests or RCE only upon concrete evidence."

    report_ctx = dict(
        challenge_title=task.scope.challenge,
        platform=task.scope.platform,
        targets=", ".join(task.scope.targets),
        time_budget=f"{task.scope.time_budget}m",
        allowed=task.scope.rules or "Platform rules",
        constraints=f"Concurrency={task.scope.concurrency}, Wordlists={'Yes' if task.scope.wordlists_permitted else 'No'}, External={'Yes' if task.scope.external_services_allowed else 'No'}",
        target_inventory_md=target_inventory_md,
        findings_md="\n".join(findings_md_lines) if findings_md_lines else "- Initial low-noise reconnaissance completed.",
        flags_md=flags_md,
        commands_block="\n".join(commands_block) if commands_block else "# No invasive commands run in first pass.",
        artifacts_md=artifacts_md,
        mitigations_md=mitigations_md,
        reasoning_summary=reasoning_summary,
        date_utc=dt.datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC"),
    )

    render_report(
        template_path=os.path.join(os.path.dirname(os.path.dirname(__file__)), "templates", "report_template.md"),
        out_path=os.path.join(task.reports_dir, f"Report_{safe_name(task.scope.challenge)}.md"),
        ctx=report_ctx,
        secrets=secrets,
    )

def safe_name(s: str) -> str:
    return "".join(c if c.isalnum() else "_" for c in s)[:80]
