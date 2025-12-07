# data_processor.py

import pandas as pd
import logging

logger = logging.getLogger(__name__)


def load_input_excel(path):
    try:
        xls = pd.ExcelFile(path)

        df_tt = pd.read_excel(xls, "in_timetable", dtype=str)
        df_course = pd.read_excel(xls, "in_course_roll_mapping", dtype=str)
        df_roll = pd.read_excel(xls, "in_roll_name_mapping", dtype=str)
        df_room = pd.read_excel(xls, "in_room_capacity", dtype=str)

        return df_tt, df_course, df_roll, df_room

    except Exception:
        logger.exception("Failed to read Excel file.")
        raise


def build_attendance_dataframe(path):
    df_tt, df_course, df_roll, df_room = load_input_excel(path)

    # Strip whitespace
    for df in [df_tt, df_course, df_roll, df_room]:
        df.columns = [c.strip() for c in df.columns]

    # Rename based on your Excel file
    df_course = df_course.rename(columns={
        'course_code': 'SubjectCode',
        'rollno': 'Roll'
    })

    df_roll = df_roll.rename(columns={
        'Roll': 'Roll',
        'Name': 'Name'
    })

    # 1️⃣ Expand timetable
    timetable_rows = []
    for _, row in df_tt.iterrows():
        date = str(row["Date"]).split(" ")[0]
        for session in ["Morning", "Evening"]:
            raw = row.get(session, "")
            if pd.isna(raw) or raw == "":
                continue
            subjects = [s.strip() for s in str(raw).split(";") if s.strip()]
            for subject_code in subjects:
                timetable_rows.append([date, session, subject_code])

    df_time = pd.DataFrame(timetable_rows, columns=["Date", "Session", "SubjectCode"])

    # 2️⃣ Merge timetable → course → rolls
    df_full = df_time.merge(df_course[["SubjectCode", "Roll"]], on="SubjectCode", how="left")

    # 3️⃣ Merge roll → names
    df_full = df_full.merge(df_roll[["Roll", "Name"]], on="Roll", how="left")
    df_full["Name"] = df_full["Name"].fillna("(name not found)")

    # 4️⃣ Assign room default since file has no roll-room mapping
    df_full["Room"] = "UNASSIGNED"

    return df_full[["Date", "Session", "Room", "SubjectCode", "Roll", "Name"]]
