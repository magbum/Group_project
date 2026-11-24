"""All project settings in one place: paths, university rules, goals."""

# --- Files ---
RAW_FOLDER = "data/raw/"
LONG_TABLE_FILE = "data/first_year_long.csv"
NEW_SUBJECTS_FILE = "data/subjects_new.csv"
MODEL_FILE = "models/model.joblib"
METRICS_FILE = "models/metrics.json"

# Grade files: (file name, sheet number, program)
GRADE_FILES = [
    ("SE.xlsx", 0, "SE"),
    ("SE2.xlsx", 0, "SE"),
    ("SE,AD.xlsx", 0, "SE"),
    ("SE,AD.xlsx", 1, "AD"),
    ("AD.xlsx", 0, "AD"),
    ("AD2.xlsx", 0, "AD"),
    ("BM.xlsx", 0, "BM"),
    ("BM2.xlsx", 0, "BM"),
]
HEADER_ROW = 2  # rows 0-1: years and credits, row 2: column names

# Same subject has different names in different files -> one common name
SUBJECT_RENAMES = {
    "English language": "English",
    "Computer science": "ICT",
    "New History of Uzbekistan": "History of Uzbekistan",
    "New history of Uzbekistan": "History of Uzbekistan",
    "Religious studies": "Religious study",
    "Religiois studies": "Religious study",
    "Cross0Cultural Communications": "Cross-Cultural Communications",
}

# BM electives (choose 2 of 3): here 0 means "did not choose", not "failed"
ELECTIVES = ["Cross-Cultural Communications", "Web Development", "Economics"]

# --- University rules ---
MAX_POINTS = 30      # maximum points in one subject
PASS_POINTS = 18     # below this the subject is not closed
YEAR_CREDITS = 60    # credits needed to close a year

# --- App and model ---
GOALS = {"Automat (18)": 18, "Good (24)": 24, "Excellent (28)": 28}
RANDOM_STATE = 42    # same random split on every run
RISK_THRESHOLD = 0.10  # "at risk" = above the average fail rate (about 10%)
RISK_HIGH = 0.30       # high risk level in the app
