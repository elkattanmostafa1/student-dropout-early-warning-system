# Student Dropout Early-Warning System (BHN Academy capstone)
One project delivered for both tracks: **AI & Data Science (Path B)** and **Business Intelligence & Analytics**.
**Question:** which students are likely to drop out, as early as possible, and what should the programme manager do about it?
**Data:** real, public, anonymised UCI dataset 697 (4,424 students). Place it at `data/raw/data.csv`.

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
