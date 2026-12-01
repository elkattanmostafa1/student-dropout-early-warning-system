# Student Dropout Early-Warning System

> Identify students at risk of dropping out **at the end of semester 1**, and tell the programme manager who to contact first.
> Capstone project, BHN Academy (AI & Data Science + Business Intelligence tracks).

 ![Dashboard preview](docs/dashboard.png.jpeg)

## Key results


- **ROC-AUC 0.912** and **Recall 84%** on a held-out test set of 885 students (Gradient Boosting).
- Risk tiers separate students clearly: **High 70.7%** actual dropout vs **Medium 18.0%** vs **Low 7.3%**.
- Thresholds were tuned on the training set only (cross-validation, ~80% recall target), and all dashboard scores are out-of-fold, so there is no leakage.

## Tech stack
Power BI report: `powerbi/Student_Dropout_EWS.pbix` (measures in `powerbi/DAX_measures.md`)
Python (pandas, scikit-learn) · SQL (star schema) · Power BI · HTML dashboard

## Data

Public, anonymised dataset from UCI: [Predict Students' Dropout and Academic Success (ID 697)](https://archive.ics.uci.edu/dataset/697), 4,424 students, licensed CC BY 4.0.
The file is included at `data/raw/data.csv`. Note that it is **semicolon-separated**, so use `pd.read_csv("data/raw/data.csv", sep=";")`.

## Pipeline

| Stage | Script / file | Track evidence |
|---|---|---|
| 1 Requirements | `docs/KPI_dictionary.md` | BI |
| 2 Clean + EDA | `src/01_clean_eda.py`, `outputs/figures/`, `docs/data_quality_assessment.md` | Both |
| 3 SQL analysis | `sql/02_analysis.sql`, `outputs/sql_results/sql_results.md` | Both (SQL project) |
| 4 Star schema | `sql/01_schema.sql`, `src/02_build_db.py` | BI |
| 5 Machine learning | `src/03_model.py`, `outputs/model_comparison.csv`, `error_analysis.json`, `permutation_importance.csv` | AI (ML project) |
| 6 Dashboard | `dashboard/dashboard.html`, `powerbi/` (CSV data, DAX, build guide) | BI |
| 7 Communication | `docs/executive_memo.md`, `docs/user_guide.md` | Both |

## Run
```
pip install -r requirements.txt
./run_all.sh      # rebuilds everything in about a minute
```
## Results (held-out test set, 885 students, end-of-semester-1 model)
| Model | ROC-AUC | PR-AUC | Recall | Precision |
|---|---|---|---|---|
| Dummy (prior) | 0.500 | 0.321 | - | - |
| Logistic regression (baseline) | 0.906 | 0.861 | 0.81 | 0.74 |
| Random forest | 0.910 | 0.864 | 0.83 | 0.73 |
| **Gradient boosting (selected)** | 0.912 | 0.871 | 0.84 | 0.72 |

Thresholds were chosen for about 80% recall using cross-validation on the training set only. All dashboard scores are out-of-fold. Tier validation: High 70.7% actual dropout, Medium 18.0%, Low 7.3%.

## Limits
Single institution; no fairness audit; scores are decision support only; SHAP replaced by permutation importance and logistic-regression contributions (used for the per-student reasons); period order (P1-P10) is not chronological.
