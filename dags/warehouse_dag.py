"""Airflow-style DAG for the enrollment warehouse (illustrative schedule).

In production this DAG would run once per term after add/drop closes:
generate/ingest the term extract -> build the star schema -> quality gate
-> publish analytics. The task functions are the same callables used by
run_warehouse.py, so the DAG and the CLI can never drift apart.
"""
from datetime import datetime

try:
    from airflow import DAG
    from airflow.operators.python import PythonOperator
except ImportError:  # Airflow is optional locally; the CLI path always works.
    DAG = None

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from warehouse.generate_data import generate          # noqa: E402
from warehouse.etl import build_warehouse             # noqa: E402
from warehouse.quality import run_quality_checks      # noqa: E402

BASE = os.path.join(os.path.dirname(__file__), "..")
RAW = os.path.join(BASE, "data", "raw")
DB = os.path.join(BASE, "data", "enrollment_warehouse.db")
SCHEMA = os.path.join(BASE, "schema.sql")


def _quality_gate(**_):
    report = run_quality_checks(DB)
    if not report["passed"]:
        raise ValueError(f"Quality gate failed: {report['failures']}")


if DAG is not None:
    with DAG(
        dag_id="campus_enrollment_warehouse",
        description="Synthetic enrollment ETL into a star-schema warehouse",
        start_date=datetime(2026, 1, 1),
        schedule="0 6 * * 1",  # weekly; real loads happen per-term
        catchup=False,
        tags=["portfolio", "etl", "warehouse"],
    ) as dag:
        ingest = PythonOperator(task_id="generate_extract", python_callable=generate,
                                op_args=[RAW])
        build = PythonOperator(task_id="build_star_schema", python_callable=build_warehouse,
                               op_args=[RAW, DB, SCHEMA])
        gate = PythonOperator(task_id="quality_gate", python_callable=_quality_gate)
        ingest >> build >> gate
