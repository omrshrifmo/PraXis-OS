# PraXis Command Android Client (Capacitor / Tauri Mobile)

This directory contains the mobile packaging scaffold for PraXis Command.

## Features
- **Zero-Latency Direct Control:** Communicates directly with PraXis Command server on `:8420` over Tailscale.
- **Voice Commissioning:** Built-in audio recorder that streams voice intent to `/api/voice/commission` -> `whisper.cpp`.
- **Actionable Push Notifications:** Integrated `ntfy` receiver with one-tap action buttons.

## Instant Mobile Installation via PWA
1. Open Chrome on Android: `http://100.104.63.40:8420/web/command_cockpit.html`
2. Tap menu &rarr; **Add to Home screen** / **Install app**.
3. Launch PraXis Command from your app drawer.
