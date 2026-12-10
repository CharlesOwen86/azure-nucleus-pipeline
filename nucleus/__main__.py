from __future__ import annotations

import argparse
import json
import sys

from nucleus.ingest import ingest_onprem
from nucleus.local_run import run
from nucleus.scan import format_report, scan_tree
from nucleus.settings import load_settings
from nucleus.synapse import powerbi_dataset
from nucleus.transform import transform_bronze


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m nucleus")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("ingest", help="Copy on-prem CSVs into bronze")
    sub.add_parser("transform", help="Clean bronze into silver/gold")
    sub.add_parser("query", help="Run Synapse-shaped gold aggregates")
    sub.add_parser("run", help="Ingest + transform + query")
    sub.add_parser("scan", help="Secret scan this tree")
    args = parser.parse_args(argv)
    settings = load_settings()

    if args.command == "ingest":
        result = ingest_onprem(settings)
        print(json.dumps({"load_date": result.load_date, "copied": list(result.copied)}))
        return 0
    if args.command == "transform":
        result = transform_bronze(settings)
        print(
            json.dumps(
                {
                    "accepted": result.stats.accepted,
                    "rejected": result.stats.rejected,
                    "reject_rate": round(result.stats.reject_rate, 4),
                    "reasons": result.stats.reasons,
                    "gold_dir": str(result.gold_dir).replace("\\", "/"),
                }
            )
        )
        return 0
    if args.command == "query":
        print(json.dumps(powerbi_dataset(settings), indent=2))
        return 0
    if args.command == "run":
        payload = run(settings)
        print(
            json.dumps(
                {
                    "load_date": payload.load_date,
                    "copied": list(payload.copied),
                    "accepted": payload.accepted,
                    "rejected": payload.rejected,
                    "reject_rate": payload.reject_rate,
                    "gold_dir": payload.gold_dir,
                    "pbi": payload.pbi,
                    "alert": payload.alert,
                },
                indent=2,
            )
        )
        return 2 if payload.alert is not None else 0
    if args.command == "scan":
        report = scan_tree(settings.root)
        print(format_report(report))
        return 0 if report.ok else 1
    return 2


if __name__ == "__main__":
    sys.exit(main())
