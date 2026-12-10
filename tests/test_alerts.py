from __future__ import annotations

from nucleus.alerts import alert_as_logic_app_payload, maybe_alert
from nucleus.transform import TransformStats


def test_no_alert_when_reject_rate_ok(settings) -> None:
    stats = TransformStats(accepted=9, rejected=2, reasons={"bad_numeric": 2})
    assert maybe_alert(stats, settings) is None


def test_alert_payload_when_quality_fails(settings) -> None:
    stats = TransformStats(accepted=1, rejected=9, reasons={"bad_numeric": 9})
    alert = maybe_alert(stats, settings)
    assert alert is not None
    payload = alert_as_logic_app_payload(alert)
    assert payload["to"] == "ops@example.com"
    assert payload["source"] == "azure-monitor-metric-alert"
    assert "reject_rate" in payload["body"]
