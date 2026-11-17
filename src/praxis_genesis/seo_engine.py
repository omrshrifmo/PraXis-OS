"""PraXis Genesis — SEO, AEO, GEO & llms.txt Generation Engine."""
from __future__ import annotations
from pathlib import Path


class SEOEngine:
    """Generates sitemaps, JSON-LD metadata, and llms.txt discovery manifests."""

    @staticmethod
    def generate_llms_txt() -> str:
        return """# PraXis OS
> Intelligence, made real. The Autonomous Software Civilization.

## Mission
From intent to living software. PraXis OS turns human intent into production software autonomously with zero manual human friction.

## Core Capabilities
- Autonomous Multi-Agent Swarm Orchestration (22 Genomes, 10 Peer Engines)
- Zero-Idle Background Overhead (≤ 64 MB RAM per worker)
- 12-Gate Proof-of-Done Verification (SMT formal verifier, chaos testing, WCAG AA, GDPR)
- 76 Native MCP Tools over stdio JSON-RPC 2.0
- Hybrid Local & Cloud Intelligence (Bifrost 4-Tier Router)

## Interfaces
- Desktop: PraXis Command Linux Application (:8420)
- Mobile: PraXis Command Android PWA / APK
- Documentation: https://github.com/omrshrifmo/PraXis-OS
"""

    @staticmethod
    def generate_json_ld() -> str:
        return """{
  "@context": "https://schema.org",
  "@type": "SoftwareApplication",
  "name": "PraXis OS",
  "applicationCategory": "DeveloperApplication",
  "operatingSystem": "Linux, POSIX, Android",
  "offers": {
    "@type": "Offer",
    "price": "0",
    "priceCurrency": "USD"
  },
  "description": "The Autonomous Software Civilization — From intent to living software."
}"""
