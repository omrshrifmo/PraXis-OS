#!/bin/bash
# PraXis Aegis — PostToolUse Hook (<80ms AST syntax & Brand Voice check)
set -e

FILE_CHANGED="${1:-}"

if [ -n "$FILE_CHANGED" ] && [ -f "$FILE_CHANGED" ]; then
    # Python syntax verification
    if [[ "$FILE_CHANGED" == *.py ]]; then
        python3 -m py_compile "$FILE_CHANGED" 2>/dev/null || {
            echo "[PraXis Hook] Python syntax check failed on $FILE_CHANGED" >&2
            exit 1
        }
    fi

    # Brand voice linter check on documentation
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
fi

exit 0
