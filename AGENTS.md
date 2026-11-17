# AGENTS.md — PraXis OS Master Constitution
> **Tagline:** Intelligence, made real.  
> **Core Promise:** From intent to living software.  
> **Category:** The Autonomous Software Civilization.  
> **Version:** 1.0.0  

---

## 0. ABSOLUTE AUTONOMOUS EXECUTION CONTRACT (ZERO HUMAN INTERRUPTION)
1. **Zero Manual Requests:** Never ask or instruct the human operator to run terminal commands, execute migrations, configure services, or manually inspect endpoints. Execute all setups, verifications, and repairs autonomously.
2. **Deterministic Sovereignty:** Make all architectural, implementation, dependency, and routing decisions autonomously using standard production defaults.
3. **Graceful Credential Degradation:** Auto-discover local environment variables (`GEMINI_API_KEY`, `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `GITHUB_TOKEN`, `STRIPE_SECRET_KEY`, etc.). When an optional external cloud key is absent, activate Tier 0 / Tier 1 / Tier 2 free or local providers without breaking the pipeline, and append the credential to `POST_BUILD_HUMAN_HANDOFF.md` strictly after completion.

---

## 1. BRAND ARCHITECTURE & SYSTEM TAXONOMY

| Sub-Brand Module | Binary / Service | Core Architectural Role |
| :--- | :--- | :--- |
| **PraXis** | Master Brand | The Autonomous Software Civilization ("From intent to living software.") |
| **PraXis OS** | `praxis-os` (`autonomy-kernel` alias) | 16-table SQLite WAL spine (`/cache/praxis/praxis_os.db`), 76 MCP tools, cross-OS APE runtime |
| **PraXis Mind** | `praxis-mind` | Reasoning & planning: Bifrost 4-Tier router, 12 WebChat council, ML Oracle, `<1ms` FTS5 vault |
| **PraXis Forge** | `praxis-forge` | Engineering & construction: 22 subagent genomes, 10 peer engines, Zig/APE/WASM/Tauri builders |
| **PraXis Sentinel** | `praxis-sentinel` | Assurance & security: 12-Gate Proof-of-Done, Z3 SMT prover, chaos load simulation, legal bots |
| **PraXis Aegis** | `praxis-aegis` (`praxis-aegis.service`) | 24/7 autonomous daemon, 5 lifecycle hooks, RTK token compression, 64MB cgroups, Colab bridge |
| **PraXis Genesis** | `praxis-genesis` | BMAD product discovery, market validator, Stripe/Paymob/Fawry monetization, SEO/AEO engine |
| **PraXis Command** | `praxis-command` (`127.0.0.1:8420`) | Linux Desktop app, Android Mobile PWA/APK, ntfy push cards, whisper.cpp voice bridge, 9 web apps |
| **PraXis Silicon** | `praxis-silicon` | Hardware-software co-design profiler, RISC-V simulator, CPU/RAM/energy substrate optimizer |

---

## 2. DESIGN SYSTEM & BRAND TOKENS

```css
:root {
  --praxis-void-black: #090A0F;
  --praxis-graphite: #121521;
  --praxis-electric-cyan: #00F0FF;
  --praxis-ion-blue: #3BA1E3;
  --praxis-plasma-violet: #8B5CF6;
  --praxis-quantum-green: #10B981;
  --praxis-solar-amber: #F59E0B;
  --praxis-crimson: #EF4444;
  --praxis-text-primary: #F0F4FF;
  --praxis-text-secondary: #8A93B2;
}
```

### Brand Voice Constraints
- **Banned English Hype Words (Auto-Blocked by Sentinel Linter):**  
  `magic`, `replace humans`, `fully hands-off`, `guaranteed`, `unlimited`, `unstoppable`, `sentient`, `godlike`.
- **Egyptian Arabic Copy Rule (`ar-EG`):**  
  Always use `شغلك`, `مشروعك`, or `شركتك`. Strictly block `بيزنسك`.

---

## 3. THE 76 NATIVE MCP TOOLS (stdio JSON-RPC 2.0)
Exposed via `praxis-os --mcp-stdio` and `autonomy-kernel --mcp-stdio` with **0 MB idle background RAM**:
- **Tools #1–#64 (Core Kernel Spectrum):**  
  `kernel_compile_mission`, `kernel_allocate_fleet`, `kernel_blast_radius`, `kernel_spec_studio`, `kernel_simulate`, `kernel_proof_of_done`, `kernel_arch_health`, `kernel_browser_proof`, `kernel_incident_learn`, `kernel_release_gate`, `kernel_walkthrough`, `kernel_formal_verify`, `kernel_doctor`, `kernel_ship`, `kernel_growth_audit`, `kernel_db_heal`, `kernel_cross_build`, `kernel_tournament`, `kernel_publish_release`, `kernel_self_test`, `kernel_supply_chain_audit`, `kernel_merge_fleet`, `kernel_evolve`, `kernel_budget_status`, `kernel_app_bridge`, `kernel_peer_agent`, `kernel_webchat_query`, `kernel_index_workspace`, `kernel_benchmark`, `kernel_memory_brief`, `kernel_blackboard`, `kernel_checkpoint`, `kernel_rollback`, `kernel_lock_unlock_files`, `kernel_backup_restore`, `kernel_seed_domains`, `kernel_tool_search`, `kernel_stitch_design`, `kernel_computer_use`, `kernel_sop_engine`, `kernel_cowork`, `kernel_data_connector`, `kernel_mod_router`, `kernel_context_graph`, `kernel_workspace_sync`, `kernel_sync_vault`, `kernel_sandbox_exec`, `kernel_motion_studio`, `kernel_orchestrate_dag`, `kernel_knowledge_base`, `kernel_prompt_compile`, `kernel_system_hardening`, `kernel_kb_studio`, `kernel_git_time_machine`, `kernel_hook_shield`, `kernel_chrome_extension_bridge`, `kernel_github_gitlab_ci`, `kernel_embedded_app_builder`, `kernel_skill_pack_exporter`, `kernel_telemetry_observability`, `kernel_plugin_manifest`, `kernel_time_travel_ui`, `kernel_acp_ide_bridge`, `kernel_grand_audit`.
- **Tools #65–#76 (PraXis Expansion Spectrum):**  
  `kernel_colab_offload`, `kernel_systemd_daemon`, `kernel_mobile_bridge`, `kernel_product_validator`, `kernel_ml_oracle`, `kernel_wasm_tauri_build`, `kernel_hyprland_ipc`, `kernel_ebpf_trace`, `kernel_a2a_federation`, `kernel_revenue_ops`, `kernel_chaos_monkey`, `kernel_self_rewrite`.

---

## 4. THE 22 SUBAGENT GENOMES
1. `architect-planner`
2. `decision-solver`
3. `free-ai-council-reviewer`
4. `frontend-implementer`
5. `goldfish-reviewer`
6. `gui-browser-operator`
7. `merge-arbiter`
8. `product-discovery-strategist`
9. `qa-fuzzer-security-worker`
10. `red-team-adversary`
11. `self-improvement-learner`
12. `systems-architect`
13. `systems-backend-worker`
14. `ui-frontend-worker`
15. `verification-redteam`
16. `embedded-app-crafter`
17. `product-market-analyst`
18. `monetization-billing-engineer`
19. `growth-seo-aeo-architect`
20. `devops-sre-watchdog`
21. `legal-compliance-auditor`
22. `customer-support-simulator`

---

## 5. THE 12-GATE PROOF-OF-DONE
- **Gate 1:** Specification (MISSION.yaml integrity & requirements closure)
- **Gate 2:** Architecture (Decoupling score ≥ 94/100, zero circular deps)
- **Gate 3:** Code Quality (Zero syntax errors, type annotations, strict linter)
- **Gate 4:** Z3 Formal Verification (Deadlock freedom, balance conservation)
- **Gate 5:** Chaos Simulation (10-worker concurrent load, peak RAM ≤ 64MB)
- **Gate 6:** Browser/UI (WCAG 2.1 AA, payload ≤ 100KB, 3 viewports, RTL/LTR)
- **Gate 7:** Performance (Startup < 3ms, memory footprint ≤ 64MB)
- **Gate 8:** Security & Supply Chain (Zero plaintext secrets, clean deps)
- **Gate 9:** Release & Artifacts (Clean git tag, semver, reproducible bundle)
- **Gate 10:** Monetization & Billing (Webhook validation, entitlement checks)
- **Gate 11:** Legal & Privacy (SPDX license, GDPR/Egyptian PDPL compliance)
- **Gate 12:** 60-Second Buyer Onboarding (Instant value demo in < 60 seconds)

---

## 6. THE 5 LIFECYCLE HOOKS
- **SessionStart:** Health check, database sync, service readiness verify.
- **UserPromptSubmit:** Intent classification, mod routing, token allocation.
- **PreToolUse:** RTK 60–90% CLI compression, `systemd-run --user` 64MB cgroups.
- **PostToolUse:** Execution telemetry logging, trajectory compaction.
- **Stop:** Sentinel 12-gate verification gatekeeper before final handoff.

---

## 7. BIFROST ROUTING FABRIC
- **Tier 0:** Zero-Token Local Non-LLM AI (ONNX, Z3 v5.3.3, OR-Tools, DuckDB, LightGBM, whisper.cpp)
- **Tier 1:** Local LLM on CachyOS (Ollama `qwen2.5-coder:1.5b` & `qwen2.5-coder:7b`)
- **Tier 2:** 10 Free Cloud APIs (Google AI Studio, Mistral, Groq, Cerebras, Cloudflare, OpenRouter, GitHub Models, NVIDIA NIM, SambaNova, Cohere)
- **Tier 3:** 12 Logged-In WebChats via Chrome CDP `:9222` (Gemini, Qwen, DeepSeek, GLM, Kimi, Mistral, ChatGPT, Claude, Perplexity, Poe, HuggingChat, AI Studio Web)
- **Tier 4:** Frontier Paid APIs (`gemini-4-carbon`, `gemini-4-hydrogen`, `claude-opus-4-7`, `gpt-5-codex`)

---
*PraXis OS is living software. Every action preserves system integrity, conserves compute, and verifies outcomes before completion.*
