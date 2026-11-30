-- Each query is separated by a "-- name:" header and executed by src/02_build_db.py

-- name: q1_kpi_overview
SELECT COUNT(*) AS students, ROUND(100.0*AVG(dropout_flag),1) AS dropout_rate_pct,
       ROUND(100.0*AVG(outcome='Graduate'),1) AS graduate_rate_pct, ROUND(100.0*AVG(outcome='Enrolled'),1) AS still_enrolled_pct
FROM fact_student;

-- name: q2_dropout_by_course_with_rank
SELECT c.course_name, COUNT(*) AS students, ROUND(100.0*AVG(fs.dropout_flag),1) AS dropout_rate_pct,
       RANK() OVER (ORDER BY AVG(fs.dropout_flag) DESC) AS risk_rank
FROM fact_student fs JOIN dim_course c ON c.course_key=fs.course_key GROUP BY c.course_name ORDER BY risk_rank;

-- name: q3_dropout_by_finance_profile
SELECT f.scholarship_holder, f.debtor, f.tuition_up_to_date, COUNT(*) AS students,
       ROUND(100.0*AVG(fs.dropout_flag),1) AS dropout_rate_pct
FROM fact_student fs JOIN dim_finance f ON f.finance_key=fs.finance_key
GROUP BY 1,2,3 HAVING COUNT(*) >= 30 ORDER BY dropout_rate_pct DESC;

-- name: q4_dropout_by_economic_period
WITH yearly AS (SELECT fs.year_key AS year, COUNT(*) AS students, 100.0*AVG(fs.dropout_flag) AS rate
                FROM fact_student fs GROUP BY fs.year_key)
SELECT y.year, y.students, ROUND(y.rate,1) AS dropout_rate_pct,
       dy.unemployment_rate, dy.inflation_rate, dy.gdp_growth
FROM yearly y JOIN dim_year dy ON dy.year_key=y.year ORDER BY y.year;

-- name: q5_early_signal_sem1_pass_rate
SELECT CASE WHEN 1.0*sem1_approved/sem1_enrolled < .34 THEN '1) under 34%'
            WHEN 1.0*sem1_approved/sem1_enrolled < .67 THEN '2) 34-66%' ELSE '3) 67%+' END AS sem1_pass_band,
       COUNT(*) AS students, ROUND(100.0*AVG(dropout_flag),1) AS dropout_rate_pct
FROM fact_student WHERE sem1_enrolled > 0 GROUP BY 1 ORDER BY 1;

-- name: q6_grade_quartile_vs_dropout
SELECT quartile, COUNT(*) AS students, ROUND(AVG(admission_grade),1) AS avg_admission_grade, ROUND(100.0*AVG(dropout_flag),1) AS dropout_rate_pct
FROM (SELECT *, NTILE(4) OVER (ORDER BY sem1_grade) AS quartile FROM fact_student) GROUP BY quartile ORDER BY quartile;

-- name: q7_top_course_within_attendance
SELECT * FROM (
  SELECT dd.attendance, c.course_name, COUNT(*) AS students, ROUND(100.0*AVG(fs.dropout_flag),1) AS dropout_rate_pct,
         ROW_NUMBER() OVER (PARTITION BY dd.attendance ORDER BY AVG(fs.dropout_flag) DESC) AS rn
  FROM fact_student fs JOIN dim_course c ON c.course_key=fs.course_key JOIN dim_demographics dd ON dd.demo_key=fs.demo_key
  GROUP BY dd.attendance, c.course_name) WHERE rn <= 3 ORDER BY attendance, rn;
