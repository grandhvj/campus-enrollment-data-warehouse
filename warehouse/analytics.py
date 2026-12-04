"""Run the named SQL analytics queries in queries/ against the warehouse."""
import os
import sqlite3

QUERY_FILES = [
    "enrollment_trends.sql",
    "demand_by_department.sql",
    "cohort_retention.sql",
    "course_fill_rate.sql",
]


def run_queries(db_path, queries_dir):
    conn = sqlite3.connect(db_path)
    results = {}
    for name in QUERY_FILES:
        with open(os.path.join(queries_dir, name), encoding="utf-8") as fh:
            sql = fh.read()
        cur = conn.execute(sql)
        cols = [d[0] for d in cur.description]
        results[name.replace(".sql", "")] = {
            "columns": cols,
            "rows": [list(r) for r in cur.fetchall()],
        }
    conn.close()
    return results


def headline_metrics(db_path):
    conn = sqlite3.connect(db_path)
    q = lambda sql: conn.execute(sql).fetchone()  # noqa: E731
    metrics = {
        "students": q("SELECT COUNT(*) FROM dim_student")[0],
        "courses": q("SELECT COUNT(*) FROM dim_course")[0],
        "terms": q("SELECT COUNT(*) FROM dim_term")[0],
        "enrollments": q("SELECT COUNT(*) FROM fact_enrollments")[0],
        "avg_grade_points": round(q("SELECT AVG(grade_points) FROM fact_enrollments")[0], 3),
        "completion_rate": round(q("""SELECT AVG(completed) FROM fact_enrollments""")[0], 4),
        "total_credits": q("SELECT SUM(credits) FROM fact_enrollments WHERE completed = 1")[0],
        "busiest_term": q("""SELECT t.label FROM fact_enrollments f
                             JOIN dim_term t ON t.term_key = f.term_key
                             GROUP BY t.term_key ORDER BY COUNT(*) DESC LIMIT 1""")[0],
    }
    conn.close()
    return metrics
