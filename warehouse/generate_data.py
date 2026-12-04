"""Generate a realistic synthetic enrollment dataset (fixed seed).

Everything here is invented by this script: fictional students, courses and
departments with believable distributions (a few large departments, popular
intro courses, term-over-term growth, summer terms much smaller than
fall/spring). No real institution or student data is used anywhere.
"""
import csv
import os
import random

SEED = 20261203

DEPARTMENTS = [
    # (code, name, relative size weight, avg courses taken per student-term)
    ("IT", "Information Technology", 1.30),
    ("CS", "Computer Science", 1.25),
    ("BUS", "Business Administration", 1.15),
    ("BIO", "Biological Sciences", 1.00),
    ("ENG", "Engineering", 0.95),
    ("PSY", "Psychology", 0.85),
    ("ART", "Fine Arts", 0.55),
    ("MUS", "Music Performance", 0.40),
]

# (term_id, academic year label, season weight — summer is much smaller)
TERMS = [
    ("2023FA", "Fall 2023", 1.00),
    ("2024SP", "Spring 2024", 0.94),
    ("2024SU", "Summer 2024", 0.38),
    ("2024FA", "Fall 2024", 1.07),
    ("2025SP", "Spring 2025", 1.01),
    ("2025SU", "Summer 2025", 0.41),
]

FIRST_NAMES = ["Ava", "Liam", "Priya", "Noah", "Mei", "Omar", "Sofia", "Ethan",
               "Ananya", "Lucas", "Fatima", "Mason", "Chen", "Isabella", "Arjun",
               "Mia", "James", "Layla", "Henry", "Zoe", "Ravi", "Ella", "David",
               "Nina", "Carlos", "Grace", "Kenji", "Aisha", "Tom", "Lena"]
LAST_NAMES = ["Sharma", "Johnson", "Patel", "Garcia", "Kim", "Nguyen", "Brown",
              "Khan", "Lee", "Martinez", "Singh", "Davis", "Chen", "Ali", "Wilson",
              "Kaur", "Lopez", "Taylor", "Rao", "Anderson", "Park", "Ahmed",
              "Murphy", "Iyer", "Brooks", "Tanaka", "Novak", "Reyes", "Fischer", "Das"]


def build_catalog(rng):
    """Course catalog: ~24 courses per department across 100-400 levels."""
    courses = []
    cid = 1000
    for code, name, weight in DEPARTMENTS:
        n_courses = int(24 * (0.7 + weight / 2))
        for i in range(n_courses):
            cid += 1
            level = rng.choice([100, 100, 200, 200, 300, 400])
            number = level + rng.randint(1, 40)
            popularity = rng.betavariate(2, 5) * (1.6 if level == 100 else 1.0)
            courses.append({
                "course_id": cid,
                "course_code": f"{code}{number}",
                "title": f"{name} {number}",
                "department_code": code,
                "department": name,
                "level": level,
                "credits": rng.choice([3, 3, 3, 4]),
                "capacity": rng.choice([60, 90, 120, 180, 240]),
                "popularity": round(popularity, 4),
            })
    return courses


def generate(out_dir, n_students=1400):
    rng = random.Random(SEED)
    os.makedirs(out_dir, exist_ok=True)
    courses = build_catalog(rng)
    by_dept = {}
    for c in courses:
        by_dept.setdefault(c["department_code"], []).append(c)

    # --- students -------------------------------------------------------
    students = []
    dept_codes = [d[0] for d in DEPARTMENTS]
    dept_weights = [d[2] for d in DEPARTMENTS]
    for sid in range(1, n_students + 1):
        first_term = rng.choices(range(len(TERMS)), weights=[5, 3, 1, 5, 3, 1])[0]
        students.append({
            "student_id": sid,
            "full_name": f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}",
            "home_department": rng.choices(dept_codes, weights=dept_weights)[0],
            "first_term_index": first_term,
            "terms_active": (len(TERMS) - first_term if len(TERMS) - first_term < 2
                             else rng.randint(2, len(TERMS) - first_term)),
        })

    # --- enrollments ----------------------------------------------------
    enrollments = []
    eid = 0
    for s in students:
        for t_offset in range(s["terms_active"]):
            t_idx = s["first_term_index"] + t_offset
            if t_idx >= len(TERMS):
                break
            term_id, _label, season_w = TERMS[t_idx]
            n_courses = max(1, int(round(rng.gauss(3.6, 1.0) * (0.55 if season_w < 0.5 else 1.0))))
            # 70% of courses from the student's home department, rest anywhere
            pool = []
            while len(pool) < n_courses:
                if rng.random() < 0.70:
                    pool.append(rng.choice(by_dept[s["home_department"]]))
                else:
                    pool.append(rng.choice(courses))
            seen = set()
            for c in pool:
                if c["course_id"] in seen:
                    continue
                seen.add(c["course_id"])
                eid += 1
                enrollments.append({
                    "enrollment_id": eid,
                    "student_id": s["student_id"],
                    "course_id": c["course_id"],
                    "term_id": term_id,
                    "grade_points": round(max(0.0, min(4.0, rng.gauss(3.1, 0.55))), 2),
                    "completed": 0 if rng.random() < 0.04 else 1,  # ~4% withdrawals
                })

    _write_csv(os.path.join(out_dir, "students.csv"), students,
               ["student_id", "full_name", "home_department", "first_term_index", "terms_active"])
    _write_csv(os.path.join(out_dir, "courses.csv"), courses,
               ["course_id", "course_code", "title", "department_code", "department",
                "level", "credits", "capacity", "popularity"])
    _write_csv(os.path.join(out_dir, "enrollments.csv"), enrollments,
               ["enrollment_id", "student_id", "course_id", "term_id", "grade_points", "completed"])
    return {"students": len(students), "courses": len(courses),
            "enrollments": len(enrollments)}


def _write_csv(path, rows, fields):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    print(generate(os.path.join(os.path.dirname(__file__), "..", "data", "raw")))
