# PEARL Agent — Authorized CTF/Red-Team Automation

This repo contains:
- `src/pearl_agent/*`: the automation scaffold (PEARL loop, redaction, artifacts, reporting).
- `tasks/*`: task scopes (platform, challenge, targets, rules).
- `deploy/*`: Dockerfile, docker-compose, Kubernetes manifests, systemd unit, CI workflow.
- `templates/*`: report template.

> **Use only with explicit authorization.**

---

## Local Run (Development)

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # fill tokens as needed; NEVER commit .env
mkdir -p workspace/{artifacts,loot,pcaps,screenshots,wordlists,scripts,burp} reports
python -m pearl_agent.main --dry-run
python -m pearl_agent.main run --task tasks/sample_htb.yaml
```

Artifacts land in `workspace/**`; the write-up goes to `reports/Report_*.md`.

## Docker

```bash
docker build -t pearl-agent:latest .
docker run --rm -it \
  -v $PWD/workspace:/app/workspace \
  -v $PWD/reports:/app/reports \
  -v $PWD/.env:/app/.env:ro \
  -v $PWD/tasks:/app/tasks:ro \
  pearl-agent:latest run --task tasks/sample_htb.yaml
```

Or with Compose:
```bash
cd deploy
docker compose up --build
```

## Kubernetes (optional)
```bash
kubectl apply -f deploy/k8s/pvc.yaml
kubectl apply -f deploy/k8s/configmap-tasks.yaml
kubectl apply -f deploy/k8s/secret-env.yaml
kubectl apply -f deploy/k8s/deployment.yaml
```

## GitHub: Create Repo & Push

1) **Create an empty repo** on GitHub (no README/License).
2) **Initialize locally and push**:
```bash
# from repo root
bash tools/init_repo.sh

# push with SSH
export REPO_URL=git@github.com:<YOUR_USER>/<YOUR_REPO>.git
bash tools/publish_to_github.sh

# or push with HTTPS (you'll be prompted; better: use a PAT)
export REPO_URL=https://github.com/<YOUR_USER>/<YOUR_REPO>.git
bash tools/publish_to_github.sh
```

> **Never paste tokens here.** If using HTTPS, create a GitHub **Personal Access Token (classic)**
> with `repo` scope and use it when prompted. Prefer SSH keys.

## CI
`.github/workflows/ci.yml` runs a `--dry-run` check on each push.

## Safety Rails
- Secrets loaded from `.env` and **redacted** from logs/reports.
- Low-noise first pass; intrusive actions are opt-in per `tasks/*.yaml` rules.
- Timeline of actions with exit codes in `workspace/Timeline.log`.

## Extending
- Add playbooks under `src/pearl_agent/plugins/`.
- Wire platform flag verification in `runner.py` (HTB/THM/CTFd) if ToS permits.
- Keep every action evidence-backed (artifacts + SHA256 in report).
