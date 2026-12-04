# Changelog

All notable changes to this project are documented here.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/).

## [1.0.0] - 2026-12-03

Initial release.

### Added
- Synthetic enrollment data generator (`warehouse/generate_data.py`) with a
  fixed seed: 1,400 fictional students, 220 courses across 8 departments,
  6 terms, and 12,363 enrollments with believable distributions.
- Star-schema warehouse (`schema.sql`): `dim_student`, `dim_course`,
  `dim_term`, and `fact_enrollments`, loaded by `warehouse/etl.py` into SQLite.
- Data quality gate (`warehouse/quality.py`): null keys, duplicate
  enrollment ids, referential integrity against all three dimensions, and
  grade/credit/capacity range checks.
- Four named analytics queries under `queries/`: enrollment trends by term,
  demand by department, a retention-style cohort query, and course fill rate.
- Airflow-style DAG (`dags/warehouse_dag.py`) wiring generate -> build ->
  quality gate.
- Exports: `metrics.json` summary and an enrollment-trends CSV, with real
  sample output under `examples/`.
- Tests (`tests/test_warehouse.py`), architecture notes under `docs/`, and a
  GitHub Actions CI workflow.
