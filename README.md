# PraXis OS

<p align="center">
  <img src="assets/brand/praxis-logo.svg" alt="PraXis Logo" width="380" />
</p>

<p align="center">
  <strong>Intelligence, made real.</strong><br>
  <em>From intent to living software.</em><br>
  <strong>Category:</strong> The Autonomous Software Civilization &bull; <strong>Version:</strong> 1.0.0
</p>

<p align="center">
  <a href="#quick-start">Quick Start</a> &bull;
  <a href="#brand-architecture">Brand Architecture</a> &bull;
  <a href="#the-76-native-mcp-tools">76 MCP Tools</a> &bull;
  <a href="#12-gate-proof-of-done">12-Gate Proof-of-Done</a> &bull;
  <a href="#praxis-command">PraXis Command</a> &bull;
  <a href="#license">License</a>
</p>

---

## What is PraXis OS?

**PraXis OS** is an autonomous software civilization engine. It translates high-level human intent into verified, hardened, living software with zero manual friction. It runs locally with strict hardware efficiency (**≤ 64 MB RAM per worker**, zero idle background consumption) while coordinating swarms of specialized subagents, formal theorem provers, local AI models, and hybrid cloud compute.

---

## Quick Start

```bash
# 1. Clone & install in editable mode
git clone https://github.com/omrshrifmo/PraXis-OS.git ~/PraXis-OS
cd ~/PraXis-OS
pip install -e . --break-system-packages

# 2. Run the self-healing doctor
praxis-os doctor --fix

# 3. Launch PraXis Command (Web UI & Desktop)
systemctl --user start praxis-command.service
xdg-open http://127.0.0.1:8420/web/command_cockpit.html
```

---

## Brand Architecture

| Module | Binary | Architectural Role |
| :--- | :--- | :--- |
| **PraXis OS** | `praxis-os` | 16-table SQLite WAL spine (`praxis_os.db`), 76 MCP tools, cross-OS APE runtime |
| **PraXis Mind** | `praxis-mind` | Reasoning & planning: Bifrost 4-Tier router, 12 WebChat council, ML Oracle, `<1ms` FTS5 vault |
| **PraXis Forge** | `praxis-forge` | Engineering & construction: 22 subagent genomes, 10 peer engines, Zig/APE/WASM builders |
| **PraXis Sentinel** | `praxis-sentinel` | Assurance & security: 12-Gate Proof-of-Done, Z3 SMT prover, chaos load simulation, legal bots |
| **PraXis Aegis** | `praxis-aegis` | 24/7 autonomous daemon (`praxis-aegis.service`), 5 closed-loop lifecycle hooks, Colab offload |
| **PraXis Genesis** | `praxis-genesis` | BMAD product discovery, market validator, Stripe/Paymob/Fawry monetization, SEO engine |
| **PraXis Command** | `praxis-command` | Desktop app, Android mobile PWA/APK, ntfy push cards, whisper.cpp voice bridge, 9 web apps |
| **PraXis Silicon** | `praxis-silicon` | Hardware-software co-design profiler, RISC-V simulator, energy/RAM substrate optimizer |

---

## The 76 Native MCP Tools

Exposed via `praxis-os --mcp-stdio` (aliased to `autonomy-kernel --mcp-stdio`):

```text
#1-#64: Core Kernel Suite
kernel_compile_mission          kernel_allocate_fleet           kernel_blast_radius
kernel_spec_studio              kernel_simulate                 kernel_proof_of_done
kernel_arch_health              kernel_browser_proof            kernel_incident_learn
kernel_release_gate             kernel_walkthrough              kernel_formal_verify
kernel_doctor                   kernel_ship                     kernel_growth_audit
kernel_db_heal                  kernel_cross_build              kernel_tournament
kernel_publish_release          kernel_self_test                kernel_supply_chain_audit
kernel_merge_fleet              kernel_evolve                   kernel_budget_status
kernel_app_bridge               kernel_peer_agent               kernel_webchat_query
kernel_index_workspace          kernel_benchmark                kernel_memory_brief
kernel_blackboard               kernel_checkpoint               kernel_rollback
kernel_lock_unlock_files        kernel_backup_restore           kernel_seed_domains
kernel_tool_search              kernel_stitch_design            kernel_computer_use
kernel_sop_engine               kernel_cowork                   kernel_data_connector
kernel_mod_router               kernel_context_graph            kernel_workspace_sync
kernel_sync_vault               kernel_sandbox_exec             kernel_motion_studio
kernel_orchestrate_dag          kernel_knowledge_base           kernel_prompt_compile
kernel_system_hardening         kernel_kb_studio                kernel_git_time_machine
kernel_hook_shield              kernel_chrome_extension_bridge kernel_github_gitlab_ci
kernel_embedded_app_builder     kernel_skill_pack_exporter      kernel_telemetry_observability
kernel_plugin_manifest          kernel_time_travel_ui           kernel_acp_ide_bridge
kernel_grand_audit

#65-#76: PraXis Expansion Suite
kernel_colab_offload            kernel_systemd_daemon           kernel_mobile_bridge
kernel_product_validator        kernel_ml_oracle                kernel_wasm_tauri_build
kernel_hyprland_ipc             kernel_ebpf_trace               kernel_a2a_federation
kernel_revenue_ops              kernel_chaos_monkey             kernel_self_rewrite
```

---

## 12-Gate Proof-of-Done

PraXis will not release or certify software until all 12 Gates pass:

1. **Gate 1: Specification** &mdash; MISSION.yaml requirements closure.
2. **Gate 2: Architecture** &mdash; Decoupling score ≥ 94/100, zero circular cycles.
3. **Gate 3: Code Quality** &mdash; Zero critical lints, type annotations, strict standards.
4. **Gate 4: Z3 Formal Verification** &mdash; SMT deadlock-freedom & invariant proofs.
5. **Gate 5: Chaos Simulation** &mdash; 10-worker concurrency burst, peak RAM ≤ 64MB.
6. **Gate 6: Browser/UI** &mdash; WCAG 2.1 AA, payload ≤ 100KB, 3 viewports, RTL/LTR support.
7. **Gate 7: Performance** &mdash; Startup < 3ms, memory footprint ≤ 64MB.
8. **Gate 8: Security** &mdash; Zero leaked secrets, supply-chain vulnerability audit.
9. **Gate 9: Release** &mdash; Git checkpoint, atomic tag, semver validation.
10. **Gate 10: Monetization** &mdash; Webhook validation, entitlement integrity.
11. **Gate 11: Legal & Compliance** &mdash; SPDX license, GDPR / Egyptian PDPL clearance.
12. **Gate 12: 60s Onboarding** &mdash; Autonomous buyer test delivering value in < 60s.

---

## PraXis Command Suite

Access the 9 WCAG 2.1 AA single-file web applications hosted on `127.0.0.1:8420`:

- **Command Cockpit:** Intent commissioning, subagent swarm visualization, live gates.
- **Genesis Portal:** "The Last Software Company" manifesto & Autonomy Index.
- **Time Travel:** Git checkpoint and Btrfs snapshot visualizer.
- **Interactive App Builder:** Micro-app reactive playground.
- **KB & Prompt Studio:** FTS5 semantic knowledge vault and prompt compiler.
- **Motion Studio:** 60fps CSS/canvas programmatic animations.
- **Stitch Preview:** Multi-viewport UI/UX contract tester.
- **Data Sheet:** DuckDB & SQLite WAL live datagrid.
- **World Canvas:** Causal system model and dependency blackboard.

---

## Mobile Control (Android)

Connect your Android device via Tailscale:
- URL: `http://100.104.63.40:8420/web/command_cockpit.html`
- Install as a PWA directly from Chrome for offline-first control.
- Voice Commissioning: Record intent directly from your mobile browser.
- Interactive notifications: One-tap action buttons via `ntfy`.

---

## License

MIT &copy; 2026 PraXis OS Contributors &middot; Authored by OmrShrifMo
