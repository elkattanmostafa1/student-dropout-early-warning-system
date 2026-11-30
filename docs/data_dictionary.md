# Data dictionary
Schema follows the UCI "Predict Students' Dropout and Academic Success" dataset (subset). Real data (`data/raw/data.csv`).
| Column | Type | Description |
|---|---|---|
| student_id | int | Anonymous surrogate key |
| course_id / course_name | int / text | Programme of study (8 courses) |
| enrollment_year | int | Enrolment period P1-P10, derived from the 10 distinct macro-indicator combinations (not a calendar year) |
| attendance | text | Daytime / Evening |
| gender, age_at_enrollment, age_band | text/int | Demographics; age band <20, 20-24, 25-34, 35+ |
| scholarship_holder, debtor, tuition_up_to_date | 0/1 | Financial status flags |
| displaced, international | 0/1 | Student background flags |
| admission_grade | float | 95-190 scale |
| sem{1,2}_enrolled / approved / grade | int/int/float | Curricular units enrolled, passed, average grade (0-20) |
| sem{1,2}_pass_rate | float | approved / enrolled |
| outcome | text | Dropout / Enrolled / Graduate |
| dropout_flag | 0/1 | outcome = Dropout (model target) |
| risk_score / risk_tier / top_reasons | float/text/text | Model outputs (fact_risk_score). Tier: High >= threshold, Medium >= half threshold, else Low |
| dim_year | float | unemployment, inflation, GDP growth per enrolment period (from the UCI file) |
