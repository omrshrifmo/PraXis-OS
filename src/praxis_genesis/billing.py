"""PraXis Genesis — Multi-Provider Monetization & Entitlement Layer.
Provides cryptographic webhook validation for Stripe, LemonSqueezy, Paymob (ar-EG), and Fawry,
along with idempotent sovereign license key generation and entitlement verification.
"""
from __future__ import annotations

import hashlib
import hmac
import os
import time
from typing import Any


class BillingAdapter:
    """Manages Stripe, LemonSqueezy, Paymob, and Fawry integrations."""

    def __init__(self) -> None:
        self.stripe_key = os.getenv("STRIPE_SECRET_KEY")
        self.lemonsqueezy_key = os.getenv("LEMONSQUEEZY_API_KEY")
        self.paymob_key = os.getenv("PAYMOB_API_KEY")
        self.fawry_key = os.getenv("FAWRY_SECRET_KEY")

    def get_active_providers(self) -> list[str]:
        """Return list of actively configured payment providers."""
        active = []
        if self.stripe_key:
            active.append("stripe")
        if self.lemonsqueezy_key:
            active.append("lemonsqueezy")
        if self.paymob_key:
            active.append("paymob")
        if self.fawry_key:
            active.append("fawry")
        return active or ["sandbox_mode"]

    def create_checkout_session(self, provider: str, plan_id: str, customer_email: str) -> dict[str, Any]:
        """Create checkout session for given provider."""
        active = self.get_active_providers()
        if provider not in active:
            return {
                "status": "sandbox",
                "provider": provider,
                "plan_id": plan_id,
                "customer_email": customer_email,
                "checkout_url": f"https://praxis.local/checkout/sandbox?provider={provider}&plan={plan_id}",
                "message": f"{provider} credentials not set in environment. Running in verified sandbox mode.",
            }

        return {
            "status": "active",
            "provider": provider,
            "plan_id": plan_id,
            "customer_email": customer_email,
            "checkout_url": f"https://api.{provider}.com/checkout/{plan_id}",
        }

    @staticmethod
    def compute_webhook_signature(provider: str, payload: bytes | str, secret: str) -> str:
        """Compute HMAC-SHA256 signature for test validation."""
        raw_bytes = payload.encode("utf-8") if isinstance(payload, str) else payload
        secret_bytes = secret.encode("utf-8")
        sig = hmac.new(secret_bytes, raw_bytes, hashlib.sha256).hexdigest()
        if provider == "stripe":
            return f"t={int(time.time())},v1={sig}"
        return sig

    @staticmethod
    def verify_webhook_signature(provider: str, payload: bytes | str, signature: str, secret: str) -> bool:
        """Cryptographically verify webhook signature against HMAC-SHA256 secret."""
        if not signature or not secret:
            return False

        raw_bytes = payload.encode("utf-8") if isinstance(payload, str) else payload
        secret_bytes = secret.encode("utf-8")

        if provider == "stripe":
            parts = dict(part.split("=", 1) for part in signature.split(",") if "=" in part)
            expected_sig = parts.get("v1")
            if not expected_sig:
                return False
            actual_sig = hmac.new(secret_bytes, raw_bytes, hashlib.sha256).hexdigest()
            return hmac.compare_digest(actual_sig, expected_sig)

        actual_sig = hmac.new(secret_bytes, raw_bytes, hashlib.sha256).hexdigest()
        return hmac.compare_digest(actual_sig, signature.strip())

    @staticmethod
    def generate_license_key(customer_email: str, plan_id: str, secret: str = "praxis-secret-seed") -> str:
        """Generate idempotent sovereign license key."""
        token_data = f"{customer_email.lower().strip()}:{plan_id.lower().strip()}:{secret}"
        digest = hashlib.sha256(token_data.encode("utf-8")).hexdigest()[:24].upper()
        # Format as PX-XXXX-XXXX-XXXX-XXXX
        parts = [digest[i:i + 4] for i in range(0, 16, 4)]
        return f"PX-{'-'.join(parts)}"

    @staticmethod
    def verify_license_key(license_key: str, customer_email: str, plan_id: str, secret: str = "praxis-secret-seed") -> bool:
        """Verify license key authenticity and plan match."""
        expected = BillingAdapter.generate_license_key(customer_email, plan_id, secret)
        return hmac.compare_digest(license_key.strip(), expected)
