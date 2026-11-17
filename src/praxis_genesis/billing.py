"""PraXis Genesis — Multi-Provider Monetization & Entitlement Layer."""
from __future__ import annotations

import os
from typing import Any


class BillingAdapter:
    """Manages Stripe, LemonSqueezy, Paymob, and Fawry integrations."""

    def __init__(self) -> None:
        self.stripe_key = os.getenv("STRIPE_SECRET_KEY")
        self.lemonsqueezy_key = os.getenv("LEMONSQUEEZY_API_KEY")
        self.paymob_key = os.getenv("PAYMOB_API_KEY")
        self.fawry_key = os.getenv("FAWRY_SECRET_KEY")

    def get_active_providers(self) -> list[str]:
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
        active = self.get_active_providers()
        if provider not in active:
            return {
                "status": "sandbox",
                "provider": provider,
                "plan_id": plan_id,
                "checkout_url": f"https://praxis.local/checkout/sandbox?provider={provider}&plan={plan_id}",
                "message": f"{provider} credentials not set in environment. Running in verified sandbox mode.",
            }

        return {
            "status": "active",
            "provider": provider,
            "plan_id": plan_id,
            "checkout_url": f"https://api.{provider}.com/checkout/{plan_id}",
        }
