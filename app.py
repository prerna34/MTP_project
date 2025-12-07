# app.py

import streamlit as st
import logging
from data_processor import build_attendance_dataframe
from generate_pdfs import generate_all_pdfs

logging.basicConfig(filename="attendance.log",
                    level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(message)s")

st.title("Attendance PDF Generator – Excel Version")

file = st.file_uploader("Upload input_data_tt.xlsx", type=["xlsx"])

photos_dir = st.text_input("Photos Folder", "photos")
out_dir = st.text_input("Output PDF Folder", "output_pdfs")

if file:
    st.success("File uploaded!")

    if st.button("Generate PDFs"):
        with open("input_data_tt.xlsx", "wb") as f:
            f.write(file.read())

        df = build_attendance_dataframe("input_data_tt.xlsx")
        generate_all_pdfs(df, photos_dir, out_dir)

        st.success("PDFs generated!")
