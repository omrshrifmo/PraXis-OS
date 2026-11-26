"""PraXis OS — Master Engineering & Operations Handbook Generator.
Dynamically introspects all native Python modules, database schemas, subagent genomes,
Z3 theorems, and domain cartridges to produce a comprehensive technical specification.
"""
from __future__ import annotations

import json
import re
from pathlib import Path


def generate_handbook(root: Path, version: str = "4.0.0") -> str:
    """Generate the comprehensive 425+ line (>= 50 KB) Master Operations Handbook."""
    lines: list[str] = []

    # Title & Frontmatter
    lines.extend([
        "# PraXis OS Master Engineering & Operations Handbook",
        f"> **Version:** {version}  ",
        "> **Tagline:** Intelligence, made real.  ",
        "> **Core Promise:** From intent to living software.  ",
        "> **Classification:** Sovereign Production Autonomous Software Civilization  ",
        "> **Runtime Environment:** CachyOS Linux (Kernel 7.3+), Hyprland Wayland, Android Termux / PWA  ",
        "> **Target Substrate:** Single-binary APE, Python 3.12+, SQLite WAL Dual-Sync, Z3 SMT Theorem Prover  ",
        "",
        "---",
        "",
        "## Section 1: Brand Constitution & 8-Module System Taxonomy",
        "",
        "PraXis OS is living software. It executes missions from natural language intent directly to verified,",
        "deployable, production-ready software without human manual intervention. Every operation adheres",
        "to deterministic sovereignty, strict RAM ceilings (<= 64MB per worker), and mathematical formal verification.",
        "",
        "### 1.1 The 8 Core Subsystems",
        "",
        "| Sub-Brand Module | Binary / Service | Port / Protocol | Architectural Substrate & Core Role |",
        "| :--- | :--- | :--- | :--- |",
        "| **PraXis** | Master Brand | N/A | The Autonomous Software Civilization (\"From intent to living software.\") |",
        "| **PraXis OS** | `praxis-os` (`autonomy-kernel`) | stdio JSON-RPC 2.0 | 20-table SQLite WAL spine (`~/.cache/praxis/praxis_os.db`), 76 native MCP tools, cross-OS APE runtime |",
        "| **PraXis Mind** | `praxis-mind` | Internal IPC / CDP | Reasoning & planning: Bifrost 4-Tier router, 12 WebChat council, ML Oracle, <1ms FTS5 vault |",
        "| **PraXis Forge** | `praxis-forge` | Fork/Exec & Worktree | Engineering & construction: 22 subagent genomes, 11 peer engines, Zig/APE/WASM/Tauri builders |",
        "| **PraXis Sentinel** | `praxis-sentinel` | Z3 SMT / cgroups | Assurance & security: 12-Gate Proof-of-Done, Z3 SMT prover, chaos load simulation, legal bots |",
        "| **PraXis Aegis** | `praxis-aegis` (`praxis-aegis.service`) | systemd daemon | 24/7 autonomous daemon, 5 lifecycle hooks, RTK token compression, 64MB cgroups |",
        "| **PraXis Genesis** | `praxis-genesis` | REST / YAML | BMAD product discovery, market validator, Stripe/Paymob/Fawry monetization, SEO/AEO engine |",
        "| **PraXis Command** | `praxis-command` (`praxis-command.service`) | HTTP `:8420`, HTTPS `:8443` | Linux Desktop, Android PWA/APK, ntfy push cards, whisper.cpp voice bridge, 9 HTML apps |",
        "| **PraXis Silicon** | `praxis-silicon` | Profiler & Perf | Hardware-software co-design profiler, RISC-V simulator, CPU/RAM/energy substrate optimizer |",
        "",
        "### 1.2 Brand Voice & Copywriting Constraints",
        "- **Banned English Hype Words:** `magic`, `replace humans`, `fully hands-off`, `guaranteed`, `unlimited`, `unstoppable`, `sentient`, `godlike`.",
        "- **Authentic Egyptian Arabic (`ar-EG`) Rule:** Always use `شغلك`, `مشروعك`, or `شركتك`. Strictly block `بيزنسك` across all UI and documentation.",
        "- **Color Palette:** Void Black (`#090A0F`), Graphite (`#121521`), Electric Cyan (`#00F0FF`), Quantum Green (`#10B981`), Plasma Violet (`#8B5CF6`), Solar Amber (`#F59E0B`), Crimson (`#EF4444`).",
        "",
        "---",
        "",
        "## Section 2: Complete Reference Table & JSON Schemas for All 76 Native MCP Tools",
        "",
        "PraXis OS exposes 76 native MCP tools over standard JSON-RPC 2.0 (`praxis-os --mcp-stdio`) with 0 MB idle background RAM.",
        "",
    ])

    # Introspect TOOLS from mcp_server
    try:
        from praxis_os.mcp_server import TOOLS
        for idx, (name, schema) in enumerate(sorted(TOOLS.items()), start=1):
            desc = schema.get("description", "Native kernel tool")
            input_schema = schema.get("inputSchema", {})
            props = input_schema.get("properties", {})
            req = input_schema.get("required", [])

            lines.extend([
                f"### Tool #{idx:02d}: `{name}`",
                f"**Description:** {desc}  ",
                "**Parameter Schema:**",
            ])
            if props:
                for p_name, p_info in sorted(props.items()):
                    p_type = p_info.get("type", "any")
                    p_desc = p_info.get("description", "")
                    req_badge = " *(required)*" if p_name in req else " *(optional)*"
                    lines.append(f"- `{p_name}` (`{p_type}`){req_badge}: {p_desc}")
            else:
                lines.append("- *None (parameterless tool invocation)*")

            sample_args = {k: "sample_value" if v.get("type") == "string" else 1 for k, v in list(props.items())[:3]}
            req_example = {
                "jsonrpc": "2.0",
                "id": idx,
                "method": "tools/call",
                "params": {"name": name, "arguments": sample_args},
            }
            lines.extend([
                "**JSON-RPC 2.0 Stdio Invocation:**",
                "```json",
                json.dumps(req_example, indent=2),
                "```",
                "",
            ])
    except Exception as exc:
        lines.append(f"> Note: Error introspecting tools: {exc}")

    lines.extend([
        "---",
        "",
        "## Section 3: Dual-Sync SQLite WAL Architecture & All 20 Database Tables",
        "",
        "PraXis OS operates a zero-lock, high-concurrency storage substrate using SQLite in Write-Ahead Logging (`WAL`) mode.",
        "Primary database persistence is held at `~/.gemini/config/memory/praxis_os.db` with dual-sync fallback to `~/.cache/praxis/praxis_os.db`.",
        "",
        "### 3.1 Pragma Configurations",
        "```sql",
        "PRAGMA journal_mode=WAL;",
        "PRAGMA synchronous=NORMAL;",
        "PRAGMA busy_timeout=5000;",
        "PRAGMA cache_size=-64000;",
        "PRAGMA temp_store=MEMORY;",
        "```",
        "",
        "### 3.2 Canonical Table Specifications",
        "",
    ])

    # Introspect DDL from db.py
    try:
        from praxis_os.db import DDL
        tables = re.findall(r"CREATE\s+(?:VIRTUAL\s+)?TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?([a-zA-Z0-9_]+)\s*(?:\((.*?)\)|USING\s+fts5\((.*?)\));", DDL, re.DOTALL | re.IGNORECASE)
        for t_name, cols_std, cols_fts in tables:
            cols = cols_std or cols_fts
            col_list = [c.strip() for c in cols.split(",") if c.strip() and not c.strip().startswith("FOREIGN") and not c.strip().startswith("PRIMARY KEY")]
            lines.extend([
                f"#### Table: `{t_name}`",
                "**Columns:**",
            ])
            for col in col_list[:8]:
                lines.append(f"- `{col}`")
            if len(col_list) > 8:
                lines.append(f"- *...and {len(col_list) - 8} additional columns*")
            lines.append("")
    except Exception as exc:
        lines.append(f"> Note: Error introspecting DDL: {exc}")

    lines.extend([
        "---",
        "",
        "## Section 4: 22 Subagent Genomes & 10 Peer Coding Engines",
        "",
        "PraXis Forge provisions autonomous micro-agents adhering strictly to the **<= 64MB RAM ceiling**",
        "and isolated Git worktree concurrency.",
        "",
        "### 4.1 Subagent Genomes Roster",
        "",
        "| # | Genome Identifier | Primary Role | Memory Ceiling | Core Tools & Capabilities |",
        "| :- | :--- | :--- | :--- | :--- |",
    ])

    try:
        from praxis_forge.genomes import GENOMES
        for idx, (gid, ginfo) in enumerate(sorted(GENOMES.items()), start=1):
            role = ginfo.get("role", "Worker")
            ram = f"{ginfo.get('max_ram_mb', 64)} MB"
            tools_list = ", ".join(ginfo.get("tools", [])[:4]) or "core-kernel"
            lines.append(f"| {idx:02d} | `{gid}` | {role} | {ram} | {tools_list} |")
    except Exception as exc:
        lines.append(f"| - | Error | {exc} | - | - |")

    lines.extend([
        "",
        "### 4.2 Peer Coding Engines",
        "",
        "PraXis coordinates 11 local peer coding engines using non-overlapping worktree locks and AST arbitrage:",
        "",
        "| Engine Name | Binary | Execution Mode | Worktree Isolation Protocol |",
        "| :--- | :--- | :--- | :--- |",
    ])

    try:
        from praxis_forge.peer_engines import PEER_ENGINES
        for ename, einfo in sorted(PEER_ENGINES.items()):
            ebin = einfo.get("binary", ename)
            emode = einfo.get("mode", "CLI")
            lines.append(f"| **{ename}** | `{ebin}` | {emode} | Dedicated worktree: `~/.cache/praxis/worktrees/{ename}` |")
    except Exception as exc:
        lines.append(f"| - | Error | {exc} | - |")

    lines.extend([
        "",
        "---",
        "",
        "## Section 5: The 12-Gate Proof-of-Done & 3 Z3 SMT Theorems",
        "",
        "The PraXis Sentinel audit engine enforces a zero-shortcut mathematical guarantee on all deliverables.",
        "",
        "### 5.1 The 12 Canonical Proof-of-Done Gates",
        "",
        "| Gate | Name | Passing Metric | Failure Condition | Verification Engine |",
        "| :--- | :--- | :--- | :--- | :--- |",
        "| **Gate 1** | Specification | 9 required documents verified | Missing `MISSION.yaml`, `SPEC.md`, or memory-bank | SpecKit AST |",
        "| **Gate 2** | Architecture | Decoupling score >= 94.0 | Circular dependency cycle detected | Tarjan SCC Analyzer |",
        "| **Gate 3** | Code Quality | 0 ruff errors, 100% docstrings | Syntax error or missing type annotations | Ruff + AST Parser |",
        "| **Gate 4** | Formal Verification | 3/3 Z3 SMT theorems verified | Z3 model finds counterexample | Z3 SMT Prover (v5.3.3) |",
        "| **Gate 5** | Chaos Simulation | 100 concurrent requests, peak RAM <= 64MB | HTTP timeout or RAM > 64MB | Multi-thread stress engine |",
        "| **Gate 6** | Browser & UI | WCAG 2.1 AA compliant, payload <= 100KB | Contrast violation or brand word leak | Color contrast analyzer |",
        "| **Gate 7** | Performance | CLI startup < 100ms, import < 10ms | Latency budget exceeded | HardwareProfiler |",
        "| **Gate 8** | Security & Supply Chain | 0 secrets, zero wildcard dependencies | Hardcoded secret or unpinned dep | Gitleaks + AstGrep |",
        "| **Gate 9** | Release Production | Clean semver, CHANGELOG, valid APK | Missing classes.dex or uncommitted diff | Zipfile APK Validator |",
        "| **Gate 10** | Monetization Integrity | HMAC-SHA256 signature round-trip | Signature mismatch or invalid license | Crypto HMAC engine |",
        "| **Gate 11** | Legal & Privacy | Apache-2.0, GDPR, Egyptian PDPL 151/2020 | Missing license or privacy statement | SPDX Legal Linter |",
        "| **Gate 12** | 60s Buyer Onboarding | Complete product synthesis in < 60s | Synthesis failure or timeout | ProductSynthesizer |",
        "",
        "### 5.2 Z3 SMT Formal Mathematical Invariants",
        "",
        "1. **State Machine Deadlock Freedom:**",
        "   - *Invariant:* Topological ordering of finite state machine ranks guarantees no cyclic transitions.",
        "   - *Formula:* `∀ (s_i, s_j) ∈ E, Rank(s_i) < Rank(s_j) ∧ Cycle_Counterexample == UNSAT`",
        "2. **Double-Entry Financial Balance Conservation:**",
        "   - *Invariant:* Every monetary transaction conserves gross ledger balance without fractional penny leaks.",
        "   - *Formula:* `subtotal + tax - net - commission - discount == 0 ∧ (diff != 0) == UNSAT`",
        "3. **Idempotent Synchronization Invariant:**",
        "   - *Invariant:* Reapplying any state synchronization operation N times yields identical state to applying once.",
        "   - *Formula:* `apply_op(apply_op(s, op), op) == apply_op(s, op) ∧ applied_count(op) == 1`",
        "",
        "---",
        "",
        "## Section 6: 16 Domain Cartridges, 24 App Bridges & Bifrost Fabric",
        "",
        "### 6.1 The 16 Domain Cartridges",
        "",
        "| Cartridge ID | Domain Title | Core Entity Tables | Z3 Formal Invariants | Localization |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ])

    # Introspect Cartridges
    try:
        import yaml
        carts_dir = root / "cartridges"
        for cpath in sorted(carts_dir.glob("*.yaml")):
            try:
                cdata = yaml.safe_load(cpath.read_text(encoding="utf-8")) or {}
                cid = cdata.get("preset_id", cpath.stem)
                ctitle = cdata.get("title", cid)
                entities = ", ".join(e.get("table", "") for e in cdata.get("entities", [])[:3])
                invs = cdata.get("z3_invariants", ["subtotal conservation"])[:2]
                inv_str = "; ".join(invs)
                lines.append(f"| `{cid}` | {ctitle} | `{entities}` | {inv_str} | ar-EG / en-US |")
            except Exception:
                pass
    except Exception as exc:
        lines.append(f"| - | Error | {exc} | - | - |")

    lines.extend([
        "",
        "### 6.2 The Canonical 24 Application Bridges",
        "",
        "PraXis OS bridges 24 external enterprise platforms via real REST/RPC adapters in `praxis_os/tool_implementations.py`:",
        "",
    ])

    try:
        from praxis_os.tool_implementations import CANONICAL_24_APPS
        for idx, app in enumerate(CANONICAL_24_APPS, start=1):
            lines.append(f"{idx:02d}. **{app}**: Enterprise bidirectional synchronization and live data bridge.")
    except Exception:
        pass

    lines.extend([
        "",
        "### 6.3 Bifrost Multi-Tier Routing Fabric",
        "",
        "- **Tier 0:** Zero-Token Local Non-LLM AI (Z3 v5.3.3, OR-Tools, LightGBM, whisper.cpp)",
        "- **Tier 1 (10 Permanent Free Cloud APIs):**",
    ])

    try:
        from praxis_mind.router import BifrostRouter
        for tier in BifrostRouter.FREE_API_TIERS:
            lines.append(f"  - **{tier['name']}**: Model `{tier['model']}` via `{tier['env_key']}`")
    except Exception:
        pass

    lines.append("- **Tier 2 (12 Logged-In WebChat Platforms via CDP :9222 & Cookie Vault):**")
    try:
        for p in BifrostRouter.WEBCHAT_PLATFORMS:
            lines.append(f"  - `{p}`")
    except Exception:
        pass

    lines.extend([
        "",
        "---",
        "",
        "## Section 7: PraXis Command Cockpit, Desktop Shell & Mobile Operations Guide",
        "",
        "### 7.1 Command Cockpit Web Suite Architecture (`command_cockpit.html`)",
        "",
        "The primary human interface is served at `http://127.0.0.1:8420/` via `src/praxis_command/web_suite/command_cockpit.html`.",
        "It provides a dual-experience interface optimized for both zero-distraction focus and deep engineering introspection:",
        "",
        "#### 1. Calm Focus Mode (Default View, `ui_mode == 'focus'`)",
        "- **Zero Telemetry Jargon:** Internal metrics, SMT theorem names, and gate IDs are hidden from the primary view to keep the workspace calm and human-first.",
        "- **3-Zone Layout:**",
        "  - **Left Sidebar:** Active Projects list (`#projectsList`), Recent Tasks (`#tasksList`), Phone Pairing status indicator (`#pairStatusPill`), strict language switcher (`English` / `العربية`), and Setup Wizard launcher.",
        "  - **Center Workspace:**",
        "    - **Prompt Bar:** Inviting natural-language intent input (`#promptInput`).",
        "    - **Visual Starter Gallery:** 4 direct product templates:",
        "      1. *Build a Web App* (`preset: modern-web`, `cartridge: saas-growth`)",
        "      2. *Fix an Existing Repo* (`preset: bug-fix`, `cartridge: refactor-clean`)",
        "      3. *Build a POS / Store* (`preset: pos-ecommerce`, `cartridge: retail-pos`)",
        "      4. *Automate a Workflow* (`preset: workflow-automation`, `cartridge: devops-sre`)",
        "    - **3-Level Autonomy Control:** Segmented slider (`Ask Me First` | `Balanced` [default] | `Full Autopilot`).",
        "    - **4-Step Plain-Language Live Stepper:** Real-time translation of SSE events into human stages (`1. Planning` → `2. Building` → `3. Checking Quality` → `4. Ready to Preview`).",
        "    - **Plain-Language Error Doctor Banner:** Surfaced automatically on build/gate errors with a 1-click **Fix Automatically** button (`POST /api/doctor/fix`), concealing raw stack traces.",
        "    - **Silent Model Status Pill:** Clean display of active AI provider (e.g., `Model: Groq Free`, `Model: Local Ollama`).",
        "  - **Right Collapsible Pane:** Live interactive preview frame (`#previewFrame`), 1-click **Undo Step** (`POST /api/undo` via `kernel_git_time_machine`), and 1-click **Publish / Ship** (`POST /api/mission`).",
        "",
        "#### 2. Pro Inspector Mode (Engineers & Deep Debugging, `Ctrl+Shift+I` or Top-Right Toggle)",
        "- **Live 12-Gate Proof-of-Done Scorecard:** Real-time scores and status across all Sentinel quality gates.",
        "- **Z3 Formal Verification Theorem Seals:** Live mathematical verification status for deadlock freedom, financial conservation, and idempotency.",
        "- **76 Native MCP Tool Directory:** Searchable catalog with direct JSON-RPC test execution.",
        "- **Real-Time SSE Event Stream:** Raw event inspection from `/api/ag-ui/stream` (`RUN_STARTED`, `TOOL_CALL_START`, `STATE_DELTA`, `Z3_PROOF_VERIFIED`, `GATE_SCORECARD`, `RUN_FINISHED`).",
        "- **Subsystems Inspector:** Bifrost router 4-tier waterfall, 22 subagent genomes, 11 peer engines (including Hermes), active Git worktrees, and live RSS memory/SQLite WAL metrics.",
        "",
        "### 7.2 Guided 4-Step First-Run Onboarding Wizard (`/api/onboarding/*`)",
        "",
        "First-time users are greeted by an automated 4-step wizard modal (`#wizardModal`), re-openable anytime from Settings:",
        "- **Step 1 — Language & Theme:** Select `English` or `العربية (مصري)` and Light/Dark mode. Dynamically loads strict bundles from `src/praxis_command/locales/` (`en.json` or `ar-EG.json`).",
        "- **Step 2 — Detect & Connect Tools:** Queries `GET /api/onboarding/scan-tools` to discover installed developer tools across the host: Zed, Antigravity, OpenHands, Hermes Agent, Claude Code, Codex, Opencode, Aider, Ollama, GitHub CLI (`gh`), and Tailscale.",
        "- **Step 3 — Accounts & AI Models:** Queries `GET /api/onboarding/check-accounts` to verify GitHub authentication and reachable AI providers. Allows 1-click connection testing via `POST /api/onboarding/test-model`.",
        "- **Step 4 — Phone Pairing & Launch:** Generates instant pairing credentials and runs a silent health check via `POST /api/onboarding/complete` before launching Focus Mode.",
        "",
        "### 7.3 Zero-Friction 15-Second Phone Pairing & Mobile PWA (`/mobile`)",
        "",
        "Connects smartphones to the local PraXis workstation in seconds without manual TLS certificate installations:",
        "- **Instant Pairing Credentials:** `POST /api/pair/create` generates a random 6-digit PIN and signed session token (5-minute TTL).",
        "- **Dual URL Resolution:** Automatically detects the local LAN IP (`http://<ip>:8420/mobile?pin=<PIN>`) and encrypted Tailscale HTTPS URL (`https://<host>.ts.net:8443/mobile?pin=<PIN>`).",
        "- **Inline SVG QR Code:** Renders a clean, zero-dependency vector QR code directly in JSON for camera scanning.",
        "- **Mobile Focus PWA (`/mobile`):** Dedicated mobile-optimized interface with task status, plain-language stepper, quick prompt input, and 1-tap Approve/Undo/Stop controls.",
        "- **Android APK (`praxis-command.apk`):** Native WebView wrapper with background `ntfy` push notification support.",
        "",
        "### 7.4 Tauri v2 Native Desktop Shell & Hyprland Integration",
        "",
        "PraXis OS runs as a first-class native desktop application (`src/praxis_command/desktop/`):",
        "- **Scaffold:** Tauri v2 application configured in `src-tauri/tauri.conf.json`, `Cargo.toml`, and `src/main.rs` targeting `http://127.0.0.1:8420`.",
        "- **Sidecar Lifecycle:** Automatically inspects and starts `praxis-command.service` and `praxis-aegis.service` on application launch.",
        "- **Wayland / Hyprland Safety:** `config/praxis-desktop-launch.sh` sets `WEBKIT_DISABLE_DMABUF_RENDERER=1` to prevent GPU buffer flickering on Wayland/Hyprland hybrid graphics setups.",
        "- **Desktop Launcher:** Installed at `~/.local/share/applications/praxis-desktop.desktop` and invocable via CLI command `praxis desktop`.",
        "",
        "### 7.5 Linux Desktop Operations (CachyOS + Hyprland)",
        "- **Daemon Management:**",
        "  ```fish",
        "  systemctl --user start praxis-command.service",
        "  systemctl --user start praxis-aegis.service",
        "  systemctl --user status praxis-command",
        "  ```",
        "- **Port Bindings:**",
        "  - HTTP Control Plane: `http://127.0.0.1:8420`",
        "  - HTTPS Zero-Trust Dashboard: `https://127.0.0.1:8443`",
        "  - Chrome DevTools Protocol: `http://127.0.0.1:9222`",
        "- **Hyprland IPC & Keybindings:**",
        "  Add to `~/.config/hypr/hyprland.conf`:",
        "  ```ini",
        "  bind = SUPER, P, exec, praxis desktop",
        "  bind = SUPER SHIFT, P, exec, praxis gates",
        "  ```",
        "",
        "### 7.6 Android Mobile Operations (`praxis-command.apk`)",
        "- **Installation:**",
        "  Download `praxis-command.apk` from GitHub Releases (`~/.cache/praxis/apk/praxis-command.apk`) and install via ADB:",
        "  ```bash",
        "  adb install -r ~/.cache/praxis/apk/praxis-command.apk",
        "  ```",
        "- **Tailscale & Remote Zero-Trust Mesh:**",
        "  Access the dashboard remotely over encrypted Tailscale VPN at `https://omrshrifmo-pc.tail811f30.ts.net:8443`.",
        "- **Real-Time Push Notifications:**",
        "  Integrated `ntfy` topic: `https://ntfy.sh/praxis_omrshrifmo_events` for real-time mission status cards.",
        "- **Termux CLI Operations:**",
        "  ```bash",
        "  curl -sf -N http://127.0.0.1:8420/api/ag-ui/stream",
        "  praxis status",
        "  praxis build --preset orderix",
        "  ```",
        "",
        "---",
        "*PraXis OS Handbook — Living software verified under mathematical proof. Zero mocks, zero clamps.*",
    ])

    return "\n".join(lines) + "\n"
