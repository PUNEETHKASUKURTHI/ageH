.PHONY: venv install run dry docker-build docker-run compose up down test

venv:
\tpython -m venv .venv

install: venv
\t. .venv/bin/activate && pip install -r requirements.txt

dry:
\t. .venv/bin/activate && python -m pearl_agent.main --dry-run

run:
\t. .venv/bin/activate && python -m pearl_agent.main run --task tasks/sample_htb.yaml

docker-build:
\tdocker build -t pearl-agent:latest .

docker-run:
\tdocker run --rm -it -v $(PWD)/workspace:/app/workspace -v $(PWD)/reports:/app/reports -v $(PWD)/.env:/app/.env:ro -v $(PWD)/tasks:/app/tasks:ro pearl-agent:latest run --task tasks/sample_htb.yaml

compose:
\tdocker compose up --build

up:
\tdocker compose up -d --build

down:
\tdocker compose down
