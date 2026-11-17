"""PraXis Mind — ML Oracle (Telemetry Forecaster & Anomaly Detection)."""
from __future__ import annotations
import math
import time
from typing import Any


class MLOracle:
    """Zero-overhead machine learning forecasting and anomaly detection."""

    def __init__(self) -> None:
        pass

    def detect_anomalies(self, data_points: list[dict[str, Any]], key: str = "duration_ms") -> list[dict[str, Any]]:
        """Identify statistical outliers in telemetry using Z-score."""
        if not data_points:
            return []

        values = [float(p.get(key, 0)) for p in data_points if key in p]
        if len(values) < 3:
            return []

        mean = sum(values) / len(values)
        variance = sum((x - mean) ** 2 for x in values) / len(values)
        std_dev = math.sqrt(variance) if variance > 0 else 1.0

        anomalies = []
        for p in data_points:
            val = float(p.get(key, 0))
            z_score = abs(val - mean) / std_dev
            if z_score > 2.5:  # Outlier threshold
                anomalies.append({
                    "point": p,
                    "value": val,
                    "z_score": round(z_score, 2),
                    "mean": round(mean, 2),
                })
        return anomalies

    def forecast_memory_usage(self, history: list[float], steps: int = 5) -> list[float]:
        """Simple autoregressive linear trend projection."""
        if not history:
            return [16.0] * steps

        n = len(history)
        if n == 1:
            return [history[0]] * steps

        # Linear regression slope: y = mx + c
        xs = list(range(n))
        ys = history
        x_mean = sum(xs) / n
        y_mean = sum(ys) / n

        num = sum((x - x_mean) * (y - y_mean) for x, y in zip(xs, ys))
        den = sum((x - x_mean) ** 2 for x in xs) or 1.0
        m = num / den
        c = y_mean - m * x_mean

        forecast = []
        for i in range(n, n + steps):
            proj = m * i + c
            forecast.append(max(8.0, min(64.0, round(proj, 2))))
        return forecast
