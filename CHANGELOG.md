# Changelog

All notable changes to the PraXis OS Civilization project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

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
