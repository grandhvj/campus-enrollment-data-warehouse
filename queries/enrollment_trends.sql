-- Enrollment trend by term: volume, distinct students, average grade.
SELECT t.term_id,
       t.label,
       COUNT(*)              AS enrollments,
       COUNT(DISTINCT f.student_key) AS distinct_students,
       ROUND(AVG(f.grade_points), 3) AS avg_grade_points
FROM fact_enrollments f
JOIN dim_term t ON t.term_key = f.term_key
GROUP BY t.term_key, t.term_id, t.label
ORDER BY t.term_key;
