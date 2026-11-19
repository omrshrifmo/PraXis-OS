# PraXis OS Architectural Walkthrough & Verification Summary
> **Version:** 3.0.1  
> **Timestamp:** 2026-11-19 22:55:52 UTC  

## 1. Executive Summary
PraXis OS is the Autonomous Software Civilization: a fully self-contained, zero-bloat runtime
executing from natural language intent directly to verified, living production software.

## 2. Verified Subsystems
1. **PraXis OS Spine:** 20 SQLite WAL tables, dual-sync persistence, 76 native MCP tools.
2. **PraXis Mind:** 4-Tier Bifrost router, 12 WebChat platforms, <1ms FTS5 knowledge vault.
3. **PraXis Forge:** 22 subagent genomes, 11 peer coding engines (including Hermes), parallel worktree manager.
4. **PraXis Sentinel:** 12-Gate Proof-of-Done, Z3 SMT mathematical theorem proving.
5. **PraXis Aegis:** 24/7 daemon, 5 lifecycle hooks, RTK token compression, 64MB cgroups.
6. **PraXis Genesis:** BMAD product discovery, market validator, Stripe/Paymob monetization.
7. **PraXis Command:** Focus/Pro dual cockpit, native Tauri desktop shell, Android APK, real-time AG-UI SSE stream.
8. **PraXis Silicon:** Substrate profiler, energy & latency optimizer, RISC-V simulator.

## 3. Human Experience & Cockpit Architecture (`command_cockpit.html`)
The PraXis Command UI (`src/praxis_command/web_suite/command_cockpit.html`) provides a human-centered control plane:
- **Calm Focus Mode (Default View):** Zero internal jargon or telemetry walls visible. 3-zone layout:
  - *Left Sidebar:* Active projects, recent tasks, phone pairing status, and pure single-language switcher (`en` vs `ar-EG`).
  - *Center Workspace:* Large natural prompt bar, 4 visual starter cards (*Build a Web App*, *Fix an Existing Repo*, *Build a POS / Store*, *Automate a Workflow*), 3-level autonomy slider (*Ask Me First* | *Balanced* | *Full Autopilot*), 4-step plain-language live stepper (*Planning* → *Building* → *Checking Quality* → *Ready to Preview*), and plain-language Error Doctor banner with 1-click auto-fix (`POST /api/doctor/fix`).
  - *Right Pane:* Collapsible live preview frame, 1-click Undo Step (`POST /api/undo`), and 1-click Publish / Ship (`POST /api/mission`).
- **Pro Inspector Mode (`Ctrl+Shift+I`):** Toggleable overlay exposing the full 12-Gate Scorecard, Z3 theorem seals, 76 MCP tool launcher, live SSE stream (`/api/ag-ui/stream`), 22 genomes, and 11 peer engines.
- **Guided 4-Step Onboarding Wizard (`/api/onboarding/*`):** Seamless setup modal covering Language/Theme selection, automated host tool discovery (`scan-tools`), account/model reachability checks (`check-accounts`, `test-model`), and 1-click completion.
- **Zero-Friction 15-Second Phone Pairing:** `POST /api/pair/create` generates cryptographic 6-digit PIN and inline SVG vector QR code. Automatically discovers LAN IP and Tailscale HTTPS URL for instant zero-warning pairing on mobile devices (`/mobile` PWA & `praxis-command.apk`).
- **Native Desktop Shell (Tauri v2):** Cross-platform desktop scaffold (`src/praxis_command/desktop/src-tauri/`) with sidecar daemon lifecycle management and Wayland/Hyprland DMABUF safety flags (`WEBKIT_DISABLE_DMABUF_RENDERER=1`).

## 4. Mathematical Seal of Verification
- **Invariant 1 (Deadlock Freedom):** Proven UNSAT across all cyclic transitions.
- **Invariant 2 (Financial Conservation):** Proven UNSAT on unbalanced double-entry transactions.
- **Invariant 3 (Sync Idempotency):** Proven UNSAT on duplicate operation replay.
