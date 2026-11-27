# PraXis OS v5.4.2 — The Autonomous Software Civilization

> **Intelligence, made real.** From intent to living software.  
> **Version:** `v5.4.2` | **License:** Proprietary (Copyright (c) 2026 PraXis OS, Omar Sherif. All Rights Reserved.)

---

## 1. What PraXis OS Is & Proprietary License Notice

PraXis OS (`v5.4.2`) is a sovereign, localhost-first autonomous software engineering platform that turns plain-language product intent into verified, runnable software, desktop applications, mobile bundles, and audited release artifacts.

Instead of acting as a single chat box, PraXis OS orchestrates a complete engineering civilization on your own machine: persistent SQLite WAL + FTS5 memory, mathematical verification via Z3 SMT, combinatorial scheduling via OR-Tools, a 4-tier LLM routing fabric (`BifrostRouter`), 12 external capability adapter slots, and a calm React + Tauri v2 desktop cockpit paired with an Android companion bundle.

**Proprietary License Notice:**  
PraXis OS is distributed under a **Proprietary License (All Rights Reserved)** — see [`LICENSE`](LICENSE). Copyright (c) 2026 PraXis OS, Omar Sherif. Unauthorized copying, redistribution, or commercial resale outside explicit written license terms is prohibited. Privacy and data handling comply with GDPR and Egyptian Personal Data Protection Law (PDPL) Law 151/2020 (see [`PRIVACY_POLICY.md`](PRIVACY_POLICY.md), [`TERMS_OF_SERVICE.md`](TERMS_OF_SERVICE.md), and [`SECURITY.md`](SECURITY.md)).

---

## 2. Core Philosophy

1. **Zero-Slop Craft:** Every claim, status badge, and verification gate must execute against real code, real tests, and real runtime state—never hardcoded placeholders or silent exception-swallowing stubs.
2. **Never Reinvent the Wheel:** Orchestrate best-in-class external compilers (`rustc`, `zig`, `pnpm`, `gradle`), formal solvers (`z3-solver`, `ortools`), local ML engines (`lightgbm`, `fastembed`, `duckdb`), and external coding/cloud/browser tools instead of bundling fragile re-implementations.
3. **Tier-0 Math, OR & ML First:** Before spending a single cloud LLM token, PraXis OS resolves routing, dependency graphs, deadlock proofs, and memory retrieval locally using deterministic solvers and FTS5/ONNX indexing.
4. **Universal External Tool Swarm:** 12 capability slots (`config/adapters/slot_01`–`slot_12`) let the kernel discover, install (with explicit operator approval), and dispatch external IDEs, linters, security scanners, and dual browsers (`headless-browser` & `human-takeover-browser`).
5. **Continuous Self-Improvement:** Every build trajectory, gate failure, and operator decision is recorded into the local SQLite WAL spine so future runs avoid past regressions and preserve architectural health (`>= 94/100` AST decoupling, `0` circular dependencies).

---

## 3. System Architecture

### The 8 Modules

| Module | Package | Responsibility |
| :--- | :--- | :--- |
| **PraXis OS (Kernel)** | `src/praxis_os/` | 39-table SQLite WAL/FTS5 spine, 76 MCP tools (`praxis-os --mcp-stdio`), XDG paths, CLI, and release pipeline (`praxis ship`). |
| **PraXis Mind** | `src/praxis_mind/` | Hybrid FTS5 + ONNX memory vault, `BifrostRouter` (Tier 0–4), and deterministic reasoning & prompt compilation. |
| **PraXis Forge** | `src/praxis_forge/` | 12-slot Universal Tool Registry, `factory_runner`, `spec_kit`, dual browser routing, and Zig/APE/WASM/Tauri builders. |
| **PraXis Sentinel** | `src/praxis_sentinel/` | 12-Gate Proof-of-Done engine, Z3 SMT theorem prover (including cartridge FSM verification), Gitleaks, CycloneDX 1.5 SBOM, and SLSA-3 provenance. |
| **PraXis Aegis** | `src/praxis_aegis/` | 24/7 autonomous background daemon (`praxis-aegis.service`), 5 lifecycle hooks, 64 MiB RSS budget enforcement, and telemetry compaction. |
| **PraXis Genesis** | `src/praxis_genesis/` | Product discovery, domain cartridge synthesis (`cartridges/*.yaml`), HMAC webhook billing (`Stripe`, `Paymob`, `Fawry`), and SEO/AEO checks. |
| **PraXis Command** | `src/praxis_command/` | Localhost-first (`127.0.0.1:8420`) HTTP/REST + AG-UI WebSocket server, 256-bit `session.token` auth, React cockpit, and Android companion. |
| **PraXis Silicon** | `src/praxis_silicon/` | Hardware-software co-design profiler, CPU/RAM/energy substrate telemetry, and Apple/ARM/x86 target metrics. |

### Tauri v2 Desktop + PyInstaller Sidecar

- **Desktop Shell (`src-tauri/`):** Native Tauri v2 binary (`praxis-desktop`) embedding the compiled React frontend (`frontend/dist/`) with `--features custom-protocol`.
- **Bundled Sidecar (`sidecar_main.py`):** PyInstaller-compiled `praxis-sidecar` manages the local `127.0.0.1:8420` Command server and Aegis daemon lifecycle automatically when launching the desktop app.

### 39-Table SQLite WAL + FTS5 Spine

- **Exact Schema:** **39** user-facing tables (**39** transactional WAL tables + **0** FTS5 full-text virtual tables; SQLite's internal FTS5 shadow tables `*_data`, `*_idx`, `*_content`, `*_docsize`, `*_config` are excluded from the logical count).
- **XDG Storage (`src/praxis_os/paths.py`):** All runtime databases, caches, workspaces, and session tokens live under `$XDG_CACHE_HOME/praxis` (`~/.cache/praxis`) and `$XDG_CONFIG_HOME/praxis`, keeping the repository working tree spotless.

### Dual Autonomous Browsers

- **Headless Browser (`headless-browser`, Slot 08):** Fast, deterministic headless Chromium/Lightpanda automation for CI verification, DOM extraction, and automated screenshots.
- **Human-Takeover Browser (`human-takeover-browser`, Slot 04):** Interactive Chrome CDP (`:9222`) session where the operator can sign in, solve 2FA/CAPTCHAs directly, and hand control back to the agent cleanly.

---

## 4. Normal Human / Beginner Guide

You do not need to be a systems engineer to use PraXis OS. Follow this path from installation to your first working product.

### Installing on Linux, Windows, macOS & Android

- **Linux / macOS / Windows (Desktop App):** Download the latest `v5.4.2` Tauri v2 installer or AppImage/DMG/MSI from GitHub Releases, or launch locally via `praxis-desktop`. The bundled sidecar starts the local engine automatically on `127.0.0.1:8420`.
- **Python / CLI Install:**
  ```bash
  pip install -e ".[solver]"
  praxis-os doctor
  ```
- **Android Companion APK:** Download `praxis-command.apk` from Releases (or `/download/praxis-command.apk` when paired) to monitor builds, approve installs, and answer clarifying questions from your phone.

### 4-Step First-Run Onboarding

1. **Launch PraXis OS:** Open `praxis-desktop` (or visit `http://127.0.0.1:8420`). The first-run Onboarding Wizard checks local health and initializes your XDG workspace.
2. **Describe What You Want:** Type your goal in plain English or Egyptian Arabic (`شغلك` / `مشروعك`), or pick one of the Quick Starter cartridges (e.g., `Orderix`, `FloCafe`, `Awanon`).
3. **Review the Live Narrative:** PraXis OS translates technical execution into clear human progress cards.
4. **Preview & Ship:** Inspect the generated product in **My Products**, test it, and export or ship when all 12 Proof-of-Done gates pass.

### Using the 4-Item Focus Mode

By default, new users land in **Focus Mode**—a calm, distraction-free sidebar with only 4 essential destinations:
1. **My Products** (`my-products`) — View, launch, and manage the software you have built.
2. **Build** (`factory-floor`) — Commission new builds, watch live progress, and trigger 1-click actions.
3. **Activity & Questions** (`aegis`) — See background daemon status and answer any clarifying questions the agent raises.
4. **Settings** (`settings`) — Switch themes (`Onyx Dark`, `Slate Obsidian`, `HC Terminal`, `Daylight Light`), language (`EN` / `ar-EG` RTL), or toggle **Pro Mode**.

Need everything? Click **All Workspaces (`⌘K` / `Ctrl+K`)** at the bottom of the Focus rail to jump to any of the 23 workspaces in one click.

### Reading "Completed / Happening Now / Up Next"

On the Build & Product screens, the **Narrative Status Card** summarizes execution in plain language:
- **Completed:** Verified milestones already saved to your workspace.
- **Happening Now:** The active step currently running (with live elapsed timing).
- **Up Next:** The next queued milestone or any approval waiting on you.

### Answering Clarifying Questions, 1-Click Undo & Ship

- **Clarifying Questions:** When requirements are ambiguous, PraXis OS pauses gracefully and posts a plain-language question in **Activity & Questions** instead of guessing wrong.
- **1-Click Undo / Rollback:** Every workspace mutation creates a checkpoint in the SQLite WAL + Git time machine so you can roll back cleanly if you change direction.
- **1-Click Ship:** When you are ready, click **Ship** (or run `praxis-os ship`) to run all 12 Sentinel gates, refresh docs/SBOM/provenance, and package your release.

---

## 5. Pro / Advanced User Guide

### Enabling Pro Mode & `Ctrl+K` Command Palette

Toggle **Pro Mode** in the top header or **Settings** (or press `Ctrl+K` / `⌘K`) to unlock the full engineering cockpit across all **23** lazy-loaded views:

`MyProductsHomeView`, `CompaniesBrandsView`, `ProductWorkspaceView`, `ProjectsTableView`, `MissionFormView`, `ProjectDetailView`, `ArchitectureCanvasView`, `VisualStudioView`, `HardwareStudioView`, `KnowledgeStudioView`, `WorkflowsGanttView`, `AgentSwarmView`, `ToolHubView`, `BifrostRouterView`, `IntegrationsHubView`, `MindComputeView`, `GenesisStudioView`, `AegisOpsView`, `RemoteFleetView`, `GatesVerificationView`, `SettingsView`, `OnboardingWizard`, `MobileCompanionView`

### 76 Native MCP Tools (`praxis-os --mcp-stdio`)

Expose all 76 kernel tools over stdio JSON-RPC 2.0 with **0 MB idle background RAM** for any MCP-compatible IDE or agent client:

| Spectrum | Range | Key Tools |
| :--- | :--- | :--- |
| **Core Mission & Spec** | `#1–#16` | `kernel_compile_mission`, `kernel_allocate_fleet`, `kernel_blast_radius`, `kernel_spec_studio`, `kernel_simulate`, `kernel_proof_of_done`, `kernel_arch_health`, `kernel_doctor`, `kernel_ship` |
| **Forge & Swarm** | `#17–#32` | `kernel_cross_build`, `kernel_tournament`, `kernel_publish_release`, `kernel_self_test`, `kernel_supply_chain_audit`, `kernel_merge_fleet`, `kernel_evolve`, `kernel_budget_status`, `kernel_peer_agent`, `kernel_webchat_query` |
| **Memory & Context** | `#33–#48` | `kernel_index_workspace`, `kernel_benchmark`, `kernel_memory_brief`, `kernel_blackboard`, `kernel_checkpoint`, `kernel_rollback`, `kernel_lock_unlock_files`, `kernel_backup_restore`, `kernel_tool_search`, `kernel_context_graph`, `kernel_sync_vault` |
| **Orchestration & Studio** | `#49–#64` | `kernel_orchestrate_dag`, `kernel_knowledge_base`, `kernel_prompt_compile`, `kernel_system_hardening`, `kernel_kb_studio`, `kernel_git_time_machine`, `kernel_hook_shield`, `kernel_telemetry_observability`, `kernel_acp_ide_bridge`, `kernel_grand_audit` |
| **Expansion Spectrum** | `#65–#76` | `kernel_colab_offload`, `kernel_systemd_daemon`, `kernel_mobile_bridge`, `kernel_product_validator`, `kernel_ml_oracle`, `kernel_wasm_tauri_build`, `kernel_hyprland_ipc`, `kernel_ebpf_trace`, `kernel_a2a_federation`, `kernel_revenue_ops`, `kernel_chaos_monkey`, `kernel_self_rewrite` |

### 12 Proof-of-Done Gates & Z3 SMT Verification

Run `PYTHONPATH=src python3 -m praxis_os.cli gates` to execute all 12 un-clamped runtime gates:

| Gate | Name | Verification Scope |
| :--- | :--- | :--- |
| **Gate 1** | Specification | Verify MISSION.yaml, SPEC.md, UX_CONTRACT.md, memory-bank |
| **Gate 2** | Architecture | AST decoupling score >= 94/100, 0 circular dependency cycles |
| **Gate 3** | Code Quality | Ruff clean, strict type annotations, docstring coverage |
| **Gate 4** | Z3 Formal Verification | Z3 SMT solver proving deadlock freedom, conservation, idempotency |
| **Gate 5** | Chaos Simulation | 10-worker concurrent load burst, malformed input chaos, peak RAM <= 64MB |
| **Gate 6** | Browser/UI Verification | React frontend dist, WCAG 2.1 AA, RTL/LTR, i18n parity, Vitest |
| **Gate 7** | Performance | Startup latency <= 100ms, VmRSS <= 64MB |
| **Gate 8** | Security/Supply-Chain | gitleaks clean, zero wildcard dependencies in pyproject.toml |
| **Gate 9** | Release/Production | Git tags, changelog, llms.txt, valid Android APK with classes.dex |
| **Gate 10** | Monetization Integrity | HMAC webhook verification roundtrip for Stripe, Paymob, Fawry |
| **Gate 11** | Legal/Compliance | Proprietary License (All Rights Reserved), GDPR & Egyptian PDPL Law 151/2020 |
| **Gate 12** | 60s Buyer Onboarding | Full autonomous product synthesis and onboarding in < 60s |

### 12 External Tool Slots & 1-Click Installer

Adapters are defined declaratively in `config/adapters/slot_*.yaml` and managed by `UniversalToolRegistry`:
- **Slot 01 Ides**
- **Slot 02 Ai Agents**
- **Slot 03 Vcs Cicd**
- **Slot 04 Terminal Shell**
- **Slot 05 Languages Embedded**
- **Slot 06 Packages Sandboxes**
- **Slot 07 Build Frontend**
- **Slot 08 Testing Qa**
- **Slot 09 Databases Data**
- **Slot 10 Devops Cloud**
- **Slot 11 Security Quality**
- **Slot 12 Docs Design**

Write/install routes (`POST /api/v4/tools/{id}/install`) enforce strict registry allowlist validation, require explicit approval (`approved: true`), and log every action to `portfolio_audit_log`.

### `BifrostRouter` Tiers (Tier 0–4)

- **Tier 0:** Zero-token local deterministic engines (Z3 SMT, OR-Tools, DuckDB, LightGBM, fastembed, whisper.cpp).
- **Tier 1:** Local Ollama models (`qwen2.5-coder:1.5b`, `qwen2.5-coder:7b`).
- **Tier 2:** Free-tier cloud APIs (Google AI Studio, Mistral, Groq, Cerebras, Cloudflare, OpenRouter, GitHub Models, NVIDIA NIM, SambaNova, Cohere).
- **Tier 3:** Authenticated WebChat browser sessions via Chrome CDP `:9222` (real DOM adapters only—unavailable sessions return `UNAVAILABLE` honestly).
- **Tier 4:** Frontier paid APIs when configured via local environment variables.

### Headless CLI & Daemon Operations

Available CLI entry points: `praxis-os build`, `praxis-os db`, `praxis-os desktop`, `praxis-os doctor`, `praxis-os formal-verify`, `praxis-os gates`, `praxis-os mcp-stdio`, `praxis-os self-test`, `praxis-os ship`, `praxis-os status`, `praxis-os swarm`

```bash
# Run full 12-Gate Proof-of-Done audit
PYTHONPATH=src python3 -m praxis_os.cli gates

# Run headless MCP stdio server
praxis-os --mcp-stdio

# Run full release & artifact pipeline
PYTHONPATH=src python3 -m praxis_os.cli ship
```

---

## 6. Security, Self-Hosting & Mobile Pairing

PraXis Command is **localhost-first and fail-closed by default**:

1. **Localhost-Only Binding (`127.0.0.1:8420`):** The server binds strictly to `127.0.0.1` unless `PRAXIS_ALLOW_LAN=1` is explicitly exported.
2. **256-Bit `session.token` (`0600`):** Auto-generated in `$XDG_CACHE_HOME/praxis/session.token` with `0600` file permissions. All write/execute routes, mission archive downloads (`/api/mission/*/download`), `/api/auth/session`, and WebSocket `/ws/ag-ui` require `Authorization: Bearer <token>`, `X-Praxis-Token`, or an authenticated `HttpOnly; SameSite=Strict` session cookie.
3. **Origin & Payload Hardening:** Strict Origin allowlist (`localhost`, `127.0.0.1`, `tauri://localhost`), 10 MiB request body limit (`HTTP 413`), and read-only SQLite URI (`?mode=ro`) rejecting `PRAGMA` and multi-statement SQL (`400`).
4. **Mobile Pairing & Tailscale HTTPS:** Generate a single-use 6-digit pairing PIN via `/api/pair/start`, verify on `/api/pair/verify` (enforces a **5-attempt `HTTP 429` lockout** and single-use PIN invalidation), and optionally expose over **Tailscale Serve/Funnel HTTPS** for remote Android/mobile access.

---

## 7. Troubleshooting & FAQ

- **Why do write API calls return `HTTP 401 Unauthorized`?**  
  You must include `Authorization: Bearer $(cat ~/.cache/praxis/session.token)` (or authenticate via `/api/pair/verify`). Read-only `GET /api/health` and `GET /api/status` remain accessible locally.
- **Why does `/api/voice/commission` return `HTTP 501`?**  
  Voice commissioning requires an installed local `whisper` / `whisper.cpp` binary and real audio input. PraXis OS never fakes transcription with placeholder strings.
- **What if `z3-solver` is not installed?**  
  `Z3Verifier` degrades gracefully and returns `{"verified": False, "reason": "z3-solver not installed"}` instead of crashing on import; install extras via `pip install -e ".[solver]"` to enable Gate 4 proofs.
- **Why did Gate 5 (Chaos) report `Command server not reachable on 127.0.0.1:8420`?**  
  Start the Command server (`python3 -m praxis_command.server` or `praxis-desktop`) before running `praxis-os gates`.
- **How do I switch between Focus Mode and all 23 workspaces?**  
  Use the **All Workspaces (`⌘K`)** button at the bottom of the sidebar, press `Ctrl+K`, or toggle **Pro Mode** in Settings.
- **Where are runtime databases, logs, and session tokens stored?**  
  All mutable runtime state is stored outside the repository under `$XDG_CACHE_HOME/praxis` (default `~/.cache/praxis`), keeping `git status` clean during builds and tests.
- **How do I enable LAN / mobile access safely?**  
  Keep `127.0.0.1` as the default bind address on untrusted networks. When pairing a phone on a trusted LAN or Tailscale tailnet, start with `PRAXIS_ALLOW_LAN=1`, pair via `/api/pair/start` + 6-digit PIN (protected by 5-attempt `HTTP 429` lockout), and prefer Tailscale HTTPS.
- **How do I rebuild the native Tauri v2 desktop app and PyInstaller sidecar?**  
  Run the sidecar and Tauri release build scripts from the repository root:
  ```bash
  python3 scripts/build_sidecar.py
  cd src-tauri && cargo build --release --features custom-protocol
  ```
- **How do I add a new external tool or capability adapter?**  
  Add an entry to the appropriate `config/adapters/slot_XX_*.yaml` file with its health-check command and install spec. `UniversalToolRegistry` discovers it automatically and enforces operator approval before installation.
- **How do I verify my installation before shipping?**  
  Run the full local verification suite:
  ```bash
  ruff check src/ tests/
  gitleaks detect --no-git --config .gitleaks.toml --source . --no-banner
  PYTHONPATH=src pytest -q -k "not live_server"
  pnpm --dir frontend lint:i18n && pnpm --dir frontend test && pnpm --dir frontend build
  PYTHONPATH=src python3 -m praxis_os.cli gates
  ```

### Quick Reference: Key Environment Variables

| Variable | Default | Purpose |
| :--- | :--- | :--- |
| `PRAXIS_HOST` | `127.0.0.1` | Bind address for Command HTTP/WS server |
| `PRAXIS_PORT` | `8420` | HTTP/WebSocket port for Command Cockpit |
| `PRAXIS_ALLOW_LAN` | `0` | Set to `1` to permit `0.0.0.0` LAN binding with `session.token` |
| `PRAXIS_CACHE_DIR` | `~/.cache/praxis` | Override XDG cache root for SQLite DB, workspaces, and tokens |
| `PRAXIS_APK_PATH` | `~/.cache/praxis/apk/praxis-command.apk` | Path to compiled Android companion APK checked by Gate 9 |
| `PRAXIS_CONFIG_DIR` | `~/.config/praxis` | Override XDG config root for persistent user settings |
| `PRAXIS_LOG_LEVEL` | `INFO` | Daemon and Command server structured logging verbosity |

### Release Verification Checklist

1. `ruff check src/ tests/` passes with zero lint errors.
2. `gitleaks detect --no-git --config .gitleaks.toml --source . --no-banner` reports zero leaks.
3. `PYTHONPATH=src pytest -q -k "not live_server"` passes the full test suite.
4. `PYTHONPATH=src python3 -m praxis_os.cli gates` passes 12/12 Proof-of-Done gates at `1.00`.

---

*PraXis OS v5.4.2 — Built for deterministic, verified software engineering.*
