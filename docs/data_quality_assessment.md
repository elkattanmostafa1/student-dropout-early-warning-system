# Data-source and data-quality assessment
**Source:** UCI Machine Learning Repository, "Predict Students' Dropout and Academic Success" (dataset 697): 4,424 students, 37 columns, anonymised, public. Target: Dropout / Enrolled / Graduate. The model target is Dropout vs everyone else.
**Second source:** the file's own unemployment, inflation and GDP indicators. They take only 10 distinct combinations, which we treat as 10 enrolment periods (P1-P10, ordered by unemployment rate). The real calendar years are not in the file, so period order is **not** chronological and trends over time must not be read from it.

Automated checks (`data/processed/data_quality_log.csv`): no duplicate rows, no missing values, no approved > enrolled, grades within 0-20, plausible ages.
**Finding:** 180 students have 0 units enrolled in semester 1 or 2 (77 Dropout, 75 Graduate, 28 Enrolled). They were kept and their pass rate set to 0; they should be reviewed with the institution (possible leave of absence or credit transfers).
Limitations: single institution; "Dropout" definition is institutional; unused columns (parents' occupation, etc.) were excluded to keep the model simple; no fairness audit; scores are decision support only.
