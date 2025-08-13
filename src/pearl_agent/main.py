from __future__ import annotations
import os, argparse, sys, pathlib
from dotenv import dotenv_values
from rich import print
from .config import load_task
from .runner import run
from .artifacts import ensure_workspace
from .report import Timeline
from .redaction import load_secrets_from_env
from .tools import drycheck_tools

def load_dotenv_into_env(dotenv_path: str = ".env"):
    if os.path.exists(dotenv_path):
        envs = dotenv_values(dotenv_path)
        for k, v in envs.items():
            if v is not None:
                os.environ[k] = v

def cli():
    ap = argparse.ArgumentParser(prog="pearl-agent", description="Authorized-only autonomous CTF/red-team agent")
    sub = ap.add_subparsers(dest="cmd")

    ap.add_argument("--dry-run", action="store_true", help="Run self-checks and exit")

    r = sub.add_parser("run", help="Run against a task file")
    r.add_argument("--task", required=True, help="Path to YAML task")

    args = ap.parse_args()

    load_dotenv_into_env()

    if args.dry_run:
        ws = "workspace"
        ensure_workspace(ws)
        tl = Timeline(os.path.join(ws, "Timeline.log"), load_secrets_from_env())
        print("[bold cyan]Performing dry-run checks...[/]")
        present = drycheck_tools(tl)
        ok = sum(1 for v in present.values() if v)
        print(f"[green]Tooling present:[/] {ok}/{len(present)} (missing tools are fine; agent degrades gracefully)")
        sys.exit(0)

    if args.cmd == "run":
        task = load_task(args.task)
        os.makedirs(task.workspace, exist_ok=True)
        os.makedirs(task.reports_dir, exist_ok=True)
        run(task)
        print(f"[bold green]Run complete.[/] Check reports in `{task.reports_dir}` and artifacts in `{task.workspace}`.")
    else:
        ap.print_help()

if __name__ == "__main__":
    cli()
