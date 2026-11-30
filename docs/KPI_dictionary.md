# KPI dictionary
| KPI | Definition | Grain | Source | Owner / use |
|---|---|---|---|---|
| Dropout rate | Students with outcome = Dropout / all students | course, period | fact_student | Programme director; headline outcome |
| Graduate rate | Outcome = Graduate / all students | course, period | fact_student | Programme director |
| Semester-1 pass rate | Units approved / units enrolled in sem 1 | student | fact_student | Advisors; strongest early signal |
| Risk score | Model probability (0-100) of dropout using sem-1 information only | student | fact_risk_score | Advisors |
| High-risk share | Students with risk score >= threshold / all students | course, period | fact_risk_score | Capacity planning for outreach |
| Early-warning recall | Dropouts flagged High / all dropouts | portfolio | both | Model monitoring (target >= 75%) |
| High-risk precision | Dropouts among flagged High / flagged High | portfolio | both | Outreach efficiency |
