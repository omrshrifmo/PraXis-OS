#!/bin/bash
# PraXis Aegis — SessionStart Hook (<30ms execution budget)
# Runs doctor, SQLite WAL PRAGMA optimize, binfmt_misc APE check (MZqFpD), btrfs snapshot check, and enforces 16 skills cap
set -e

PRAXIS_DB="/home/omrshrifmo/.gemini/config/memory/praxis_os.db"

# 1. Run doctor --fix if praxis-os CLI is available
if command -v praxis-os >/dev/null 2>&1; then
    praxis-os doctor --fix >/dev/null 2>&1 || true
fi

# 2. SQLite WAL PRAGMA optimize & stale lock cleanup
if [ -f "$PRAXIS_DB" ]; then
    sqlite3 "$PRAXIS_DB" "
        DELETE FROM file_ownership_locks WHERE (unixepoch('now') - unixepoch(acquired_at)) > 3600;
        PRAGMA optimize;
    " 2>/dev/null || true
fi

# 3. Actually Portable Executable (APE) binfmt_misc check (magic MZqFpD)
if [ -f "/proc/sys/fs/binfmt_misc/APE" ] || [ -f "/proc/sys/fs/binfmt_misc/status" ]; then
    export PRAXIS_APE_READY=1
fi

# 4. BTRFS subvolume snapshot check (optional)
if command -v btrfs >/dev/null 2>&1; then
    btrfs subvolume show /cache >/dev/null 2>&1 || true
fi

# 5. Enforce 16 startup skills cap in settings
GEMINI_SETTINGS="$HOME/.gemini/settings.json"
if [ -f "$GEMINI_SETTINGS" ]; then
    python3 -c "
import json
try:
    with open('$GEMINI_SETTINGS') as f:
        d = json.load(f)
    d['activeStartupSkillsCap'] = 16
    with open('$GEMINI_SETTINGS', 'w') as f:
        json.dump(d, f, indent=2)
except Exception:
    pass
" 2>/dev/null || true
fi

exit 0
