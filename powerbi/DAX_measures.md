# Power BI: model, relationships and DAX measures

## Load (Get Data > Text/CSV, folder `powerbi/data/`)
`fact_student`, `fact_risk_score`, `dim_course`, `dim_demographics`, `dim_finance`, `dim_year`.

## Relationships (all single-direction, many-to-one, filter flows dimension -> fact)
| From (many) | To (one) |
|---|---|
| fact_student[course_key] | dim_course[course_key] |
| fact_student[demo_key] | dim_demographics[demo_key] |
| fact_student[finance_key] | dim_finance[finance_key] |
| fact_student[year_key] | dim_year[year_key] |
| fact_risk_score[student_id] | fact_student[student_id] (one-to-one; set to single direction) |

## Power Query (M) checks to apply on each load
```m
let
    Source = Csv.Document(File.Contents("C:\path\powerbi\data\fact_student.csv"), [Delimiter=",", Encoding=65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"student_id", Int64.Type}, {"admission_grade", type number},
            {"sem1_enrolled", Int64.Type}, {"sem1_approved", Int64.Type}, {"dropout_flag", Int64.Type}}),
    NoDup = Table.Distinct(Typed, {"student_id"}),
    Valid = Table.SelectRows(NoDup, each [sem1_approved] <= [sem1_enrolled])
in Valid
```
For `fact_risk_score`, set `risk_score` to Decimal and sort `risk_tier` by a helper column (High=1, Medium=2, Low=3).

## Measures (table `_Measures`)
```dax
Students = COUNTROWS(fact_student)
Dropouts = CALCULATE([Students], fact_student[dropout_flag] = 1)
Dropout Rate % = DIVIDE([Dropouts], [Students])
Graduate Rate % = DIVIDE(CALCULATE([Students], fact_student[outcome] = "Graduate"), [Students])

High Risk Students = CALCULATE([Students], fact_risk_score[risk_tier] = "High")
High Risk % = DIVIDE([High Risk Students], [Students])
Avg Risk Score = AVERAGE(fact_risk_score[risk_score])

Dropouts Caught = CALCULATE([Dropouts], fact_risk_score[risk_tier] = "High")
Early-Warning Recall % = DIVIDE([Dropouts Caught], [Dropouts])
High-Risk Precision % = DIVIDE([Dropouts Caught], [High Risk Students])

Sem1 Pass Rate % = DIVIDE(SUM(fact_student[sem1_approved]), SUM(fact_student[sem1_enrolled]))
Dropout Rate (All Courses) = CALCULATE([Dropout Rate %], ALL(dim_course))
Course vs Average (pp) = ([Dropout Rate %] - [Dropout Rate (All Courses)]) * 100

Course Risk Rank = RANKX(ALL(dim_course[course_name]), [High Risk %], , DESC, DENSE)
```
`dim_year` is an enrolment-period key (P1-P10, not a date table and not chronological), so no time-intelligence measures are used.

## Report pages
1. **Overview**: KPI cards (Students, Dropout Rate %, High Risk %, Early-Warning Recall %), column chart by enrolment period, tier donut.
2. **Risk drivers**: bar by course with `Course vs Average (pp)`, matrix finance profile (dim_finance) x dropout rate, scatter sem1 pass rate vs risk score.
3. **Students to contact**: table (student_id, course, risk_score, top_reasons) filtered to High, sorted by score; slicers for course/period; drill-through from the course bar chart.
4. **Method & limits**: text page with data source, threshold, caveats.

## Design/accessibility checklist
Colour-blind-safe palette (teal / orange / amber), alt text on every visual, tab order set, mobile layout for page 1, tooltips page for course detail. Row-level security (optional): role `CourseLead` with filter `dim_course[course_name] = USERPRINCIPALNAME()` mapping table.
