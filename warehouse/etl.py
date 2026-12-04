"""ETL: load the raw synthetic CSVs into the star schema in schema.sql."""
import csv
import os
import sqlite3

SEASON = {"FA": "Fall", "SP": "Spring", "SU": "Summer"}


def _read_csv(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def build_warehouse(raw_dir, db_path, schema_path):
    if os.path.exists(db_path):
        os.remove(db_path)
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON")
    with open(schema_path, encoding="utf-8") as fh:
        conn.executescript(fh.read())

    students = _read_csv(os.path.join(raw_dir, "students.csv"))
    courses = _read_csv(os.path.join(raw_dir, "courses.csv"))
    enrollments = _read_csv(os.path.join(raw_dir, "enrollments.csv"))

    from .generate_data import TERMS
    term_key = {}
    for i, (term_id, label, _w) in enumerate(TERMS, start=1):
        term_key[term_id] = i
        conn.execute(
            "INSERT INTO dim_term VALUES (?,?,?,?,?)",
            (i, term_id, label, int(term_id[:4]), SEASON[term_id[4:]]))

    student_key = {}
    for i, s in enumerate(students, start=1):
        student_key[int(s["student_id"])] = i
        first_term_id = TERMS[int(s["first_term_index"])][0]
        conn.execute("INSERT INTO dim_student VALUES (?,?,?,?,?)",
                     (i, int(s["student_id"]), s["full_name"],
                      s["home_department"], first_term_id))

    course_key, course_credits = {}, {}
    for i, c in enumerate(courses, start=1):
        course_key[int(c["course_id"])] = i
        course_credits[int(c["course_id"])] = int(c["credits"])
        conn.execute("INSERT INTO dim_course VALUES (?,?,?,?,?,?,?,?,?)",
                     (i, int(c["course_id"]), c["course_code"], c["title"],
                      c["department_code"], c["department"], int(c["level"]),
                      int(c["credits"]), int(c["capacity"])))

    for i, e in enumerate(enrollments, start=1):
        cid = int(e["course_id"])
        conn.execute("INSERT INTO fact_enrollments VALUES (?,?,?,?,?,?,?,?)",
                     (i, int(e["enrollment_id"]), student_key[int(e["student_id"])],
                      course_key[cid], term_key[e["term_id"]],
                      float(e["grade_points"]), int(e["completed"]),
                      course_credits[cid]))
    conn.commit()
    counts = {t: conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
              for t in ("dim_student", "dim_course", "dim_term", "fact_enrollments")}
    conn.close()
    return counts
