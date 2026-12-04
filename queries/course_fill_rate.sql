-- Course fill rate: enrollments per course per term as a share of the
-- course's seat capacity, highest fill first (courses near 1.0 are the
-- ones a scheduler would add sections to).
SELECT t.label,
       c.course_code,
       c.department,
       COUNT(*)                       AS enrollments,
       c.capacity,
       ROUND(1.0 * COUNT(*) / c.capacity, 3) AS fill_rate
FROM fact_enrollments f
JOIN dim_course c ON c.course_key = f.course_key
JOIN dim_term t   ON t.term_key = f.term_key
GROUP BY t.term_key, c.course_key
ORDER BY fill_rate DESC
LIMIT 25;
