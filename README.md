# AI Student Performance Predictor

A Streamlit website that helps first-year students see which subjects they risk not closing (score < 18 of 30), the risk of not closing the year, how many points they still need for their goal, and where to spend their study hours.

The failure-risk model is trained on real first-year grades of 683 past students of our university (SE, AD and BM programs).

## Setup (once)

```bash
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

Put the university Excel files into `data/raw/` (they are private and not stored in Git).

## Run (in this order)

```bash
.venv\Scripts\python data_prep.py      # Excel -> data/first_year_long.csv
.venv\Scripts\python explore.py        # charts -> reports/figures/
.venv\Scripts\python train_model.py    # model -> models/model.joblib, models/metrics.json
.venv\Scripts\streamlit run app.py     # website -> http://localhost:8501
```

## Files

| File | Purpose |
|---|---|
| `config.py` | All settings: paths, pass mark, goals, thresholds |
| `data_prep.py` | Cleans the Excel grade files into one long table (student x subject) |
| `explore.py` | Data facts and charts for the report |
| `train_model.py` | Trains and compares Logistic Regression and Random Forest |
| `predictor.py` | Uses the saved model for a new student |
| `planner.py` | Pace, goal, year risk, priorities, advice |
| `app.py` | The Streamlit website |
| `data/subjects_new.csv` | First-year subjects and credits of the new programs (from the 2026 curricula) |
