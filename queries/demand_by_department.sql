-- Demand by department across all terms.
SELECT c.department_code,
       c.department,
       COUNT(*)              AS enrollments,
       COUNT(DISTINCT f.student_key) AS distinct_students,
       COUNT(DISTINCT f.course_key)  AS courses_with_enrollments,
       ROUND(AVG(f.grade_points), 3) AS avg_grade_points
FROM fact_enrollments f
JOIN dim_course c ON c.course_key = f.course_key
GROUP BY c.department_code, c.department
ORDER BY enrollments DESC;
