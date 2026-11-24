"""Use the saved model to estimate the failure risk of a current first-year student."""
import joblib
import pandas as pd

import config


def load_saved_model():
    """Load the model and the subject fail rates saved by train_model.py."""
    return joblib.load(config.MODEL_FILE)


def subject_difficulty(saved, history_subject):
    """Historical fail rate of the matching old subject; new subjects get the average."""
    if pd.isna(history_subject):
        return saved["average_fail_rate"]
    return saved["fail_rates"].get(history_subject, saved["average_fail_rate"])


def predict_risks(saved, plan):
    """Risk (0..1) of NOT closing each subject in plan.

    plan needs columns 'projected' and 'history_subject'.
    For each subject the model looks at the student's OTHER subjects, like in training.
    """
    total = plan["projected"].sum()
    count = len(plan)
    all_fails = (plan["projected"] < config.PASS_POINTS).sum()
    risks = []
    for _, row in plan.iterrows():
        own_fail = 1 if row["projected"] < config.PASS_POINTS else 0
        features = pd.DataFrame([{
            "other_avg": (total - row["projected"]) / (count - 1),
            "other_fails": all_fails - own_fail,
            "subject_fail_rate": subject_difficulty(saved, row["history_subject"]),
        }])
        probability = saved["model"].predict_proba(features[saved["features"]])[0][1]
        risks.append(round(float(probability), 3))
    return risks
