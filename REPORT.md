# AI Student Performance Predictor — Project Report

> **How to use this file:** each section has the facts (bullets). Turn them into sentences **in your own words**. The teacher will ask about anything written here, so write only what you understand. Who writes what: A — 1, 5, 6, 8; B — 3, 4; C — 2; everyone — 7, 9.

## 1. Introduction (A)
- Problem: about 29% of our first-year students do not close at least one subject (score < 18 of 30); they find out too late, at the exam session.
- Goal: a tool that a first-year student uses during the semester to see risks early and plan study time.
- Five features: study goal selection, use of previous academic performance, failure risk prediction, personalized recommendations, subject priority.

## 2. Dataset (C)
- Source: university Excel files with first-year grades of past students, programs SE (419 students), AD (142), BM (122) — 683 students, 6607 grades. No names.
- Scale: 0–30 per subject, pass = 18; a year = 60 credits.
- New programs (AI, Cybersecurity, Computer Engineering, Data Science): first-year subjects and credits from the 2026 curricula → `data/subjects_new.csv`.
- Note: the Data Science curriculum is a master's program.

## 3. Data preparation (B)
- Read 8 sheets with pandas; keep only first-year subject columns (before the first "Total Credits" column).
- Cell codes: `X` = not chosen → skipped; `-` = no grade → 0 (not closed); `#N/A` = left/not reached → skipped; scores above 30 cut to 30.
- Unified subject names (e.g., "Religiois studies" → "Religious study").
- BM electives (choose 2 of 3): 0 means "not chosen", not "failed".
- Result: long table, one row = one student × one subject; `failed = score < 18`.
- Facts: 9.9% of grades are fails; average score 20.3; hardest subjects: Web Development 25%, Religious study 18%, Philosophy 18%, Elementary Statistics 17%. Insert `reports/figures/*.png`.

## 4. Model (B)
- Task: classification — will the student NOT close this subject?
- Features: average of the student's other subjects, number of other failed subjects, historical fail rate of the subject (average fail rate for subjects without history).
- Why not the subject's own score: it directly defines the answer (data leakage).
- Split by student: 80% train, 20% test (5294 / 1313 rows); `random_state = 42`.
- "At risk" if probability ≥ 10% (the average fail rate).
- Results:

| Model | Accuracy | Recall | Precision |
|---|---|---|---|
| Logistic Regression | 0.861 | 0.875 | 0.403 |
| Random Forest (chosen) | 0.852 | 0.922 | 0.391 |

- Choice rule: the simpler model unless the forest finds clearly more failing students (+0.03 recall). Random Forest found 118 of 128 fails (10 missed) vs 112 (16 missed).
- Removed `class_weight="balanced"`, because it inflated probabilities; now the mean predicted risk (9.5%) matches the real rate (9.7%).

## 5. Application (A)
- Streamlit website; the student picks a program, a goal and weekly study hours, then types points so far and points possible so far for each subject.
- Insert screenshots of: input table, risk table, hours chart, advice, "About the model" tab.
- Map of the five features to the screen (see table in `LEARNING_NOTES_RU.md`, section 7).

## 6. Recommendation and priority logic (A)
- Pace: projected = points_now / max_now × 30.
- Points needed for the goal = goal − points_now; reachable if ≤ 30 − max_now.
- Risk = max(model risk, 1 − projected/18); 100% if 18 can no longer be reached.
- Year risk = 1 − Π(1 − risk_i) (assumes independent subjects).
- Priority = credits × risk (×1.5 if behind pace); weekly hours shared by priority.
- Six advice rules (list them).

## 7. Limitations and future work (everyone)
- Model trained on SE/AD/BM, used for new programs; new subjects get average difficulty.
- Our data has only final scores, not mid-semester scores → the pace is a simple projection.
- Year-risk formula assumes subjects are independent.
- Future: collect mid-semester scores, attendance (absence limits), and retrain when the new programs have their first graduates.

## 8. Team contributions (A)
- A — website, predictor, charts, report, demo; B — data preparation, model, formulas; C — subject table of the new programs, dataset description, demo of the goal calculator.

## 9. AI use statement (everyone)
- We used an AI assistant (Claude) as a tutor and code assistant; every team member can explain every file.

## 10. References
- University grade files and curricula 2026 (internal).
- pandas, scikit-learn, Streamlit documentation.
