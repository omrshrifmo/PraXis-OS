"""PraXis Sentinel — Brand Voice Linter (Gate #6 Enforcement)."""
from __future__ import annotations

import re
from typing import Any

BANNED_ENGLISH = [
    "magic",
    "replace humans",
    "fully hands-off",
    "guaranteed",
    "unlimited",
    "unstoppable",
    "sentient",
    "godlike",
]

BANNED_ENGLISH_PATTERNS = {
    "magic": r"\bmagic\b",
    "replace humans": r"\breplaces?\s+humans\b",
    "fully hands-off": r"\bfully\s+hands-?off\b",
    "guaranteed": r"\bguaranteed\b",
    "unlimited": r"\bunlimited\b",
    "unstoppable": r"\bunstoppable\b",
    "sentient": r"\bsentient\b",
    "godlike": r"\bgodlike\b",
}

BANNED_ARABIC = [
    "بيزنسك",
]

ALLOWED_ARABIC = ["شغلك", "مشروعك", "شركتك"]


def lint_text(text: str, lang: str = "en") -> list[dict[str, Any]]:
    """Scan copy for forbidden hype words or non-compliant dialects."""
    violations: list[dict[str, Any]] = []
    lines = text.split("\n")

    if lang == "en":
        for i, line in enumerate(lines, start=1):
            for banned, pattern in BANNED_ENGLISH_PATTERNS.items():
                if re.search(pattern, line, re.IGNORECASE):
                    violations.append({
                        "line": i,
                        "word": banned,
                        "type": "banned_english_hype",
                        "suggestion": "Express outcomes in architecture, metrics, or sovereign engineering terms.",
                    })
    elif lang in ("ar", "ar-EG"):
        for i, line in enumerate(lines, start=1):
            for banned in BANNED_ARABIC:
                if banned in line:
                    violations.append({
                        "line": i,
                        "word": banned,
                        "type": "banned_arabic_slang",
                        "suggestion": f"Replace with one of: {', '.join(ALLOWED_ARABIC)}",
                    })

    return violations
