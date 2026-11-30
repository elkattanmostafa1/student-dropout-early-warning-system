# Executive memo: Student dropout early-warning system
**To:** Programme Director | **From:** BI & Data Science team | **Data:** UCI "Predict Students' Dropout and Academic Success" (4,424 students, one Portuguese higher-education institution, public data).

## Bottom line
Using only first-semester information, the model identifies **84% of students who eventually drop out** (recall) with 72% precision (test set, ROC-AUC 0.91). Students placed in the High tier dropped out at **70.7%**, versus **7.3%** in the Low tier. The overall dropout rate is 32.1%. Advisors can start outreach at the end of semester 1 instead of waiting for semester 2.

## What drives risk
1. **Semester-1 pass rate** is the strongest signal: students passing under a third of their units dropped out at 88% (733 students); those passing two-thirds or more dropped out at 12.7%.
2. **Tuition status:** students with fees not up to date and no scholarship dropped out at about 89% (482 students). Scholarship holders with fees paid: 9.3%.
3. **Course:** Nursing has the lowest dropout (15.4%); Equinculture (55.3%), Informatics Engineering (54.1%) and evening Management (50.7%) are highest. (Biofuel Production, 66.7%, has only 12 students.)
4. Age band and semester-1 grade add smaller effects.

## Uncertainty and limits
- The model **missed 46 of 284** test-set dropouts (16%). They looked healthy after semester 1 (average pass rate 82% vs 28% for those caught), so a semester-2 check is needed. A semester-2 model reaches ROC-AUC 0.93.
- 37% of students are flagged High, which is a large outreach load; contact the highest scores first.
- Gradient boosting beat the logistic-regression baseline only slightly (PR-AUC 0.871 vs 0.861), so a simple, explainable model would also be acceptable.
- Single institution; results may not transfer. No fairness audit has been done. Scores support advisor judgement and must not be used to deny support or admission.

## Recommended actions
1. Start semester-1 outreach with High-tier students who also have unpaid fees.
2. Link financial-aid staff and advisors for the fees-plus-low-pass-rate group.
3. Re-score after semester 2; track recall each term; retrain yearly.
4. Audit fairness by gender, age and international status before rollout.
