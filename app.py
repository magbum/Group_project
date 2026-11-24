"""Streamlit website for first-year students.

Run:  streamlit run app.py
"""
import json

import pandas as pd
import streamlit as st

import config
import planner
import predictor

st.set_page_config(page_title="Student Performance Predictor", layout="wide")


def ask_settings():
    """Sidebar: program, goal and study hours chosen by the student."""
    subjects = pd.read_csv(config.NEW_SUBJECTS_FILE)
    st.sidebar.header("Your settings")
    program = st.sidebar.selectbox("Study program", subjects["program"].unique())
    goal_name = st.sidebar.selectbox("Goal in every subject", list(config.GOALS) + ["Custom"])
    if goal_name == "Custom":
        goal = st.sidebar.slider("Custom goal (points)", config.PASS_POINTS, config.MAX_POINTS, 22)
    else:
        goal = config.GOALS[goal_name]
    weekly_hours = st.sidebar.slider("Extra study hours per week", 1, 40, 15)
    program_subjects = subjects[subjects["program"] == program].reset_index(drop=True)
    return program_subjects, goal, weekly_hours


def ask_points(program_subjects):
    """Editable table: the student types current points and the maximum possible so far."""
    start = program_subjects[["subject", "credits"]].copy()
    start["points_now"] = 10.0
    start["max_now"] = 15.0
    st.subheader("1. Your points so far")
    st.caption("points_now = points you have; max_now = points that were possible until today.")
    edited = st.data_editor(start, disabled=["subject", "credits"], hide_index=True)
    edited["history_subject"] = program_subjects["history_subject"]
    return edited


def input_errors(plan):
    """List of problems in what the student typed (empty list = all good)."""
    errors = []
    if (plan["max_now"] <= 0).any():
        errors.append("max_now must be bigger than 0.")
    if (plan["max_now"] > config.MAX_POINTS).any():
        errors.append(f"max_now cannot be more than {config.MAX_POINTS}.")
    if (plan["points_now"] > plan["max_now"]).any() or (plan["points_now"] < 0).any():
        errors.append("points_now must be between 0 and max_now.")
    return errors


def make_plan(plan, goal, weekly_hours):
    """Run all calculations: pace and goal -> model risk -> priorities."""
    saved = predictor.load_saved_model()
    plan = planner.add_pace_and_goal(plan, goal)
    plan["risk"] = predictor.predict_risks(saved, plan)
    plan = planner.adjust_risk_with_pace(plan)
    risk_of_year = planner.year_risk(plan["risk"])
    plan = planner.add_priorities(plan, weekly_hours)
    return plan, risk_of_year


def risk_level(risk):
    """Turn a probability into a word for the table."""
    if risk >= config.RISK_HIGH:
        return "High"
    if risk >= config.RISK_THRESHOLD:
        return "Medium"
    return "Low"


def show_results(plan, risk_of_year, goal):
    """Risk table, year risk, priorities chart and advice."""
    st.subheader("2. Your risks")
    col1, col2 = st.columns(2)
    col1.metric("Risk of NOT closing the year", f"{risk_of_year * 100:.0f}%")
    col2.metric("Subjects at risk", int((plan["risk"] >= config.RISK_THRESHOLD).sum()))
    table = plan[["subject", "credits", "projected", "risk", "need_for_goal",
                  "points_left", "hours_per_week"]].copy()
    table["risk_level"] = plan["risk"].apply(risk_level)
    table["risk"] = (table["risk"] * 100).round(1).astype(str) + "%"
    st.dataframe(table, hide_index=True)
    st.subheader("3. Where to spend your study hours")
    st.bar_chart(plan.set_index("subject")["hours_per_week"])
    st.subheader("4. Advice for you")
    for line in planner.recommendations(plan, risk_of_year, goal):
        st.write("- " + line)


def show_about():
    """Explain the data and the model quality."""
    with open(config.METRICS_FILE) as file:
        metrics = json.load(file)
    st.write("Trained on real first-year grades of 683 past students (SE, AD, BM programs).")
    st.write(f"Chosen model: **{metrics['chosen']}**. A subject is 'at risk' when the "
             f"probability is at least {metrics['risk_threshold'] * 100:.0f}%.")
    st.dataframe(pd.DataFrame(metrics["results"]).T)
    st.image("reports/figures/fail_rate_by_subject.png")      # made by explore.py
    st.image("reports/figures/closed_year_by_program.png")


st.title("AI Student Performance Predictor")
tab_plan, tab_about = st.tabs(["My study plan", "About the model"])
with tab_plan:
    subjects_of_program, chosen_goal, hours = ask_settings()
    if (subjects_of_program["degree"] == "master").any():
        st.warning("This is a master's program. The model was trained on bachelor first-year students.")
    student_plan = ask_points(subjects_of_program)
    problems = input_errors(student_plan)
    if problems:
        for problem in problems:
            st.error(problem)
    else:
        final_plan, year_risk_value = make_plan(student_plan, chosen_goal, hours)
        show_results(final_plan, year_risk_value, chosen_goal)
with tab_about:
    show_about()
