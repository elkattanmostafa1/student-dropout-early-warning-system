"""Shared paths and the data loader. Uses the real UCI file if present, else the synthetic generator."""
from pathlib import Path
import pandas as pd, numpy as np
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"; PROC = ROOT / "data" / "processed"
DB = PROC / "student_ews.db"; FIG = ROOT / "outputs" / "figures"; SQLR = ROOT / "outputs" / "sql_results"

SYN_COURSES = {1:"Nursing",2:"Management",3:"Social Service",4:"Informatics",5:"Agronomy",
           6:"Journalism",7:"Tourism",8:"Design"}
COURSE_DIFF = {1:-0.2,2:0.1,3:0.2,4:0.5,5:0.3,6:0.0,7:0.15,8:0.25}   # synthetic only

def generate_synthetic(n=4424, seed=42):
    rng = np.random.default_rng(seed); sig = lambda x: 1/(1+np.exp(-x))
    d = pd.DataFrame({"student_id": np.arange(1, n+1)})
    d["course_id"] = rng.choice(list(SYN_COURSES), n, p=[.14,.17,.13,.12,.10,.12,.12,.10])
    d["enrollment_year"] = rng.choice([2018,2019,2020,2021,2022], n, p=[.18,.22,.22,.2,.18])
    d["attendance"] = rng.choice(["Daytime","Evening"], n, p=[.89,.11])
    d["gender"] = rng.choice(["F","M"], n, p=[.64,.36])
    d["age_at_enrollment"] = np.clip(17 + rng.lognormal(1.2, .85, n), 17, 60).round().astype(int)
    d["scholarship_holder"] = rng.binomial(1, .25, n)
    d["debtor"] = rng.binomial(1, .11, n)
    d["tuition_up_to_date"] = np.where(d.debtor==1, rng.binomial(1,.45,n), rng.binomial(1,.93,n))
    d["displaced"] = rng.binomial(1, .5, n); d["international"] = rng.binomial(1, .025, n)
    d["admission_grade"] = np.clip(rng.normal(127, 14, n), 95, 190).round(1)
    a = (d.admission_grade-127)/14*.6 + rng.normal(0,.8,n) + .3*d.scholarship_holder - .02*(d.age_at_enrollment-20)
    diff = d.course_id.map(COURSE_DIFF)
    lg = (-0.55 - 1.0*a - 1.0*d.tuition_up_to_date + .7*d.debtor - .5*d.scholarship_holder
          + .035*(d.age_at_enrollment-20) + .5*(d.attendance=="Evening") + diff + .25*(d.enrollment_year==2020))
    d["_drop"] = rng.binomial(1, sig(lg))
    for s in (1, 2):
        enr = rng.choice([5,6,7,8], n, p=[.1,.65,.15,.1]); d[f"sem{s}_enrolled"] = enr
        shift = -1.3*d._drop*(1 if s==1 else 1.8)
        p = sig(.5 + .9*a - diff + shift + rng.normal(0,.4,n))
        ap = rng.binomial(enr, p); d[f"sem{s}_approved"] = ap
        d[f"sem{s}_grade"] = np.where(ap>0, np.clip(11.5+1.8*a-1.5*d._drop+rng.normal(0,1.5,n),0,20),0).round(2)
    grad = rng.binomial(1, sig(.9+.6*a))
    d["outcome"] = np.where(d._drop==1,"Dropout",np.where(grad==1,"Graduate","Enrolled"))
    return d.drop(columns="_drop")

REAL_COURSES = {33:"Biofuel Production Tech",171:"Animation & Multimedia Design",8014:"Social Service (evening)",9003:"Agronomy",
 9070:"Communication Design",9085:"Veterinary Nursing",9119:"Informatics Engineering",9130:"Equinculture",9147:"Management",
 9238:"Social Service",9254:"Tourism",9500:"Nursing",9556:"Oral Hygiene",9670:"Advertising & Marketing Mgmt",
 9773:"Journalism & Communication",9853:"Basic Education",9991:"Management (evening)"}
COURSES = {**SYN_COURSES, **REAL_COURSES}

# Real UCI column -> our schema (file: data.csv, sep=';')
UCI_MAP = {"Course":"course_id","Daytime/evening attendance\t":"attendance","Age at enrollment":"age_at_enrollment",
 "Scholarship holder":"scholarship_holder","Debtor":"debtor","Tuition fees up to date":"tuition_up_to_date",
 "Displaced":"displaced","International":"international","Admission grade":"admission_grade","Gender":"gender",
 "Curricular units 1st sem (enrolled)":"sem1_enrolled","Curricular units 1st sem (approved)":"sem1_approved",
 "Curricular units 1st sem (grade)":"sem1_grade","Curricular units 2nd sem (enrolled)":"sem2_enrolled",
 "Curricular units 2nd sem (approved)":"sem2_approved","Curricular units 2nd sem (grade)":"sem2_grade","Target":"outcome","Unemployment rate":"unemployment_rate","Inflation rate":"inflation_rate","GDP":"gdp_growth"}

def load_raw():
    real = RAW / "data.csv"
    if real.exists():
        r = pd.read_csv(real, sep=";").rename(columns=UCI_MAP)
        r["student_id"] = np.arange(1, len(r)+1)
        r["attendance"] = r.attendance.map({1:"Daytime",0:"Evening"})
        r["gender"] = r.gender.map({1:"M",0:"F"})
        # UCI has no year column. The 10 distinct (unemployment, inflation, GDP) combinations identify the enrolment period -> use as "period" key
        combo = r[["unemployment_rate","inflation_rate","gdp_growth"]].apply(tuple, axis=1)
        order = {c: i+1 for i, c in enumerate(sorted(combo.unique()))}; r["enrollment_year"] = combo.map(order)
        print("Using REAL UCI file"); return r, "UCI"
    print("Using SYNTHETIC data"); return generate_synthetic(), "SYNTHETIC"
