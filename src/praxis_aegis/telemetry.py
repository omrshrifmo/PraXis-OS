"""PraXis Aegis — OpenTelemetry Span Telemetry Interface."""
from __future__ import annotations

from praxis_os.otel_ring import OTelRingBuffer, get_otel_snapshot, record_otel_span

__all__ = ["OTelRingBuffer", "get_otel_snapshot", "record_otel_span"]
