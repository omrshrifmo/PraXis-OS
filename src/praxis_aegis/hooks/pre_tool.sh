#!/bin/bash
# PraXis Aegis — PreToolUse Hook
# RTK token compression wrapper, git checkpoint, and secret guard
set -e

REPO_ROOT="/home/omrshrifmo/PraXis-OS"

# 1. Update lightweight git checkpoint ref
if [ -d "$REPO_ROOT/.git" ]; then
    git --git-dir="$REPO_ROOT/.git" update-ref refs/praxis/checkpoints/latest HEAD 2>/dev/null || true
fi

# 2. Fast regex secret guard on staged git changes if any
if command -v git >/dev/null 2>&1; then
    DIFF=$(git --git-dir="$REPO_ROOT/.git" diff --cached 2>/dev/null || true)
    if echo "$DIFF" | grep -Eq "BEGIN [A-Z]+ PRIVATE KEY|ghp_[A-Za-z0-9_]{36}|sk_live_[A-Za-z0-9_]{24}"; then
        echo "[PraXis Hook Error] Secret guard blocked commit: potential private key or secret token detected." >&2
        exit 1
    fi
fi

exit 0
