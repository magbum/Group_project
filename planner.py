"""Formulas of the study plan: pace, goal, year risk, priorities, advice.

plan = DataFrame with one row per subject:
subject, credits, history_subject, points_now, max_now
"""
import numpy as np

import config


def add_pace_and_goal(plan, goal):
    """Projected final score and how many points are still needed for the goal."""
    plan["pace"] = plan["points_now"] / plan["max_now"]               # 12 of 15 -> 0.8
    plan["projected"] = (plan["pace"] * config.MAX_POINTS).round(1)   # 0.8 -> 24 of 30
    plan["points_left"] = config.MAX_POINTS - plan["max_now"]         # still possible to earn
    plan["need_for_goal"] = (goal - plan["points_now"]).clip(lower=0)
    plan["goal_reachable"] = plan["need_for_goal"] <= plan["points_left"]
    plan["behind_pace"] = plan["projected"] < config.PASS_POINTS
    return plan


def adjust_risk_with_pace(plan):
    """The model only looks at the OTHER subjects, so add this subject's own pace.

    Behind pace: risk is at least the missing part of the pass line, 1 - projected/18.
    If even ALL remaining points cannot reach 18, the subject is surely not closed.
    """
    pace_risk = (1 - plan["projected"] / config.PASS_POINTS).clip(lower=0)
    plan["risk"] = np.maximum(plan["risk"], pace_risk).round(3)
    best_possible = plan["points_now"] + plan["points_left"]
    plan.loc[best_possible < config.PASS_POINTS, "risk"] = 1.0
    return plan


def year_risk(risks):
    """Chance that at least one subject is not closed: 1 - (1-r1)(1-r2)...(1-rn)."""
    chance_all_closed = 1.0
    for risk in risks:
        chance_all_closed = chance_all_closed * (1 - risk)
    return 1 - chance_all_closed


def add_priorities(plan, weekly_hours):
    """priority = credits x risk (x1.5 if behind pace); hours are shared by priority."""
    multiplier = 1 + 0.5 * plan["behind_pace"]
    plan["priority"] = (plan["credits"] * plan["risk"] * multiplier).round(2)
    total_priority = plan["priority"].sum()
    if total_priority == 0:
        plan["hours_per_week"] = 0.0
    else:
        plan["hours_per_week"] = (weekly_hours * plan["priority"] / total_priority).round(1)
    return plan.sort_values("priority", ascending=False)


def recommendations(plan, risk_of_year, goal):
    """Short personal advice built from simple rules."""
    advice = []
    top = plan.iloc[0]
    advice.append(f"Focus first on {top['subject']}: about {top['hours_per_week']} h per week.")
    for _, row in plan.iterrows():
        if row["risk"] >= 1.0:
            advice.append(f"{row['subject']}: 18 is no longer reachable - prepare for the exam session.")
        elif row["behind_pace"]:
            advice.append(f"{row['subject']}: you are behind the pace (projected {row['projected']}/30).")
        elif not row["goal_reachable"]:
            advice.append(f"{row['subject']}: goal {goal} is out of reach, but 18 is still possible.")
    new_subjects = plan[plan["history_subject"].isna()]["subject"].tolist()
    if new_subjects:
        advice.append("No past data for: " + ", ".join(new_subjects) + " - risk uses the average difficulty.")
    if risk_of_year > 0.5:
        advice.append("High risk of not closing the year: talk to your tutor and use office hours.")
    elif risk_of_year < 0.2:
        advice.append("You are on track to close the year - keep the same rhythm.")
    return advice
