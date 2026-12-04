# Architecture — Campus Enrollment Data Warehouse

## Design goals
1. **A warehouse shape a real analytics team would recognise** — a clean
   star schema, not one wide spreadsheet table.
2. **Quality as a gate, not a report** — analytics only run if the checks pass.
3. **Zero dependencies** — Python standard library + SQLite, so anyone can
   clone and run it in under a minute.

## Data flow
```
generate_data.py  ->  data/raw/*.csv        (synthetic source extract)
etl.py            ->  enrollment_warehouse.db   (star schema, schema.sql)
quality.py        ->  quality report        (gate: fail = stop)
analytics.py      ->  queries/*.sql         (4 named business questions)
run_warehouse.py  ->  output/ + examples/   (metrics.json, trends CSV)
```

## Modelling decisions
- **Fact grain:** one row per student-course-term enrollment. That is the
  grain every question here (trends, demand, fill rate, retention) can be
  answered from without double-counting.
- **Dimensions carry the vocabulary:** term labels/seasons live in
  `dim_term`, department names in `dim_course`, so queries never hard-code
  strings like `'Fall 2024'` scattered across SQL files.
- **Cohort retention without a snapshot table:** a student's first term is
  stored on `dim_student`, and "still enrolled at +2 terms" is answered by
  joining the fact table at `first_term_key + 2`. Simple, and honest about
  its limit — cohorts whose +2 term falls outside the window are excluded
  rather than silently scored as churned.
- **Fill rate is approximate by design:** capacity is a course attribute
  (total seats offered per term), not a per-section fact. The query is a
  planning signal ("which courses are closest to full?"), not a registrar's
  official number, and the README says so.

## Trade-offs
- **SQLite over a cloud warehouse:** keeps the project runnable anywhere.
  The schema uses plain types and standard SQL, so the same DDL pattern
  ports to Snowflake/BigQuery with dialect tweaks.
- **Synthetic data:** all records are generated with a fixed seed. The
  distributions (large CS/IT/BUS departments, small summer terms, growing
  later terms as cohorts accumulate) imitate a real institution's shape,
  but no real student or institutional data is involved.

## Extending it
- Add a `dim_instructor` and a section bridge table for instructor load.
- Partition the fact table by term when moving to a cloud warehouse.
- Promote the quality checks to Great Expectations / dbt tests in a
  productionised version.
