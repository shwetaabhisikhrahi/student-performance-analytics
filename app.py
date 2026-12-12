
import streamlit as st
from database import get_connection
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Student Performance Analytics",
    page_icon="📊",
    layout="wide"
)
st.markdown("""
<style>
.stApp {
    background-color: #EAF4FF;
    color: #263B5A;
}

h1, h2, h3 {
    color: #536DAB !important;
}

p, label, span {
    color: #354B68;
}
.stAlert p {
    color: #FFFFFF !important;
}
[data-testid="stDownloadButton"] button,
[data-testid="stDownloadButton"] button p,
[data-testid="stDownloadButton"] button span {
    color: white !important;
}

[data-testid="stDownloadButton"] button:hover,
[data-testid="stDownloadButton"] button:hover p,
[data-testid="stDownloadButton"] button:hover span {
    color: #263B5A !important;
}

</style>
""", unsafe_allow_html=True)

def show_bar_chart(data, x_col, y_col, x_title, y_title):

    fig = px.bar(
        data,
        x=x_col,
        y=y_col,
        color_discrete_sequence=["#8298D4"]
    )

    fig.update_layout(
        plot_bgcolor="#F5F8FF",
        paper_bgcolor="#EAF4FF",

        font=dict(
            color="#263B5A",
            size=14
        ),

        xaxis=dict(
            title=x_title,
            tickfont=dict(color="#263B5A", size=13),
            title_font=dict(color="#263B5A", size=16),
            fixedrange=True
        ),

        yaxis=dict(
            title=y_title,
            range=[0, 100],
            tickfont=dict(color="#263B5A", size=14),
            title_font=dict(color="#263B5A", size=16),
            fixedrange=True
        )
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"scrollZoom": False}
    )

# Fetch real database counts
conn = get_connection()
cursor = conn.cursor()

cursor.execute("SELECT COUNT(*) FROM students")
total_students = cursor.fetchone()[0]

cursor.execute("SELECT COUNT(*) FROM subjects")
total_subjects = cursor.fetchone()[0]
cursor.execute("""
    SELECT
        ROUND(
            SUM(attended_classes) * 100.0 /
            NULLIF(SUM(total_classes), 0), 2
        )
    FROM attendance
""")

average_attendance = cursor.fetchone()[0]

if average_attendance is None:
    average_attendance = 0
cursor.close()
conn.close()

# Dashboard
st.title("📊 Student Performance Analytics")
st.write("Welcome to the Student Analytics Dashboard!")

st.success("Dashboard is connected and running!")

st.subheader("Project Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Students", total_students)
col2.metric("Total Subjects", total_subjects)
col3.metric("Average Attendance", f"{average_attendance}%")
col4.metric("Project Status", "Active")

st.subheader("📊 Subject-wise Marks")

conn = get_connection()

marks_df = pd.read_sql("""
    SELECT
        sub.subject_name AS Subject,
        AVG(m.marks_obtained) AS Marks
    FROM marks m
    JOIN subjects sub
    ON m.subject_id = sub.subject_id
    GROUP BY sub.subject_id, sub.subject_name
""", conn)

conn.close()

if not marks_df.empty:
    if not marks_df.empty:
        show_bar_chart(
                marks_df,
                "Subject",
                "Marks",
                "Subject",
                "Marks"
            )
else:
    st.info("No marks available yet.")

# Student Performance Analysis

st.subheader("🎓 Student Performance Analysis")

conn = get_connection()

performance_df = pd.read_sql("""
    SELECT
        s.roll_no AS Roll_No,
        s.name AS Student_Name,
        SUM(m.marks_obtained) AS Total_Marks,
        SUM(sub.max_marks) AS Maximum_Marks
    FROM students s
    JOIN marks m ON s.student_id = m.student_id
    JOIN subjects sub ON m.subject_id = sub.subject_id
    GROUP BY s.student_id, s.roll_no, s.name
    ORDER BY s.roll_no ASC
""", conn)

conn.close()

if not performance_df.empty:

    performance_df["Percentage"] = (
        performance_df["Total_Marks"] /
        performance_df["Maximum_Marks"] * 100
    ).round(2)

    def calculate_grade(percentage):
        if percentage >= 90:
            return "A+"
        elif percentage >= 80:
            return "A"
        elif percentage >= 70:
            return "B"
        elif percentage >= 60:
            return "C"
        elif percentage >= 40:
            return "D"
        else:
            return "F"

    performance_df["Grade"] = (
        performance_df["Percentage"].apply(calculate_grade)
    )
    performance_df["Result"] = performance_df["Percentage"].apply(
    lambda x: "Pass" if x >= 40 else "Fail"
    )

    # Performance Summary Cards

    avg_percentage = performance_df["Percentage"].mean()
    highest_percentage = performance_df["Percentage"].max()
    total_marks_obtained = performance_df["Total_Marks"].sum()

    col1, col2, col3 = st.columns(3)

    col1.metric("Average Percentage", f"{avg_percentage:.2f}%")
    col2.metric("Highest Percentage", f"{highest_percentage:.2f}%")
    col3.metric("Total Marks Obtained", f"{total_marks_obtained:.0f}")

    st.dataframe(performance_df, use_container_width=True)
    
    # Search Student by Roll Number

    st.subheader("🔍 Search Student")

    search_roll = st.text_input("Enter Student Roll Number")

    if search_roll:
        search_result = performance_df[
        performance_df["Roll_No"].astype(str).str.strip()== search_roll.strip()
        ]

        if not search_result.empty:
            st.success("Student Found! 🎉")
            st.dataframe(search_result, use_container_width=True)
        else:
            st.warning("No student found with this Roll Number.")

    # Student-wise Performance Comparison

    st.subheader("📊 Student-wise Performance Comparison")

    show_bar_chart(
        performance_df,
        "Student_Name",
        "Percentage",
        "Student Name",
        "Percentage (%)"
    )
    # Top Performing Student

    top_student = performance_df.loc[
        performance_df["Percentage"].idxmax()
    ]

    st.success(
        f"🏆 Top Performer: {top_student['Student_Name']} "
        f"({top_student['Percentage']}%)"
    )

        # Download Performance Report

    csv_data = performance_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="📥 Download Student Report",
        data=csv_data,
        file_name="student_performance_report.csv",
        mime="text/csv"
    )
else:
    st.info("No student marks available yet.")
