# Contributing

- Only contribute playbooks that respect **authorized-only** usage.
- Avoid adding brute-force defaults; all intrusive actions must be **opt-in** via task scope rules.
- Keep artifacts reproducible; prefer scripts over screenshots when possible.
- Add/update tests in `.github/workflows/ci.yml` (at least `--dry-run`).

## Dev quickstart
```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python -m pearl_agent.main --dry-run
```
