"""Entry point: generate -> ETL into star schema -> quality gate -> analytics.

    python run_warehouse.py

Writes the warehouse DB to data/, a metrics summary to output/ and
examples/, and one sample query result (enrollment trends) as CSV.
Standard library only.
"""
import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from warehouse.generate_data import generate
from warehouse.etl import build_warehouse
from warehouse.quality import run_quality_checks
from warehouse.analytics import run_queries, headline_metrics

BASE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(BASE, "data", "raw")
DB = os.path.join(BASE, "data", "enrollment_warehouse.db")
SCHEMA = os.path.join(BASE, "schema.sql")
QUERIES = os.path.join(BASE, "queries")
OUT = os.path.join(BASE, "output")
EXAMPLES = os.path.join(BASE, "examples")


def main():
    counts_raw = generate(RAW)
    print(f"[1/4] Generated synthetic extract: {counts_raw}")

    counts_wh = build_warehouse(RAW, DB, SCHEMA)
    print(f"[2/4] Star schema loaded: {counts_wh}")

    quality = run_quality_checks(DB)
    print(f"[3/4] Quality checks passed: {quality['passed']} "
          f"({quality['fact_rows']} fact rows, failures: {quality['failures']})")
    if not quality["passed"]:
        raise SystemExit("Quality gate failed — aborting before analytics.")

    results = run_queries(DB, QUERIES)
    metrics = headline_metrics(DB)
    metrics["quality"] = quality
    metrics["query_row_counts"] = {k: len(v["rows"]) for k, v in results.items()}

    os.makedirs(OUT, exist_ok=True)
    os.makedirs(EXAMPLES, exist_ok=True)
    for dest in (os.path.join(OUT, "metrics.json"),
                 os.path.join(EXAMPLES, "sample_metrics.json")):
        with open(dest, "w", encoding="utf-8") as fh:
            json.dump(metrics, fh, indent=2)

    trends = results["enrollment_trends"]
    for dest in (os.path.join(OUT, "enrollment_trends.csv"),
                 os.path.join(EXAMPLES, "sample_enrollment_trends.csv")):
        with open(dest, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(trends["columns"])
            w.writerows(trends["rows"])

    print(f"[4/4] Analytics complete: {metrics['enrollments']} enrollments, "
          f"{metrics['students']} students, avg grade {metrics['avg_grade_points']}, "
          f"busiest term {metrics['busiest_term']}")
    print(json.dumps(metrics, indent=2))
    return metrics


if __name__ == "__main__":
    main()
