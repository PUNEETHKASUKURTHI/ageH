#!/usr/bin/env bash
set -euo pipefail

if ! command -v git >/dev/null 2>&1; then
  echo "git not found"; exit 1
fi

git init
git branch -M main
git add .
git commit -m "feat: initial commit of PEARL agent and deploy assets"
echo "Local git repo initialized."
