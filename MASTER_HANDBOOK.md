# PraXis OS Master Handbook & Operator Guide
> **Version:** 2.2.0  
> **Sovereignty Level:** Autonomous Tier 4  

## Quick Reference Commands
```fish
praxis status              # Inspect kernel, memory, and daemon status
praxis gates               # Execute 12-Gate Proof-of-Done scorecard
praxis formal-verify       # Run Z3 mathematical invariant proofs
praxis build --preset odoo # Synthesize living software workspace
praxis ship                # Run 16-Stage Autonomous Release Pipeline
```

## REST & SSE API Surface
- `GET /api/status` — System health, process RSS, and mission counts
- `GET /api/ag-ui/stream` — Real-time Server-Sent Events telemetry
- `POST /api/mission` — Commission and synthesize living software product
- `GET /api/mission/<id>/download` — Export complete deployable software bundle
