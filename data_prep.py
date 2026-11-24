"""Turn the university Excel grade files into one long table.

One row of the result = one student x one first-year subject.
Run:  python data_prep.py   ->  creates data/first_year_long.csv
"""
import pandas as pd

import config

# Column names that are not subjects (they are totals, counters or empty)
NOT_SUBJECT_WORDS = ("credits", "average", "subject", "unnamed", "gpa", "for gpa", "group")


def read_sheet(file_name, sheet):
    """Read one Excel sheet; column names are in row config.HEADER_ROW."""
    path = config.RAW_FOLDER + file_name
    return pd.read_excel(path, sheet_name=sheet, header=config.HEADER_ROW)


def first_year_subjects(df):
    """Return subject columns that come before the first-year 'Total Credits' column."""
    subjects = []
    for position, name in enumerate(df.columns):
        name_lower = str(name).strip().lower()
        if position > 1 and name_lower.startswith("total credits"):
            break  # first year ends here
        if position > 1 and not name_lower.startswith(NOT_SUBJECT_WORDS):
            subjects.append(name)
    return subjects


def clean_score(value):
    """Points as a number, 0 for '-' (no grade = not closed), None if the cell is skipped."""
    if pd.isna(value):
        return None  # empty cell or #N/A: student left or never reached this subject
    if str(value).strip() == "-":
        return 0.0
    try:
        points = float(value)
    except ValueError:
        return None  # 'X' (did not choose / exempt) or broken cells like '#REF!'
    return min(points, config.MAX_POINTS)  # a few BM grades are 31-32


def is_real_student(student, total_column):
    """Template rows at the bottom of the files have no total credits."""
    try:
        return float(student[total_column]) > 0
    except (TypeError, ValueError):
        return False


def sheet_to_rows(file_name, sheet, program):
    """Read one sheet and return a list of dictionaries, one per student-subject pair."""
    df = read_sheet(file_name, sheet)
    subjects = first_year_subjects(df)
    total_column = df.columns[1]
    rows = []
    for row_number, student in df.iterrows():
        if not is_real_student(student, total_column):
            continue
        student_id = f"{program}-{file_name}-{sheet}-{row_number}"
        for subject in subjects:
            score = clean_score(student[subject])
            subject_name = config.SUBJECT_RENAMES.get(subject.strip(), subject.strip())
            if score is None:
                continue
            if subject_name in config.ELECTIVES and score == 0:
                continue  # elective that the student did not choose
            rows.append({"student_id": student_id, "program": program,
                         "cohort": file_name, "subject": subject_name, "score": score})
    return rows


def build_long_table():
    """Collect all sheets into one DataFrame and mark failed subjects."""
    all_rows = []
    for file_name, sheet, program in config.GRADE_FILES:
        all_rows.extend(sheet_to_rows(file_name, sheet, program))
    table = pd.DataFrame(all_rows)
    table["failed"] = (table["score"] < config.PASS_POINTS).astype(int)
    return table


if __name__ == "__main__":
    long_table = build_long_table()
    long_table.to_csv(config.LONG_TABLE_FILE, index=False)
    print("Rows:", len(long_table), "| students:", long_table["student_id"].nunique())
    print("Failed share:", round(long_table["failed"].mean(), 3))
    print(long_table.groupby("program")["student_id"].nunique())
