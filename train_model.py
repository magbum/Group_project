"""Train the failure-risk model and save it.

One training row = one student x one first-year subject.
Question the model answers: "will this student NOT close this subject (score < 18)?"
Run:  python train_model.py   ->  creates models/model.joblib and models/metrics.json
"""
import json

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, precision_score, recall_score
from sklearn.model_selection import train_test_split

import config

FEATURES = ["other_avg", "other_fails", "subject_fail_rate"]


def split_by_student(table):
    """Put whole students into train or test, so the test has only unseen students."""
    students = list(table["student_id"].unique())
    train_ids, test_ids = train_test_split(students, test_size=0.2, random_state=config.RANDOM_STATE)
    train = table[table["student_id"].isin(train_ids)].copy()
    test = table[table["student_id"].isin(test_ids)].copy()
    return train, test


def subject_fail_rates(train):
    """Share of failed students per subject, learned only from the training part."""
    return train.groupby("subject")["failed"].mean().to_dict()


def add_features(table, fail_rates, average_fail_rate):
    """Describe each row by the student's OTHER subjects and by how hard the subject is."""
    student_sum = table.groupby("student_id")["score"].transform("sum")
    student_count = table.groupby("student_id")["score"].transform("count")
    student_fails = table.groupby("student_id")["failed"].transform("sum")
    table["other_avg"] = (student_sum - table["score"]) / (student_count - 1)
    table["other_fails"] = student_fails - table["failed"]
    table["subject_fail_rate"] = table["subject"].map(fail_rates).fillna(average_fail_rate)
    return table


def evaluate(model, test):
    """Quality on the test part. 'At risk' = probability above config.RISK_THRESHOLD."""
    probabilities = model.predict_proba(test[FEATURES])[:, 1]
    predicted = (probabilities >= config.RISK_THRESHOLD).astype(int)
    actual = test["failed"]
    return {
        "accuracy": round(accuracy_score(actual, predicted), 3),
        "recall": round(recall_score(actual, predicted), 3),
        "precision": round(precision_score(actual, predicted), 3),
        "confusion_matrix": confusion_matrix(actual, predicted).tolist(),
    }


def train_both_models(train, test):
    """Train a simple and a complex model and compare them on the same test data."""
    simple = LogisticRegression(max_iter=1000)
    forest = RandomForestClassifier(n_estimators=200, max_depth=6, random_state=config.RANDOM_STATE)
    simple.fit(train[FEATURES], train["failed"])
    forest.fit(train[FEATURES], train["failed"])
    results = {"LogisticRegression": evaluate(simple, test),
               "RandomForest": evaluate(forest, test)}
    return simple, forest, results


def choose_model(simple, forest, results):
    """Prefer the simpler model unless the forest finds clearly more failing students."""
    recall_gain = results["RandomForest"]["recall"] - results["LogisticRegression"]["recall"]
    if recall_gain > 0.03:
        return forest, "RandomForest"
    return simple, "LogisticRegression"


if __name__ == "__main__":
    data = pd.read_csv(config.LONG_TABLE_FILE)
    train_part, test_part = split_by_student(data)
    rates = subject_fail_rates(train_part)
    average_rate = train_part["failed"].mean()
    train_part = add_features(train_part, rates, average_rate)
    test_part = add_features(test_part, rates, average_rate)

    simple_model, forest_model, all_results = train_both_models(train_part, test_part)
    best_model, best_name = choose_model(simple_model, forest_model, all_results)

    saved = {"model": best_model, "model_name": best_name, "features": FEATURES,
             "fail_rates": rates, "average_fail_rate": average_rate}
    joblib.dump(saved, config.MODEL_FILE)
    with open(config.METRICS_FILE, "w") as file:
        json.dump({"chosen": best_name, "results": all_results,
                   "risk_threshold": config.RISK_THRESHOLD,
                   "train_rows": len(train_part), "test_rows": len(test_part)}, file, indent=2)

    for name, numbers in all_results.items():
        print(name, numbers)
    print("Chosen model:", best_name)
