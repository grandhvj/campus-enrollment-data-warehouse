-- Retention-style cohort query: for each starting cohort (students whose
-- first enrollment was in a given term), what share were still enrolled
-- two terms later? Cohorts too close to the end of the window are excluded
-- because their +2 term is not observable.
WITH cohort AS (
    SELECT s.student_key, s.first_term_id, t.term_key AS first_term_key
    FROM dim_student s
    JOIN dim_term t ON t.term_id = s.first_term_id
),
active AS (
    SELECT DISTINCT student_key, term_key FROM fact_enrollments
)
SELECT c.first_term_id,
       COUNT(*) AS cohort_size,
       SUM(CASE WHEN a.student_key IS NOT NULL THEN 1 ELSE 0 END) AS retained_at_plus_2_terms,
       ROUND(100.0 * SUM(CASE WHEN a.student_key IS NOT NULL THEN 1 ELSE 0 END)
             / COUNT(*), 1) AS retention_pct
FROM cohort c
LEFT JOIN active a
       ON a.student_key = c.student_key
      AND a.term_key = c.first_term_key + 2
WHERE c.first_term_key + 2 <= (SELECT MAX(term_key) FROM dim_term)
GROUP BY c.first_term_id, c.first_term_key
ORDER BY c.first_term_key;
