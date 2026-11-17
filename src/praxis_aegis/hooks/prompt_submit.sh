#!/bin/bash
# PraXis Aegis — UserPromptSubmit Hook (<1ms FTS5 memory vault injection)
# Injects top-matching skills & SOPs while respecting the 16 active skills cap
set -e

USER_PROMPT="${1:-}"
PRAXIS_DB="/home/omrshrifmo/.gemini/config/memory/praxis_os.db"

if [ -n "$USER_PROMPT" ] && [ -f "$PRAXIS_DB" ]; then
    MATCHES=$(sqlite3 "$PRAXIS_DB" "
        SELECT name || ': ' || substr(description, 1, 80)
        FROM vault_skills_fts
        WHERE vault_skills_fts MATCH '$USER_PROMPT'
        LIMIT 3;
    " 2>/dev/null || true)

    if [ -n "$MATCHES" ]; then
        echo "# [PraXis Vault Injected Skills (FTS5)]"
        echo "$MATCHES"
    fi
fi

exit 0
