-- Star schema for the campus enrollment warehouse (SQLite dialect).
-- Dimensions describe *who / what / when*; the fact table holds one row per
-- student-course-term enrollment with its measurable outcomes.

CREATE TABLE IF NOT EXISTS dim_student (
    student_key      INTEGER PRIMARY KEY,
    student_id       INTEGER NOT NULL UNIQUE,
    full_name        TEXT    NOT NULL,
    home_department  TEXT    NOT NULL,
    first_term_id    TEXT    NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_course (
    course_key       INTEGER PRIMARY KEY,
    course_id        INTEGER NOT NULL UNIQUE,
    course_code      TEXT    NOT NULL,
    title            TEXT    NOT NULL,
    department_code  TEXT    NOT NULL,
    department       TEXT    NOT NULL,
    level            INTEGER NOT NULL,
    credits          INTEGER NOT NULL,
    capacity         INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_term (
    term_key     INTEGER PRIMARY KEY,
    term_id      TEXT NOT NULL UNIQUE,   -- e.g. 2024FA
    label        TEXT NOT NULL,          -- e.g. Fall 2024
    year         INTEGER NOT NULL,
    season       TEXT NOT NULL           -- Fall / Spring / Summer
);

CREATE TABLE IF NOT EXISTS fact_enrollments (
    enrollment_key  INTEGER PRIMARY KEY,
    enrollment_id   INTEGER NOT NULL UNIQUE,
    student_key     INTEGER NOT NULL REFERENCES dim_student(student_key),
    course_key      INTEGER NOT NULL REFERENCES dim_course(course_key),
    term_key        INTEGER NOT NULL REFERENCES dim_term(term_key),
    grade_points    REAL    NOT NULL,
    completed       INTEGER NOT NULL CHECK (completed IN (0, 1)),
    credits         INTEGER NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_fact_term    ON fact_enrollments(term_key);
CREATE INDEX IF NOT EXISTS idx_fact_course  ON fact_enrollments(course_key);
CREATE INDEX IF NOT EXISTS idx_fact_student ON fact_enrollments(student_key);
