"""PraXis OS — Lightweight Bounded OpenTelemetry Span Ring-Buffer (<1 MB RAM).

Shared kernel ring buffer used across praxis_os, praxis_aegis, and praxis_command
to capture typed OTel execution spans with strictly O(1) bounded memory.
"""
from __future__ import annotations

import time
import uuid
from collections import deque
from threading import Lock
from typing import Any


class OTelRingBuffer:
    """Thread-safe fixed-capacity ring buffer for OpenTelemetry-compatible spans."""

    def __init__(self, maxlen: int = 256) -> None:
        self._maxlen = max(16, int(maxlen))
        self._spans: deque[dict[str, Any]] = deque(maxlen=self._maxlen)
        self._lock = Lock()

    def record_span(
        self,
        subsystem: str,
        operation: str,
        duration_ms: float,
        status: str = "OK",
        attrs: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Append an execution span to the fixed-capacity ring buffer."""
        span = {
            "trace_id": uuid.uuid4().hex[:16],
            "span_id": uuid.uuid4().hex[:8],
            "subsystem": subsystem,
            "operation": operation,
            "duration_ms": round(float(duration_ms), 3),
            "status": status,
            "attrs": dict(attrs or {}),
            "timestamp": time.time(),
        }
        with self._lock:
            self._spans.append(span)
        return span

    def list_spans(self, limit: int = 50, subsystem: str | None = None) -> list[dict[str, Any]]:
        """Return newest spans first, optionally filtered by subsystem."""
        with self._lock:
            items = list(self._spans)
        if subsystem:
            items = [s for s in items if s.get("subsystem") == subsystem]
        return list(reversed(items))[: max(1, limit)]

    def stats(self) -> dict[str, Any]:
        """Return ring buffer occupancy and p95 latency."""
        with self._lock:
            items = list(self._spans)
        durs = sorted(float(s.get("duration_ms", 0.0)) for s in items)
        p95 = durs[int(len(durs) * 0.95)] if durs else 0.0
        return {
            "count": len(items),
            "capacity": self._maxlen,
            "p95_ms": round(p95, 3),
        }


_GLOBAL_OTEL_BUFFER = OTelRingBuffer(maxlen=256)


def record_otel_span(
    subsystem: str,
    operation: str,
    duration_ms: float,
    status: str = "OK",
    attrs: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Record a span onto the global bounded OTel ring buffer."""
    return _GLOBAL_OTEL_BUFFER.record_span(subsystem, operation, duration_ms, status=status, attrs=attrs)


def get_otel_snapshot(limit: int = 50, subsystem: str | None = None) -> dict[str, Any]:
    """Return recent OTel spans and summary stats."""
    return {
        "stats": _GLOBAL_OTEL_BUFFER.stats(),
        "spans": _GLOBAL_OTEL_BUFFER.list_spans(limit=limit, subsystem=subsystem),
    }
