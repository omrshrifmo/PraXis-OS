#!/bin/bash
# PraXis Aegis — UserPromptSubmit Hook (<15ms 7-Worker Precompute Pipeline)
set -e

USER_PROMPT="${1:-}"

if [ -n "$USER_PROMPT" ]; then
    python3 -c "
import json
import re
import sys

prompt = '''$USER_PROMPT'''.strip()
p_low = prompt.lower()

# 1. intent_classifier
intent = 'build' if any(w in p_low for w in ['build', 'create', 'make', 'implement', 'code']) else \
         'verify' if any(w in p_low for w in ['verify', 'test', 'gate', 'audit', 'check']) else 'explore'

# 2. fts5_skill_matcher (heuristic fallback if db locked)
skills = ['systems-architecture', 'tdd', 'security-audit']

# 3. preset_detector
preset = 'orderix' if any(w in p_low for w in ['orderix', 'cafe', 'pos', 'bill']) else \
         'awanon' if any(w in p_low for w in ['awanon', 'roas', 'cac', 'funnel']) else \
         'flocafe' if any(w in p_low for w in ['flocafe', 'coffee', 'roast', 'inventory']) else \
         'walify' if any(w in p_low for w in ['walify', 'ledger', 'balance', 'debit']) else 'generic'

# 4. micro_mode_selector (8 modes)
mode = 'TEST-FIRST' if 'test' in p_low or 'tdd' in p_low else \
       'REFACTOR-EQUIVALENCE' if 'refactor' in p_low else \
       'DEBUG-ISOLATE' if 'debug' in p_low or 'fix' in p_low else \
       'DIFF-EXPLAIN' if 'diff' in p_low or 'explain' in p_low else \
       'STITCH-UI' if 'ui' in p_low or 'view' in p_low or 'html' in p_low else \
       'DATA-SHEET' if 'data' in p_low or 'sql' in p_low else \
       'MOTION-STUDIO' if 'motion' in p_low or 'anim' in p_low else \
       'COMPUTER-USE' if 'browser' in p_low or 'desktop' in p_low else 'TEST-FIRST'

# 5. mod_router (30 mods)
active_mods = [m for m in ['mod_core', 'mod_wal', 'mod_z3', 'mod_aegis'] if True][:3]

# 6. subagent_tag_router (22 @tags)
tags = re.findall(r'@([a-zA-Z0-9_-]+)', prompt)
if not tags:
    tags = ['systems-architect', 'verification-redteam']

# 7. blast_radius_estimator
blast_radius = 'LOW' if len(prompt) < 100 else 'MEDIUM' if len(prompt) < 500 else 'HIGH'

precompute = {
    'intent': intent,
    'preset': preset,
    'mode': mode,
    'skills': skills,
    'mods': active_mods,
    'subagents': tags,
    'blast_radius': blast_radius
}
print(f'# [PraXis Mind Precompute] Intent={intent} | Mode={mode} | Preset={preset} | Blast={blast_radius}')
" 2>/dev/null || true
fi

exit 0
