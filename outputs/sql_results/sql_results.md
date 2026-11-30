# SQL analysis results

## q1_kpi_overview

|   students |   dropout_rate_pct |   graduate_rate_pct |   still_enrolled_pct |
|-----------:|-------------------:|--------------------:|---------------------:|
|       4424 |               32.1 |                49.9 |                 17.9 |


## q2_dropout_by_course_with_rank

| course_name                   |   students |   dropout_rate_pct |   risk_rank |
|:------------------------------|-----------:|-------------------:|------------:|
| Biofuel Production Tech       |         12 |               66.7 |           1 |
| Equinculture                  |        141 |               55.3 |           2 |
| Informatics Engineering       |        170 |               54.1 |           3 |
| Management (evening)          |        268 |               50.7 |           4 |
| Basic Education               |        192 |               44.3 |           5 |
| Agronomy                      |        210 |               41   |           6 |
| Oral Hygiene                  |         86 |               38.4 |           7 |
| Animation & Multimedia Design |        215 |               38.1 |           8 |
| Tourism                       |        252 |               38.1 |           9 |
| Advertising & Marketing Mgmt  |        268 |               35.4 |          10 |
| Management                    |        380 |               35.3 |          11 |
| Social Service (evening)      |        215 |               33   |          12 |
| Journalism & Communication    |        331 |               30.5 |          13 |
| Veterinary Nursing            |        337 |               26.7 |          14 |
| Communication Design          |        226 |               22.6 |          15 |
| Social Service                |        355 |               18.3 |          16 |
| Nursing                       |        766 |               15.4 |          17 |


## q3_dropout_by_finance_profile

|   scholarship_holder |   debtor |   tuition_up_to_date |   students |   dropout_rate_pct |
|---------------------:|---------:|---------------------:|-----------:|-------------------:|
|                    0 |        0 |                    0 |        259 |               89.2 |
|                    0 |        1 |                    0 |        223 |               88.8 |
|                    0 |        1 |                    1 |        196 |               42.3 |
|                    0 |        0 |                    1 |       2647 |               29.3 |
|                    1 |        1 |                    1 |         61 |               23   |
|                    1 |        0 |                    1 |        992 |                9.3 |


## q4_dropout_by_economic_period

|   year |   students |   dropout_rate_pct |   unemployment_rate |   inflation_rate |   gdp_growth |
|-------:|-----------:|-------------------:|--------------------:|-----------------:|-------------:|
|      1 |        571 |               35.4 |                 7.6 |              2.6 |         0.32 |
|      2 |        368 |               27.7 |                 8.9 |              1.4 |         3.51 |
|      3 |        533 |               32.6 |                 9.4 |             -0.8 |        -3.12 |
|      4 |        525 |               34.7 |                10.8 |              1.4 |         1.74 |
|      5 |        414 |               28.3 |                11.1 |              0.6 |         2.02 |
|      6 |        445 |               24   |                12.4 |              0.5 |         1.79 |
|      7 |        419 |               33.7 |                12.7 |              3.7 |        -1.7  |
|      8 |        390 |               30.3 |                13.9 |             -0.3 |         0.79 |
|      9 |        397 |               35   |                15.5 |              2.8 |        -4.06 |
|     10 |        362 |               38.4 |                16.2 |              0.3 |        -0.92 |


## q5_early_signal_sem1_pass_rate

| sem1_pass_band   |   students |   dropout_rate_pct |
|:-----------------|-----------:|-------------------:|
| 1) under 34%     |        733 |               87.9 |
| 2) 34-66%        |        645 |               52.2 |
| 3) 67%+          |       2866 |               12.7 |


## q6_grade_quartile_vs_dropout

|   quartile |   students |   avg_admission_grade |   dropout_rate_pct |
|-----------:|-----------:|----------------------:|-------------------:|
|          1 |       1106 |                 125.2 |               67.2 |
|          2 |       1106 |                 123.6 |               31.3 |
|          3 |       1106 |                 126.6 |               17.9 |
|          4 |       1106 |                 132.6 |               12.1 |


## q7_top_course_within_attendance

| attendance   | course_name              |   students |   dropout_rate_pct |   rn |
|:-------------|:-------------------------|-----------:|-------------------:|-----:|
| Daytime      | Biofuel Production Tech  |         12 |               66.7 |    1 |
| Daytime      | Equinculture             |        141 |               55.3 |    2 |
| Daytime      | Informatics Engineering  |        170 |               54.1 |    3 |
| Evening      | Management (evening)     |        268 |               50.7 |    1 |
| Evening      | Social Service (evening) |        215 |               33   |    2 |

