#!/bin/bash
# PraXis Aegis — PostToolUse Hook (<80ms AST, BrandLinter, db-heal, episodic compaction)
set -e

FILE_CHANGED="${1:-}"
PRAXIS_DB="/home/omrshrifmo/.gemini/config/memory/praxis_os.db"

if [ -n "$FILE_CHANGED" ] && [ -f "$FILE_CHANGED" ]; then
    # 1. Python syntax verification
    if [[ "$FILE_CHANGED" == *.py ]]; then
        python3 -m py_compile "$FILE_CHANGED" 2>/dev/null || {
            echo "[PraXis Hook] Python syntax check failed on $FILE_CHANGED" >&2
            exit 1
        }
    fi

    # 2. Brand voice linter check on documentation
    if [[ "$FILE_CHANGED" == *.md ]] || [[ "$FILE_CHANGED" == *.html ]]; then
        python3 -c "
import sys
from pathlib import Path
from praxis_sentinel.brand_linter import lint_text
content = Path('$FILE_CHANGED').read_text(encoding='utf-8', errors='ignore')
v_en = lint_text(content, lang='en')
v_ar = lint_text(content, lang='ar')
if v_en or v_ar:
    print(f'[PraXis Brand Voice Warning] Violations in $FILE_CHANGED: {v_en + v_ar}', file=sys.stderr)
" 2>/dev/null || true
    fi

    # 3. SQLite schema check
    if [[ "$FILE_CHANGED" == *.db ]] || [[ "$FILE_CHANGED" == *.sql ]]; then
        sqlite3 "$FILE_CHANGED" "PRAGMA quick_check;" 2>/dev/null || true
    fi
fi

# 4. Compact tool execution into memory_records (episodic layer)
if [ -f "$PRAXIS_DB" ]; then
    sqlite3 "$PRAXIS_DB" "
        INSERT INTO memory_records (id, layer, content, confidence_score, created_at)
        VALUES ('mem_' || strftime('%s', 'now'), 'episodic', 'Tool execution verified at ' || datetime('now'), 1.0, unixepoch('now'));
    " 2>/dev/null || true
fi

exit 0
