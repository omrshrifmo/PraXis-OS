"""PraXis Sentinel — 12-Gate Proof-of-Done Engine, Z3 Verifier, Brand Linter."""
from .gates import ProofOfDone, GateResult, GATE_DEFINITIONS
from .z3_verifier import verify_no_deadlocks, verify_ledger_conservation, verify_sync_idempotency
from .brand_linter import lint_text

__all__ = [
    "ProofOfDone", "GateResult", "GATE_DEFINITIONS",
    "verify_no_deadlocks", "verify_ledger_conservation", "verify_sync_idempotency",
    "lint_text",
]
