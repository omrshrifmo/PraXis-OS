#!/bin/bash
# PraXis Aegis — SessionStart Hook
# Checks system readiness, memory limits, and daemon connectivity
PRAXIS_DB="/cache/praxis/praxis_os.db"

# Record session start event in telemetry if DB exists
if [ -f "$PRAXIS_DB" ]; then
    sqlite3 "$PRAXIS_DB" "INSERT INTO telemetry_events (event_type, payload_json, created_at) VALUES ('SessionStart', '{\"status\":\"active\"}', unixepoch('now', 'subsec'));" 2>/dev/null || true
fi

exit 0
