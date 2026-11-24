# Progress log

## Tue 17 Nov — setup
- Created virtual environment `.venv` and installed libraries from `requirements.txt`.
- Created folders: `data/raw/` (11 Excel files, not pushed to GitHub), `models/`, `reports/figures/`.
- Added `.gitignore`, `requirements.txt`, `PLAN_WEEK_RU.md`, `CLAUDE.md`, `data/subjects_new.csv`.

## Tue 24 Nov — whole project written (A decided: code first, then study)
- Code: `config.py`, `data_prep.py`, `explore.py`, `train_model.py`, `predictor.py`, `planner.py`, `app.py` (~540 lines). Everything runs; the website was checked in a browser.
- Data: 683 students, 6607 grades, 9.9% fails, 29% of students fail at least one first-year subject.
- Model: Random Forest chosen (recall 0.922, accuracy 0.852); Logistic Regression 0.875 / 0.861.
- Fixes found while testing (good stories for the defense):
  - BM electives: 0 = "not chosen", not "failed";
  - `class_weight="balanced"` inflated risks → removed, threshold 10% instead;
  - the model ignored the subject's own points → added `adjust_risk_with_pace`.
- Docs: `LEARNING_NOTES_RU.md`, `QUESTIONS_BANK.md` (53 questions), `C_DEFENSE_KIT_RU.md`, `REPORT.md` (facts per section), `README.md`.

## Next
1. A: commit + publish the private repo in GitHub Desktop; send B and C the Excel files privately (they are not in Git).
2. Everyone: read the big picture in `LEARNING_NOTES_RU.md`, then your own files.
3. Sessions with Opus (while the subscription lasts): mock defense by `QUESTIONS_BANK.md`, one file per session.
4. Write `REPORT.md` in your own words; add screenshots.
5. Check C orally with `C_DEFENSE_KIT_RU.md`.
