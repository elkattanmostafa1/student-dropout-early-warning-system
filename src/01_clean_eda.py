"""Stage 2: cleaning, data-quality checks and EDA. Writes data/processed/students_clean.csv + figures + DQ report."""
import sys; sys.path.insert(0, str(__import__('pathlib').Path(__file__).parent))
from common import *
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, seaborn as sns
sns.set_theme(style="whitegrid", font_scale=.9)

df, source = load_raw()
dq = []                                   # data-quality log: (check, result)
dq.append(("Data source", source)); dq.append(("Rows / columns", f"{len(df)} / {df.shape[1]}"))
dq.append(("Duplicate student_id", int(df.student_id.duplicated().sum())))
dq.append(("Missing values (total)", int(df.isna().sum().sum())))

# Rule-based checks: approved can't exceed enrolled; grades 0-20; plausible age
for s in (1, 2):
    bad = (df[f"sem{s}_approved"] > df[f"sem{s}_enrolled"]).sum(); dq.append((f"sem{s}: approved > enrolled", int(bad)))
    df[f"sem{s}_approved"] = df[[f"sem{s}_approved", f"sem{s}_enrolled"]].min(axis=1)   # cap, documented
    dq.append((f"sem{s}: grade outside 0-20", int((~df[f"sem{s}_grade"].between(0, 20)).sum())))
dq.append(("Age outside 16-70", int((~df.age_at_enrollment.between(16, 70)).sum())))
dq.append(("Students with 0 units enrolled in sem 1 or 2", int(((df.sem1_enrolled==0)|(df.sem2_enrolled==0)).sum())))

# Derived features
for s in (1, 2):
    df[f"sem{s}_pass_rate"] = np.where(df[f"sem{s}_enrolled"]>0, df[f"sem{s}_approved"]/df[f"sem{s}_enrolled"], 0).round(3)
df["age_band"] = pd.cut(df.age_at_enrollment, [0,19,24,34,99], labels=["<20","20-24","25-34","35+"]).astype(str)
df["dropout_flag"] = (df.outcome=="Dropout").astype(int)
df["course_name"] = df.course_id.map(COURSES)
dq.append(("Dropout rate", f"{df.dropout_flag.mean():.1%}"))
dq.append(("Class balance (Dropout/Enrolled/Graduate)", df.outcome.value_counts(normalize=True).round(3).to_dict()))
df.to_csv(PROC/"students_clean.csv", index=False)
pd.DataFrame(dq, columns=["check","result"]).to_csv(PROC/"data_quality_log.csv", index=False)

# ---- EDA figures ----
FIG.mkdir(parents=True, exist_ok=True)
fig, ax = plt.subplots(1, 3, figsize=(14, 4))
sns.barplot(df.groupby("course_name").dropout_flag.mean().sort_values().reset_index(), y="course_name", x="dropout_flag", ax=ax[0], color="#2f6f8f")
ax[0].set(title="Dropout rate by course", xlabel="rate", ylabel="")
sns.barplot(df.groupby("tuition_up_to_date").dropout_flag.mean().reset_index(), x="tuition_up_to_date", y="dropout_flag", ax=ax[1], color="#c0562f")
ax[1].set(title="Dropout rate by tuition status (1 = up to date)", ylabel="rate")
sns.barplot(df.groupby("sem1_approved").dropout_flag.mean().reset_index(), x="sem1_approved", y="dropout_flag", ax=ax[2], color="#2f6f8f")
ax[2].set(title="Dropout rate by units approved in semester 1", ylabel="rate")
plt.tight_layout(); plt.savefig(FIG/"eda_dropout_drivers.png", dpi=130); plt.close()

num = ["admission_grade","age_at_enrollment","sem1_pass_rate","sem1_grade","sem2_pass_rate","sem2_grade","debtor","tuition_up_to_date","scholarship_holder","dropout_flag"]
plt.figure(figsize=(7.5, 6)); sns.heatmap(df[num].corr(), annot=True, fmt=".2f", cmap="RdBu_r", center=0, annot_kws={"size":7})
plt.title("Correlation matrix"); plt.tight_layout(); plt.savefig(FIG/"eda_correlation.png", dpi=130); plt.close()
print(pd.DataFrame(dq, columns=["check","result"]).to_string(index=False))
