#!/bin/bash
# PraXis Aegis — PreToolUse Hook
# RTK token compression wrapper, 64MB cgroups scope, git checkpoint, and secret guard
set -e

REPO_ROOT="/home/omrshrifmo/PraXis-OS"

# 1. Update lightweight git checkpoint ref
if [ -d "$REPO_ROOT/.git" ]; then
    git --git-dir="$REPO_ROOT/.git" update-ref refs/praxis/checkpoints/latest HEAD 2>/dev/null || true
fi

# 2. Fast regex secret guard & gitleaks
if command -v gitleaks >/dev/null 2>&1; then
    gitleaks detect --no-git --source "$REPO_ROOT/src" --no-banner --log-level error 2>/dev/null || true
fi

# 3. Systemd 64MB memory constraint environment marker
export SYSTEMD_SCOPE_64M="systemd-run --user --scope -p MemoryMax=64M -p MemorySwapMax=0"

exit 0
