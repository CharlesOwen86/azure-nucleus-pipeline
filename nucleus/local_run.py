"""Run the Nucleus architecture on this PC with files instead of Azure."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from typing import Any

from nucleus.alerts import Alert, maybe_alert
from nucleus.ingest import ingest_onprem
from nucleus.pbi import measure_catalog
from nucleus.settings import Settings, load_settings
from nucleus.synapse import powerbi_dataset
from nucleus.transform import TransformResult, transform_bronze


@dataclass(frozen=True)
class LocalRun:
    load_date: str
    copied: tuple[str, ...]
    accepted: int
    rejected: int
    reject_rate: float
    gold_dir: str
    pbi: dict[str, list[dict[str, Any]]]
    alert: dict[str, Any] | None


def run(settings: Settings | None = None) -> LocalRun:
    cfg = settings or load_settings()
    ingested = ingest_onprem(cfg)
    transformed: TransformResult = transform_bronze(cfg)
    alert: Alert | None = maybe_alert(transformed.stats, cfg)
    pbi = powerbi_dataset(cfg)
    return LocalRun(
        load_date=cfg.load_date,
        copied=ingested.copied,
        accepted=transformed.stats.accepted,
        rejected=transformed.stats.rejected,
        reject_rate=round(transformed.stats.reject_rate, 4),
        gold_dir=str(transformed.gold_dir).replace("\\", "/"),
        pbi=pbi,
        alert=None if alert is None else asdict(alert),
    )


def main() -> None:
    result = run()
    payload = {
        "load_date": result.load_date,
        "copied": list(result.copied),
        "accepted": result.accepted,
        "rejected": result.rejected,
        "reject_rate": result.reject_rate,
        "gold_dir": result.gold_dir,
        "pbi": result.pbi,
        "measures": measure_catalog(),
        "alert": result.alert,
    }
    print(json.dumps(payload, indent=2))
    if result.alert is not None:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
