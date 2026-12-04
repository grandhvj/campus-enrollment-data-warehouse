"""Tests for the enrollment warehouse: generation, ETL, quality, analytics.

Run:  python tests/test_warehouse.py   (exits non-zero on failure)
"""
import os
import sqlite3
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from warehouse.generate_data import generate
from warehouse.etl import build_warehouse
from warehouse.quality import run_quality_checks
from warehouse.analytics import run_queries, headline_metrics

BASE = os.path.join(os.path.dirname(__file__), "..")


def main():
    with tempfile.TemporaryDirectory() as tmp:
        raw = os.path.join(tmp, "raw")
        db = os.path.join(tmp, "wh.db")

        counts = generate(raw)
        assert counts["students"] > 1000, counts
        assert counts["courses"] > 100, counts
        assert counts["enrollments"] > 5000, counts

        wh = build_warehouse(raw, db, os.path.join(BASE, "schema.sql"))
        assert wh["dim_student"] == counts["students"]
        assert wh["dim_course"] == counts["courses"]
        assert wh["dim_term"] == 6
        assert wh["fact_enrollments"] == counts["enrollments"]

        report = run_quality_checks(db)
        assert report["passed"], report
        assert report["duplicate_enrollment_ids"] == 0
        assert report["orphan_student_keys"] == 0

        results = run_queries(db, os.path.join(BASE, "queries"))
        assert len(results["enrollment_trends"]["rows"]) == 6
        assert len(results["demand_by_department"]["rows"]) == 8
        retention = results["cohort_retention"]["rows"]
        assert len(retention) == 4  # only cohorts with an observable +2 term
        for _term, _size, _retained, pct in retention:
            assert 0 <= pct <= 100, pct
        fills = results["course_fill_rate"]["rows"]
        assert fills and all(0 < r[-1] <= 1.0 for r in fills), fills[:3]

        metrics = headline_metrics(db)
        assert metrics["enrollments"] == counts["enrollments"]
        assert 0 < metrics["completion_rate"] <= 1
        assert 2.0 < metrics["avg_grade_points"] < 3.8

        conn = sqlite3.connect(db)
        fk = conn.execute("PRAGMA foreign_key_check").fetchall()
        assert fk == [], fk
        conn.close()

    print("ALL TESTS PASSED")


if __name__ == "__main__":
    main()
