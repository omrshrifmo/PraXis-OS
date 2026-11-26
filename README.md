# PraXis OS v5.3.0

> **Intelligence, made real.** From intent to living software.  
> **License:** Proprietary (Copyright (c) 2026 PraXis OS, Omar Sherif. All Rights Reserved.)

## Architecture Overview

- **Core Kernel (`praxis-os`):** 60-table SQLite WAL spine, 76 native MCP tools (`praxis-os --mcp-stdio`), XDG-compliant paths.
- **Mind (`praxis-mind`):** Hybrid FTS5 + ONNX memory vault, Bifrost 4-Tier LLM router, Z3 & OR-Tools solvers.
- **Forge (`praxis-forge`):** 12 capability adapter slots, dual browser routing (`headless-browser` & `human-takeover-browser`), Zig/APE/WASM/Tauri builders.
- **Command Cockpit (`praxis-command`):** Localhost-first (`127.0.0.1:8420`) HTTP/WS server with 23 React views, Focus Mode, and Tauri v2 desktop + Android APK.
- **Sentinel (`praxis-sentinel`):** 12-Gate Proof-of-Done verification, Gitleaks, CycloneDX SBOM & SLSA-3 provenance.

## 12-Gate Proof-of-Done

- **Gate 1: Specification** — Verify MISSION.yaml, SPEC.md, UX_CONTRACT.md, memory-bank
- **Gate 2: Architecture** — AST decoupling score >= 94/100, 0 circular dependency cycles
- **Gate 3: Code Quality** — Ruff clean, strict type annotations, docstring coverage
- **Gate 4: Z3 Formal Verification** — Z3 SMT solver proving deadlock freedom, conservation, idempotency
- **Gate 5: Chaos Simulation** — 10-worker concurrent load burst, malformed input chaos, peak RAM <= 64MB
- **Gate 6: Browser/UI Verification** — 9 HTML apps WCAG 2.1 AA, 20-100KB payload bound, RTL/LTR, BrandLinter
- **Gate 7: Performance** — Startup latency <= 100ms, VmRSS <= 64MB
- **Gate 8: Security/Supply-Chain** — gitleaks clean, zero wildcard dependencies in pyproject.toml
- **Gate 9: Release/Production** — Git tags, changelog, llms.txt, valid Android APK with classes.dex
- **Gate 10: Monetization Integrity** — HMAC webhook verification roundtrip for Stripe, Paymob, Fawry
- **Gate 11: Legal/Compliance** — Apache-2.0, GDPR & Egyptian PDPL Law 151/2020, SPDX headers
- **Gate 12: 60s Buyer Onboarding** — Full autonomous product synthesis and onboarding in < 60s

## Security Model

- Binds to `127.0.0.1:8420` by default (`PRAXIS_ALLOW_LAN=1` required for LAN binding).
- 256-bit `session.token` (`0600`) required via `Authorization: Bearer` or `X-Praxis-Token` on write/execute routes and `/ws/ag-ui`.
- Strict Origin allowlist, 10 MiB request body cap (`413`), read-only SQLite `SELECT`/`EXPLAIN QUERY PLAN` (`PRAGMA` rejected), and rate-limited pairing PINs (`429`).

## CLI Commands

`praxis-os build`, `praxis-os db`, `praxis-os desktop`, `praxis-os doctor`, `praxis-os formal-verify`, `praxis-os gates`, `praxis-os mcp-stdio`, `praxis-os self-test`, `praxis-os ship`, `praxis-os status`, `praxis-os swarm`

## License

Proprietary (Copyright (c) 2026 PraXis OS, Omar Sherif. All Rights Reserved.) — Copyright (c) 2026 PraXis OS, Omar Sherif. All Rights Reserved.
