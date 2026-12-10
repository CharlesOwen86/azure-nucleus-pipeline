"""Logic Apps + Azure Monitor stand-in: fail the run when reject rate is too high."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from nucleus.settings import Settings, load_settings
from nucleus.transform import TransformStats


@dataclass(frozen=True)
class Alert:
    severity: str
    title: str
    body: str
    to: str


def maybe_alert(stats: TransformStats, settings: Settings | None = None) -> Alert | None:
    cfg = settings or load_settings()
    if stats.reject_rate <= cfg.max_reject_rate:
        return None
    reasons = ", ".join(f"{name}={count}" for name, count in sorted(stats.reasons.items()))
    return Alert(
        severity="error",
        title="Harborline ADF / Databricks quality gate failed",
        body=(
            f"reject_rate={stats.reject_rate:.2%} exceeds max={cfg.max_reject_rate:.2%} "
            f"(accepted={stats.accepted}, rejected={stats.rejected}; {reasons})"
        ),
        to=cfg.alert_email,
    )


def alert_as_logic_app_payload(alert: Alert) -> dict[str, Any]:
    return {
        "subject": alert.title,
        "to": alert.to,
        "body": alert.body,
        "severity": alert.severity,
        "source": "azure-monitor-metric-alert",
    }
