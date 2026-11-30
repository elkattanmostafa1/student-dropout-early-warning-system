"""Stage 3-4: build SQLite star schema from the clean data, run the SQL analysis, save results."""
import sys; sys.path.insert(0, str(__import__('pathlib').Path(__file__).parent))
from common import *
import sqlite3, re
df = pd.read_csv(PROC/"students_clean.csv")
# Second source: macro indicators by enrollment year. ILLUSTRATIVE placeholders -> replace with World Bank / national statistics.
macro_path = RAW/"macro_indicators.csv"
if "unemployment_rate" in df.columns:   # real UCI file carries its own macro indicators
    macro = df.groupby("enrollment_year")[["unemployment_rate","inflation_rate","gdp_growth"]].first().reset_index().rename(columns={"enrollment_year":"year"})
elif not macro_path.exists():
    pd.DataFrame({"year":[2018,2019,2020,2021,2022],"unemployment_rate":[7.0,6.5,7.9,7.5,6.2],
                  "inflation_rate":[1.2,0.3,-0.1,1.3,7.8],"gdp_growth":[2.8,2.7,-8.3,5.5,6.8]}).to_csv(macro_path, index=False)
macro = macro if "unemployment_rate" in df.columns else pd.read_csv(macro_path)

DB.unlink(missing_ok=True); con = sqlite3.connect(DB)
df.to_sql("stg_students", con, index=False); macro.to_sql("stg_macro", con, index=False)
con.executescript((ROOT/"sql/01_schema.sql").read_text())
# integrity checks
checks = {"fact rows == staging rows": con.execute("select (select count(*) from fact_student)=(select count(*) from stg_students)").fetchone()[0],
          "orphan course keys": con.execute("select count(*) from fact_student f left join dim_course c on c.course_key=f.course_key where c.course_key is null").fetchone()[0],
          "orphan year keys": con.execute("select count(*) from fact_student f left join dim_year y on y.year_key=f.year_key where y.year_key is null").fetchone()[0]}
print("Integrity:", checks)

SQLR.mkdir(parents=True, exist_ok=True); md = ["# SQL analysis results\n"]
for block in re.split(r"-- name: ", (ROOT/"sql/02_analysis.sql").read_text())[1:]:
    name, sql = block.split("\n", 1); res = pd.read_sql(sql, con)
    res.to_csv(SQLR/f"{name.strip()}.csv", index=False); md += [f"## {name.strip()}\n", res.to_markdown(index=False), "\n"]
(SQLR/"sql_results.md").write_text("\n".join(md)); con.close(); print("\n".join(md))
