# PraXis OS v2.2.0 — Architectural & Execution Walkthrough
> **Standard:** ISO/IEC 25010 & BMAD-METHOD Full Spec-to-Code Delivery  
> **Timestamp:** 2026-11-18 06:01:47 UTC  

## 1. Executive Summary
PraXis OS is the Autonomous Software Civilization: a fully self-contained, zero-bloat runtime
engineered to transform natural language intent into verified living software without human interruption.

## 2. Core Architecture Topology
```
                          ┌───────────────────────┐
                          │   PraXis Command      │  (:8420 HTTP / :8443 TLS)
                          │   Desktop & Mobile    │  (AG-UI SSE & A2A AgentCard)
                          └───────────┬───────────┘
                                      │
            ┌─────────────────────────┼─────────────────────────┐
            ▼                         ▼                         ▼
  ┌───────────────────┐     ┌───────────────────┐     ┌───────────────────┐
  │    PraXis Mind    │     │   PraXis Forge    │     │  PraXis Sentinel  │
  │ Bifrost 4-Tier    │     │ 22 Subagent       │     │ 12 Proof-of-Done  │
  │ FTS5 + ONNX Vault │     │ 16 Cartridges     │     │ Z3 SMT2 Prover    │
  └─────────┬─────────┘     └─────────┬─────────┘     └─────────┬─────────┘
            │                         │                         │
            └─────────────────────────┼─────────────────────────┘
                                      ▼
                          ┌───────────────────────┐
                          │     PraXis OS WAL     │  (16 Relational Tables)
                          │  /cache/praxis/*.db   │  (LowSpec <= 64MB RAM)
                          └───────────────────────┘
```

## 3. Subsystem Invariants & Guarantees
- **76 Native MCP Tools:** Full stdio JSON-RPC 2.0 interoperability with zero background RAM.
- **16 Domain Cartridges:** Typed YAML definitions for POS, ERP, CRM, Fintech, and Workflows.
- **Z3 Formal Prover:** SMT2 UNSAT mathematical validation on deadlocks, conservation, and idempotency.
- **LowSpec Substrate:** Strict <= 64MB RAM enforcement with automatic glibc heap trimming.
