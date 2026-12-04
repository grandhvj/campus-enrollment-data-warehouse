"""Data quality checks over the loaded warehouse.

Checks: nulls in key columns, duplicate enrollment ids, referential
integrity (every fact row joins to all three dimensions), and range checks
on grade points / credits / capacity. Returns a report dict; the pipeline
treats any failure as a hard stop, like a production quality gate.
"""
import sqlite3


def run_quality_checks(db_path):
    conn = sqlite3.connect(db_path)
    q = lambda sql: conn.execute(sql).fetchone()[0]  # noqa: E731
    report = {
        "fact_rows": q("SELECT COUNT(*) FROM fact_enrollments"),
        "null_keys": q("""SELECT COUNT(*) FROM fact_enrollments
                          WHERE student_key IS NULL OR course_key IS NULL
                             OR term_key IS NULL"""),
        "duplicate_enrollment_ids": q("""SELECT COUNT(*) FROM (
            SELECT enrollment_id FROM fact_enrollments
            GROUP BY enrollment_id HAVING COUNT(*) > 1)"""),
        "orphan_student_keys": q("""SELECT COUNT(*) FROM fact_enrollments f
            LEFT JOIN dim_student d ON d.student_key = f.student_key
            WHERE d.student_key IS NULL"""),
        "orphan_course_keys": q("""SELECT COUNT(*) FROM fact_enrollments f
            LEFT JOIN dim_course d ON d.course_key = f.course_key
            WHERE d.course_key IS NULL"""),
        "orphan_term_keys": q("""SELECT COUNT(*) FROM fact_enrollments f
            LEFT JOIN dim_term d ON d.term_key = f.term_key
            WHERE d.term_key IS NULL"""),
        "grade_out_of_range": q("""SELECT COUNT(*) FROM fact_enrollments
                                   WHERE grade_points < 0 OR grade_points > 4.0"""),
        "bad_credits": q("""SELECT COUNT(*) FROM fact_enrollments
                            WHERE credits <= 0 OR credits > 6"""),
        "bad_capacity": q("SELECT COUNT(*) FROM dim_course WHERE capacity <= 0"),
    }
    conn.close()
    failures = {k: v for k, v in report.items()
                if k != "fact_rows" and v != 0}
    report["passed"] = not failures
    report["failures"] = failures
    return report
