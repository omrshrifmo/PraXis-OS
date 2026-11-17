#!/bin/bash
# PraXis Command Mobile CLI for Termux / Mosh
# Usage: ./termux-praxis-cli.sh [status|mission|pause|resume|gates]

PRAXIS_HOST="${PRAXIS_HOST:-100.104.63.40}"
PRAXIS_PORT="${PRAXIS_PORT:-8420}"
BASE_URL="http://${PRAXIS_HOST}:${PRAXIS_PORT}"

CMD="${1:-status}"

case "$CMD" in
    status)
        echo "=== PraXis OS Status ==="
        curl -s "${BASE_URL}/api/status" | jq . || curl -s "${BASE_URL}/api/status"
        ;;
    gates)
        echo "=== 12-Gate Proof-of-Done Status ==="
        curl -s "${BASE_URL}/api/gates" | jq . || curl -s "${BASE_URL}/api/gates"
        ;;
    mission)
        shift
        MISSION="$*"
        if [ -z "$MISSION" ]; then
            echo "Usage: ./termux-praxis-cli.sh mission <your intent>"
            exit 1
        fi
        echo "Commissioning mission: $MISSION"
        curl -s -X POST "${BASE_URL}/api/mission" \
            -H "Content-Type: application/json" \
            -d "{\"goal\":\"$MISSION\"}"
        ;;
    pause)
        echo "Pausing swarm..."
        curl -s -X POST "${BASE_URL}/api/pause"
        ;;
    resume)
        echo "Resuming swarm..."
        curl -s -X POST "${BASE_URL}/api/resume"
        ;;
    *)
        echo "PraXis Command Mobile CLI"
        echo "Usage: $0 {status|gates|mission <text>|pause|resume}"
        ;;
esac
