#!/usr/bin/env bash
# PraXis OS v3.0 Native Desktop Launcher with Wayland/Hyprland Safety
set -eo pipefail

# Wayland / Hyprland safety on Intel/NVIDIA hybrid GPUs
if [ "${XDG_SESSION_TYPE:-}" = "wayland" ] || [ -n "${HYPRLAND_INSTANCE_SIGNATURE:-}" ]; then
    export WEBKIT_DISABLE_DMABUF_RENDERER=1
    export GDK_BACKEND=wayland,x11
fi

# Ensure user systemd services or backend are running
if ! curl -sf http://127.0.0.1:8420/api/health >/dev/null 2>&1; then
    systemctl --user start praxis-command praxis-aegis 2>/dev/null || true
    # If systemd user service not active, spawn via python3
    if ! curl -sf http://127.0.0.1:8420/api/health >/dev/null 2>&1; then
        python3 /home/omrshrifmo/PraXis-OS/src/praxis_command/server.py >/dev/null 2>&1 &
        sleep 1
    fi
fi

# If Tauri native binary exists, launch it
TAURI_BIN="/home/omrshrifmo/PraXis-OS/src/praxis_command/desktop/src-tauri/target/release/praxis-desktop"
if [ -x "$TAURI_BIN" ]; then
    exec "$TAURI_BIN" "$@"
fi

# Fallback to desktop python launcher or browser app window
exec python3 /home/omrshrifmo/PraXis-OS/src/praxis_command/desktop/praxis_desktop.py "$@"
