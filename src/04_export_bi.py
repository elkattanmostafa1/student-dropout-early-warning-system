"""Stage 6: export star schema for Power BI + build a self-contained HTML dashboard (same logic as the DAX measures)."""
import sys; sys.path.insert(0, str(__import__('pathlib').Path(__file__).parent))
from common import *
import sqlite3, json
source_label = "SYNTHETIC demonstration data (UCI schema)" if not (RAW/"data.csv").exists() else "UCI Predict Students' Dropout and Academic Success"
con = sqlite3.connect(DB); out = ROOT/"powerbi"/"data"; out.mkdir(parents=True, exist_ok=True)
for t in ["dim_course","dim_demographics","dim_finance","dim_year","fact_student","fact_risk_score"]:
    pd.read_sql(f"select * from {t}", con).to_csv(out/f"{t}.csv", index=False)
d = pd.read_sql("""select f.student_id id, c.course_name course, f.year_key year, dd.attendance att, dd.age_band age, f.outcome,
  round(1.0*f.sem1_approved/max(f.sem1_enrolled,1),2) p1, r.risk_score score, r.risk_tier tier, r.top_reasons why, df.tuition_up_to_date tuit
  from fact_student f join dim_course c on c.course_key=f.course_key join dim_demographics dd on dd.demo_key=f.demo_key
  join dim_finance df on df.finance_key=f.finance_key join fact_risk_score r using(student_id)""", con)
d["score"] = (d.score*100).round(0).astype(int)
data = d.to_json(orient="records")
meta = json.loads((ROOT/"outputs/error_analysis.json").read_text())
html = (ROOT/"dashboard"/"template.html").read_text().replace("__DATA__", data).replace("__SRC__", source_label).replace("__THRESH__", str(round(meta["threshold"]*100)))
(ROOT/"dashboard"/"dashboard.html").write_text(html); print("rows", len(d), "html KB", len(html)//1024)
