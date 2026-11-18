# Active Context: PraXis OS

## Current Focus
Deep-execution upgrade to **PraXis OS v2.0.0 (100% Functional Parity)**:
- Eliminating all existence-check stubs and replacing them with live runtime algorithms.
- Upgrading `z3_verifier.py` to invoke the real `z3.Solver()` across all 3 theorems (`deadlock_freedom`, `ledger_conservation`, `sync_idempotency`).
- Upgrading all 12 Proof-of-Done gates in `gates.py` to live dynamic runtime verification.
- Integrating Zed ACP/MCP configurations and Antigravity 16-skill cap settings.
- Expanding Bifrost Router to all 10 free cloud API tiers and 12-platform WebChat dispatcher.
- Upgrading 5 lifecycle hooks, Tier 0 ML Oracle, 24 app bridges, and `/api/ag-ui/stream` SSE server.
- Implementing programmable swarm entrypoints (`swarm_orchestrator.py` & `unified_genius_swarm.py`).

## Environment
- Host: `OmrShrifMo-PC`, CachyOS Linux x86_64 (`7.3.1-1-cachyos`).
- Storage: `/home/omrshrifmo/PraXis-OS` primary repo, `/cache/praxis/` fast offload cache volume.
- Daemons: `praxis-command.service` (`:8420`) and `praxis-aegis.service` active under `systemd --user`.
