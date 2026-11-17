"""PraXis Sentinel — 12-Gate Proof-of-Done Engine, Z3 Verifier, Brand Linter."""
from .brand_linter import lint_text
from .gates import GATE_DEFINITIONS, GateResult, ProofOfDone
from .z3_verifier import verify_ledger_conservation, verify_no_deadlocks, verify_sync_idempotency

__all__ = [
    "ProofOfDone", "GateResult", "GATE_DEFINITIONS",
    "verify_no_deadlocks", "verify_ledger_conservation", "verify_sync_idempotency",
    "lint_text",
]
