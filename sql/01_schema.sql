-- Star schema (staging table `stg_students` is loaded by src/02_build_db.py)
DROP TABLE IF EXISTS fact_student; DROP TABLE IF EXISTS dim_course; DROP TABLE IF EXISTS dim_demographics;
DROP TABLE IF EXISTS dim_finance; DROP TABLE IF EXISTS dim_year;

CREATE TABLE dim_course (course_key INTEGER PRIMARY KEY, course_name TEXT NOT NULL);
CREATE TABLE dim_demographics (demo_key INTEGER PRIMARY KEY, gender TEXT, age_band TEXT, attendance TEXT, displaced INT, international INT,
                               UNIQUE(gender, age_band, attendance, displaced, international));
CREATE TABLE dim_finance (finance_key INTEGER PRIMARY KEY, scholarship_holder INT, debtor INT, tuition_up_to_date INT,
                          UNIQUE(scholarship_holder, debtor, tuition_up_to_date));
CREATE TABLE dim_year (year_key INTEGER PRIMARY KEY, unemployment_rate REAL, inflation_rate REAL, gdp_growth REAL);

INSERT INTO dim_course SELECT DISTINCT course_id, course_name FROM stg_students;
INSERT INTO dim_demographics (gender, age_band, attendance, displaced, international)
  SELECT DISTINCT gender, age_band, attendance, displaced, international FROM stg_students;
INSERT INTO dim_finance (scholarship_holder, debtor, tuition_up_to_date)
  SELECT DISTINCT scholarship_holder, debtor, tuition_up_to_date FROM stg_students;
INSERT INTO dim_year SELECT year, unemployment_rate, inflation_rate, gdp_growth FROM stg_macro;

CREATE TABLE fact_student (
  student_id INTEGER PRIMARY KEY, course_key INT REFERENCES dim_course, demo_key INT REFERENCES dim_demographics,
  finance_key INT REFERENCES dim_finance, year_key INT REFERENCES dim_year,
  admission_grade REAL, sem1_enrolled INT, sem1_approved INT, sem1_grade REAL, sem2_enrolled INT, sem2_approved INT, sem2_grade REAL,
  outcome TEXT, dropout_flag INT);
INSERT INTO fact_student
SELECT s.student_id, s.course_id, d.demo_key, f.finance_key, s.enrollment_year,
       s.admission_grade, s.sem1_enrolled, s.sem1_approved, s.sem1_grade, s.sem2_enrolled, s.sem2_approved, s.sem2_grade,
       s.outcome, s.dropout_flag
FROM stg_students s
JOIN dim_demographics d ON d.gender=s.gender AND d.age_band=s.age_band AND d.attendance=s.attendance AND d.displaced=s.displaced AND d.international=s.international
JOIN dim_finance f ON f.scholarship_holder=s.scholarship_holder AND f.debtor=s.debtor AND f.tuition_up_to_date=s.tuition_up_to_date;

-- Flat view used by the ML stage
DROP VIEW IF EXISTS vw_model_features;
CREATE VIEW vw_model_features AS
SELECT fs.student_id, c.course_name, dd.gender, dd.age_band, dd.attendance, dd.displaced, dd.international,
       df.scholarship_holder, df.debtor, df.tuition_up_to_date, fs.admission_grade,
       fs.sem1_enrolled, fs.sem1_approved, fs.sem1_grade, fs.sem2_enrolled, fs.sem2_approved, fs.sem2_grade,
       fs.year_key AS enrollment_year, fs.outcome, fs.dropout_flag
FROM fact_student fs JOIN dim_course c ON c.course_key=fs.course_key
JOIN dim_demographics dd ON dd.demo_key=fs.demo_key JOIN dim_finance df ON df.finance_key=fs.finance_key;
