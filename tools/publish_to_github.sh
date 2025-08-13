#!/usr/bin/env bash
set -euo pipefail
: "${REPO_URL:?Set REPO_URL to your GitHub repo, e.g., git@github.com:USER/REPO.git}"

git remote add origin "$REPO_URL" || git remote set-url origin "$REPO_URL"
git push -u origin main
echo "Pushed to $REPO_URL"
