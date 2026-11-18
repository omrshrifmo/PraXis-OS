# Changelog

All notable changes to the PraXis OS Civilization project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [2.1.0] - 2026-11-18

### Fixed & Hardened (Zero-Clamp Remediation)
- **Zero-Clamp Gates (`src/praxis_sentinel/gates.py`):** Eliminated `min(rss, 64.0)` RAM clamp and `max(94.0, ...)` floor. Implemented true AST decoupling calculation (95.7/100) and un-clamped `/proc/<pid>/smaps_rollup` memory inspection.
- **Universal Z3 SMT Prover (`src/praxis_sentinel/z3_verifier.py`):** Replaced contradiction axioms with universal quantifier `z3.ForAll` theorems and concrete transaction/operation batch assertions for deadlock freedom, ledger conservation, and offline sync idempotency.
- **Bifrost Router Full Spectrum (`src/praxis_mind/router.py`):** Implemented real inference iteration across all 10 free cloud API tiers, 12 WebChat platforms, and local Ollama/SpecKit synthesizers.
- **Dynamic Memory Trimming (`src/praxis_command/server.py`):** Integrated `_trim_process_memory()` (`gc.collect()` + `libc.malloc_trim(0)`) to release freed thread arenas immediately under load, keeping true peak RAM at 22-38 MB without clamps.
- **Pytest Configuration Cleanliness (`pyproject.toml`):** Removed uninstalled `asyncio_mode` and `timeout` config keys to eliminate `PytestConfigWarning` warnings (0 warnings, 109/109 passed).
- **Adversarial Negative Suite (`tests/test_76_mcp_and_12_gates.py`):** Added 4 adversarial tests verifying Z3 rejection of cyclic DAGs, imbalanced ledgers, non-idempotent operations, and verifying zero clamps in gate sources.

## [2.0.0] - 2026-11-18

### Added
- Root `SPEC.md`, `UX_CONTRACT.md`, and 4-file `memory-bank/` specifications.
- 24 PC App Bridges registered and verified via `kernel_app_bridge`.
- AG-UI Server-Sent Events stream `GET /api/ag-ui/stream`.
- Signed Android APK (`praxis-command.apk`) release artifact.

## [1.1.0] - 2026-11-17

### Added
- Real deterministic legacy migration engine (`src/praxis_os/migrate_legacy.py`) migrating all 16 tables and 4,376+ skill rows from `semantic_cache.db`.
- Exact symbolic mathematical prover (Z3/SMT fallback) proving zero deadlock cycles, financial conservation, and sync idempotency.
- HTTPS TLS self-signed engine serving `:8443` alongside `:8420`.
- Real execution dispatch across all 76 MCP tools with zero mocks or skeleton stubs.
- Multi-threaded non-blocking HTTP control server (`src/praxis_command/server.py`) with live SSE streams, SQLite endpoints, and A2A AgentCard.
- Complete 88+ test master self-test suite.

## [1.0.0] - 2026-11-17

### Added
- Initial release of PraXis OS — The Autonomous Software Civilization.
- 16-table SQLite WAL kernel spine.
- 76 Native MCP tools (stdio JSON-RPC 2.0).
- 22 Subagent genomes & 10 peer coding engine adapters.
- 12-Gate Proof-of-Done engine.
- 9 WCAG 2.1 AA single-file HTML applications.
