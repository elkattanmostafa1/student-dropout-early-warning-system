"""Stage 5: ML. Early-warning model (end of semester 1) vs. later model (end of semester 2). Scores written back to the DB."""
import sys; sys.path.insert(0, str(__import__('pathlib').Path(__file__).parent))
from common import *
import sqlite3, json
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_predict
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier
from sklearn.dummy import DummyClassifier
from sklearn.base import clone
from sklearn.metrics import roc_auc_score, average_precision_score, recall_score, precision_score, f1_score, confusion_matrix, precision_recall_curve
from sklearn.inspection import permutation_importance

con = sqlite3.connect(DB); df = pd.read_sql("select * from vw_model_features", con)
df["sem1_pass_rate"] = df.sem1_approved/df.sem1_enrolled.clip(lower=1); df["sem2_pass_rate"] = df.sem2_approved/df.sem2_enrolled.clip(lower=1)
y = df.dropout_flag
cat = ["course_name","gender","age_band","attendance"]
num_s1 = ["displaced","international","scholarship_holder","debtor","tuition_up_to_date","admission_grade","sem1_enrolled","sem1_approved","sem1_grade","sem1_pass_rate"]
num_s2 = num_s1 + ["sem2_enrolled","sem2_approved","sem2_grade","sem2_pass_rate"]
FEATS = {"A_end_of_sem1": cat+num_s1, "B_end_of_sem2": cat+num_s2}

def pipe(model, feats):
    pre = ColumnTransformer([("c", OneHotEncoder(handle_unknown="ignore"), [c for c in feats if c in cat]),
                             ("n", StandardScaler(), [c for c in feats if c not in cat])])
    return Pipeline([("pre", pre), ("m", clone(model))])
MODELS = {"Dummy (prior)": DummyClassifier(strategy="prior"),
          "Logistic regression (baseline)": LogisticRegression(max_iter=2000, class_weight="balanced"),
          "Random forest": RandomForestClassifier(300, min_samples_leaf=10, class_weight="balanced", random_state=42, n_jobs=-1),
          "Gradient boosting": HistGradientBoostingClassifier(max_depth=3, learning_rate=.05, max_iter=200, random_state=42)}

idx_tr, idx_te = train_test_split(df.index, test_size=.2, stratify=y, random_state=42)
cv = StratifiedKFold(5, shuffle=True, random_state=42); rows = []; fitted = {}
for fs, feats in FEATS.items():
    for name, m in MODELS.items():
        p = pipe(m, feats); oof = cross_val_predict(p, df.loc[idx_tr, feats], y[idx_tr], cv=cv, method="predict_proba")[:,1]
        # threshold: highest precision such that OOF recall on train >= 0.80
        pr, rc, th = precision_recall_curve(y[idx_tr], oof); ok = np.where(rc[:-1] >= .80)[0]; t = float(th[ok[-1]]) if len(ok) else .5
        p.fit(df.loc[idx_tr, feats], y[idx_tr]); pt = p.predict_proba(df.loc[idx_te, feats])[:,1]; yh = (pt >= t).astype(int)
        rows.append(dict(feature_set=fs, model=name, threshold=round(t,3), roc_auc=roc_auc_score(y[idx_te], pt), pr_auc=average_precision_score(y[idx_te], pt),
                         recall=recall_score(y[idx_te], yh), precision=precision_score(y[idx_te], yh, zero_division=0), f1=f1_score(y[idx_te], yh)))
        fitted[(fs, name)] = (p, t)
res = pd.DataFrame(rows).round(3); res.to_csv(ROOT/"outputs/model_comparison.csv", index=False); print(res.to_string(index=False))

# Pick best non-dummy model per feature set by PR-AUC (class-imbalance aware, threshold-free)
best = {fs: res[(res.feature_set==fs)&(~res.model.str.startswith("Dummy"))].sort_values("pr_auc", ascending=False).iloc[0] for fs in FEATS}
print("\nBest:", {k: (v.model, v.pr_auc) for k, v in best.items()})

# Out-of-fold scores for ALL students (no student is scored by a model that saw them)
scores = pd.DataFrame({"student_id": df.student_id})
for fs, feats in FEATS.items():
    mname = best[fs].model; p, t = fitted[(fs, mname)]
    scores[f"risk_{fs[0].lower()}"] = cross_val_predict(pipe(MODELS[mname], feats), df[feats], y, cv=cv, method="predict_proba")[:,1].round(4)
scores["risk_score"] = scores.risk_a      # primary = early-warning (sem 1)
tA = float(best["A_end_of_sem1"].threshold)
scores["risk_tier"] = np.select([scores.risk_score >= tA, scores.risk_score >= tA*.5], ["High","Medium"], "Low")

# Per-student "top reasons" from the interpretable logistic model (coef x scaled value)
feats = FEATS["A_end_of_sem1"]; lr = pipe(LogisticRegression(max_iter=2000, class_weight="balanced"), feats).fit(df[feats], y)
Xt = lr.named_steps["pre"].transform(df[feats]); Xt = Xt.toarray() if hasattr(Xt, "toarray") else Xt
names = lr.named_steps["pre"].get_feature_names_out(); contrib = Xt * lr.named_steps["m"].coef_[0]
BIN = {"tuition_up_to_date": ("tuition fees up to date", "tuition fees NOT up to date"), "scholarship_holder": ("scholarship holder", "no scholarship"),
       "debtor": ("has debt", "no debt"), "displaced": ("displaced", "not displaced"), "international": ("international", "domestic")}
NICE = {"sem1_pass_rate": "sem-1 pass rate", "sem1_approved": "units approved in sem 1", "sem1_grade": "sem-1 grade", "sem1_enrolled": "units enrolled in sem 1", "admission_grade": "admission grade"}
def label(j, i):
    n = names[j].split("__")[1]; v = Xt[i, j]
    if names[j].startswith("c__"):
        return n.replace("course_name_", "course: ").replace("age_band_", "age ").replace("gender_", "gender ").replace("attendance_", "attendance ")
    if n in BIN: return BIN[n][0] if v > 0 else BIN[n][1]
    return ("high " if v > 0 else "low ") + NICE.get(n, n.replace("_", " "))
def reasons(i):
    top = np.argsort(-contrib[i])[:3]; return "; ".join(label(j, i) for j in top if contrib[i][j] > .15)
scores["top_reasons"] = [reasons(i) for i in range(len(df))]

# Global explainability: permutation importance on held-out set for best sem-1 model
pA, _ = fitted[("A_end_of_sem1", best["A_end_of_sem1"].model)]
pi = permutation_importance(pA, df.loc[idx_te, feats], y[idx_te], scoring="average_precision", n_repeats=10, random_state=42)
imp = pd.Series(pi.importances_mean, index=feats).sort_values(ascending=False); imp.round(4).to_csv(ROOT/"outputs/permutation_importance.csv", header=["importance"])
fig, ax = plt.subplots(1, 2, figsize=(13, 4.5))
imp.head(8)[::-1].plot.barh(ax=ax[0], color="#2f6f8f"); ax[0].set_title("Permutation importance (PR-AUC drop), sem-1 model")
for (fs, nm), c in [(("A_end_of_sem1", best["A_end_of_sem1"].model), "#2f6f8f"), (("B_end_of_sem2", best["B_end_of_sem2"].model), "#c0562f")]:
    p, _ = fitted[(fs, nm)]; pt = p.predict_proba(df.loc[idx_te, FEATS[fs]])[:,1]; pr, rc, _ = precision_recall_curve(y[idx_te], pt)
    ax[1].plot(rc, pr, color=c, label=f"{fs} - {nm}")
ax[1].axhline(y[idx_te].mean(), ls="--", c="grey", label="no-skill"); ax[1].set(xlabel="recall", ylabel="precision", title="Precision-recall (test set)"); ax[1].legend(fontsize=7)
plt.tight_layout(); plt.savefig(FIG/"model_importance_pr.png", dpi=130); plt.close()

# Error analysis: confusion matrix + who is missed
pt = pA.predict_proba(df.loc[idx_te, feats])[:,1]; yh = (pt >= tA).astype(int); tn, fp, fn, tp = confusion_matrix(y[idx_te], yh).ravel()
miss = df.loc[idx_te][(y[idx_te]==1)&(yh==0)]
err = {"threshold": tA, "TP": int(tp), "FP": int(fp), "FN": int(fn), "TN": int(tn),
       "missed_by_course": miss.course_name.value_counts().head(3).to_dict(),
       "missed_avg_sem1_pass_rate": round(float(miss.sem1_pass_rate.mean()),2), "caught_avg_sem1_pass_rate": round(float(df.loc[idx_te][(y[idx_te]==1)&(yh==1)].sem1_pass_rate.mean()),2)}
json.dump(err, open(ROOT/"outputs/error_analysis.json","w"), indent=2); print(err)

# Write scores back to the warehouse (fact_risk_score) + tier performance
scores.to_sql("fact_risk_score", con, index=False, if_exists="replace"); con.commit()
tier = pd.read_sql("select r.risk_tier, count(*) students, round(100.0*avg(f.dropout_flag),1) actual_dropout_pct from fact_risk_score r join fact_student f using(student_id) group by 1 order by 3 desc", con)
tier.to_csv(ROOT/"outputs/risk_tier_validation.csv", index=False); print(tier)
