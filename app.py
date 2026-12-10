import streamlit as st
import json
import os
import pandas as pd

st.set_page_config(
    page_title="Student Placement Management System",
    page_icon="🎓",
    layout="wide"
)

FILE = "students.json"

def load_students():
    if os.path.exists(FILE):
        try:
            with open(FILE, "r") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            return []
    return []

def save_students():
    with open(FILE, "w") as f:
        json.dump(students, f, indent=4)

def eligibility(cgpa):
    return "Eligible" if float(cgpa) >= 7.0 else "Not Eligible"

students = load_students()

st.title("🎓 Student Placement Management System")
st.write("Manage student records and placement eligibility.")

total = len(students)
eligible = sum(1 for s in students if float(s.get("cgpa", 0)) >= 7.0)
not_eligible = total - eligible

col1, col2, col3 = st.columns(3)
col1.metric("Total Students", total)
col2.metric("Eligible", eligible)
col3.metric("Not Eligible", not_eligible)

st.divider()

st.header("Register New Student")

with st.form("register_form"):
    name = st.text_input("Student Name")
    course = st.text_input("Course")
    cgpa = st.number_input(
        "CGPA",
        min_value=0.0,
        max_value=10.0,
        step=0.1
    )
    submitted = st.form_submit_button("Register Student")

    if submitted:
        if name.strip() and course.strip():
            students.append({
                "name": name.strip(),
                "course": course.strip(),
                "cgpa": cgpa
            })
            save_students()
            st.success("Student registered successfully!")
            st.rerun()
        else:
            st.error("Please enter the student name and course.")

st.divider()

st.header("Student Records")

search = st.text_input("Search by student name or course")

filtered = [
    s for s in students
    if search.lower() in s.get("name", "").lower()
    or search.lower() in s.get("course", "").lower()
]

if filtered:
    records = []
    for s in filtered:
        records.append({
            "Name": s.get("name", ""),
            "Course": s.get("course", ""),
            "CGPA": s.get("cgpa", 0),
            "Placement": eligibility(s.get("cgpa", 0))
        })

    st.dataframe(records, use_container_width=True)
else:
    st.info("No student records found.")

st.divider()

st.header("Update or Delete Student")

if students:
    selected = st.selectbox(
        "Select a student",
        range(len(students)),
        format_func=lambda i: students[i].get("name", "Unknown")
    )

    student = students[selected]

    with st.form("update_form"):
        new_name = st.text_input(
            "Name",
            value=student.get("name", "")
        )
        new_course = st.text_input(
            "Course",
            value=student.get("course", "")
        )
        new_cgpa = st.number_input(
            "CGPA",
            min_value=0.0,
            max_value=10.0,
            value=float(student.get("cgpa", 0)),
            step=0.1
        )

        update = st.form_submit_button("Update Student")

        if update:
            if new_name.strip() and new_course.strip():
                students[selected] = {
                    "name": new_name.strip(),
                    "course": new_course.strip(),
                    "cgpa": new_cgpa
                }
                save_students()
                st.success("Student updated successfully!")
                st.rerun()
            else:
                st.error("Name and course cannot be empty.")

    if st.button("Delete Selected Student"):
        students.pop(selected)
        save_students()
        st.success("Student deleted successfully!")
        st.rerun()
else:
    st.info("No students available to update or delete.")

st.divider()

st.header("Export Student Records")

if students:
    export_records = [
        {
            "Name": s.get("name", ""),
            "Course": s.get("course", ""),
            "CGPA": s.get("cgpa", 0),
            "Placement": eligibility(s.get("cgpa", 0))
        }
        for s in students
    ]

    csv_data = pd.DataFrame(export_records).to_csv(index=False)

    st.download_button(
        "Download Student Records (CSV)",
        data=csv_data,
        file_name="placement_records.csv",
        mime="text/csv"
    )
else:
    st.info("Register students before exporting records.")