"""Explore the first-year data and save charts for the report.

Run:  python explore.py   ->  prints facts, saves PNG files to reports/figures/
"""
import matplotlib
import matplotlib.pyplot as plt
import pandas as pd

import config

matplotlib.use("Agg")  # draw into files, no window needed
FIGURES = "reports/figures/"


def print_facts(table):
    """Print the key numbers about the data."""
    per_student = table.groupby("student_id")["failed"].sum()
    print("Students:", table["student_id"].nunique(), "| grades:", len(table))
    print("Share of failed grades:", round(table["failed"].mean(), 3))
    print("Students with at least one failed subject:", round((per_student > 0).mean(), 3))
    print("Average score:", round(table["score"].mean(), 1))


def plot_fail_rate_by_subject(table):
    """Bar chart: % of students who did not close each subject (top 12)."""
    fail_rate = table.groupby("subject")["failed"].mean().sort_values(ascending=False).head(12)
    plt.figure(figsize=(9, 5))
    (fail_rate * 100).plot(kind="barh", color="indianred")
    plt.gca().invert_yaxis()
    plt.xlabel("% of students with score < 18")
    plt.title("Hardest first-year subjects")
    plt.tight_layout()
    plt.savefig(FIGURES + "fail_rate_by_subject.png")
    plt.close()


def plot_average_distribution(table):
    """Histogram of each student's first-year average score."""
    averages = table.groupby("student_id")["score"].mean()
    plt.figure(figsize=(8, 5))
    plt.hist(averages, bins=20, color="steelblue", edgecolor="white")
    plt.axvline(config.PASS_POINTS, color="red", linestyle="--", label="Pass line (18)")
    plt.xlabel("First-year average score (0-30)")
    plt.ylabel("Number of students")
    plt.legend()
    plt.tight_layout()
    plt.savefig(FIGURES + "average_distribution.png")
    plt.close()


def plot_closed_year_by_program(table):
    """Bar chart: % of students who closed ALL first-year subjects, per program."""
    per_student = table.groupby(["program", "student_id"])["failed"].sum().reset_index()
    per_student["closed_year"] = per_student["failed"] == 0
    closed = per_student.groupby("program")["closed_year"].mean() * 100
    plt.figure(figsize=(6, 4))
    closed.plot(kind="bar", color="seagreen")
    plt.ylabel("% closed the first year")
    plt.ylim(0, 100)
    plt.xticks(rotation=0)
    plt.tight_layout()
    plt.savefig(FIGURES + "closed_year_by_program.png")
    plt.close()


if __name__ == "__main__":
    data = pd.read_csv(config.LONG_TABLE_FILE)
    print_facts(data)
    plot_fail_rate_by_subject(data)
    plot_average_distribution(data)
    plot_closed_year_by_program(data)
    print("Charts saved to", FIGURES)
