
import streamlit as st
from database import get_connection
import pandas as pd
import plotly.express as px


# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="Student Performance Analytics",
    page_icon="📊",
    layout="wide"
)


# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>
.stApp {
    background-color: rgb(241, 251, 246);
}

[data-testid="stDownloadButton"] button,
[data-testid="stDownloadButton"] button p,
[data-testid="stDownloadButton"] button span {
    background-color: rgb(14, 47, 36) !important;
    color: white !important;
}

[data-testid="stDownloadButton"] button:hover,
[data-testid="stDownloadButton"] button:hover p,
[data-testid="stDownloadButton"] button:hover span {
    background-color: #EAF4FF !important;
    color: #263B5A !important;
}

[data-testid="stHeader"] {
    background-color: #EAF4FF !important;
    border-bottom: none !important;
    box-shadow: none !important;
}

.stAppHeader {
    border-bottom: none !important;
    box-shadow: none !important;
}

/* Search Input Styling */

[data-testid="stTextInput"] input {
    background-color: rgb(14, 47, 36) !important;
    color: #263B5A !important;
    border: 1px solid #AFC5E8 !important;
    border-radius: 8px !important;
}

/* Input Focus */

[data-testid="stTextInput"] input:focus {
    border: 2px solid #8298D4 !important;
    box-shadow: none !important;
}

/* Dataframe Container */

[data-testid="stDataFrame"] {
    border: 1px solid #C5D7EF !important;
    border-radius: 10px !important;
}

/* Sidebar styling */
[data-testid="stSidebar"] {
    background-color: #DCEBFA !important;
}

[data-testid="stSidebar"] * {
    color: #263B5A !important;
}

/* Main buttons */
div.stButton > button {
    background-color: #052332 !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    padding: 10px 15px !important;
}

div.stButton > button:hover {
    background-color: #052332bb !important;
    color: white !important;
    border: none !important;
}

/* Input fields */
div[data-testid="stTextInput"] input {
    background-color: white !important;
    color: rgb(14, 47, 36) !important;
    border: 1px solid #8298D4 !important;
    border-radius: 8px !important;
}


</style>""", unsafe_allow_html=True)

# ---------------- COMMON FUNCTIONS ----------------

def get_connection_data(query, params=None):
    conn = get_connection()

    if conn is None:
        st.error("Unable to connect to MySQL database.")
        return pd.DataFrame()

    try:
        return pd.read_sql_query(query, conn, params=params)
    finally:
        conn.close()


def calculate_grade(percentage):
    if pd.isna(percentage):
        return "Not Available"
    elif percentage >= 90:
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
        font=dict(color="#263B5A", size=14),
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


# ---------------- PERFORMANCE DATA ----------------

def get_performance_data(course=None):

    query = """
        SELECT
            s.student_id,
            s.roll_no AS Roll_No,
            s.name AS Student_Name,
            s.course AS Course,
            COALESCE(SUM(m.marks_obtained), 0) AS Total_Marks,
            COALESCE(SUM(sub.max_marks), 0) AS Maximum_Marks
        FROM students s
        LEFT JOIN marks m
            ON s.student_id = m.student_id
        LEFT JOIN subjects sub
            ON m.subject_id = sub.subject_id
    """

    params = None

    if course:
        query += " WHERE s.course = %s "
        params = (course,)

    query += """
        GROUP BY
            s.student_id,
            s.roll_no,
            s.name,
            s.course
        ORDER BY s.roll_no ASC
    """

    df = get_connection_data(query, params)

    if not df.empty:

        df["Percentage"] = (
            df["Total_Marks"] /
            df["Maximum_Marks"].replace(0, float("nan")) * 100
        ).round(2)

        df["Grade"] = df["Percentage"].apply(calculate_grade)

        df["Result"] = df["Percentage"].apply(
            lambda x: (
                "Pass" if x >= 40 else "Fail"
            ) if pd.notna(x) else "Not Available"
        )

    return df


# ---------------- STUDENT DETAIL ----------------

def show_student_details(student):

    st.subheader("🎓 Student Performance Details")

    col1, col2, col3 = st.columns(3)

    col1.metric("Roll Number", student["Roll_No"])
    col2.metric("Student Name", student["Student_Name"])
    col3.metric("Course", student["Course"])

    col1, col2, col3 = st.columns(3)

    percentage = student["Percentage"]

    col1.metric(
        "Percentage",
        f"{percentage:.2f}%" if pd.notna(percentage) else "N/A"
    )

    col2.metric("Grade", student["Grade"])
    col3.metric("Result", student["Result"])

    # Subject-wise marks

    marks_query = """
        SELECT
            sub.subject_name AS Subject,
            m.marks_obtained AS Marks,
            sub.max_marks AS Maximum_Marks
        FROM marks m
        JOIN subjects sub
            ON m.subject_id = sub.subject_id
        WHERE m.student_id = %s
        ORDER BY sub.subject_name
    """

    marks_df = get_connection_data(
        marks_query,
        (int(student["student_id"]),)
    )

    st.write("**Subject-wise Marks**")

    if not marks_df.empty:
        st.dataframe(marks_df, use_container_width=True)
    else:
        st.info("Marks have not been entered for this student yet.")

    # Attendance details

    attendance_query = """
        SELECT
            total_classes,
            attended_classes,
            ROUND(
                attended_classes * 100.0 /
                NULLIF(total_classes, 0), 2
            ) AS Attendance_Percentage
        FROM attendance
        WHERE student_id = %s
    """

    attendance_df = get_connection_data(
        attendance_query,
        (int(student["student_id"]),)
    )

    st.write("**Attendance Details**")

    if not attendance_df.empty:

        attendance = attendance_df.iloc[0]

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Classes", int(attendance["total_classes"]))
        col2.metric("Attended Classes", int(attendance["attended_classes"]))

        attendance_percentage = attendance["Attendance_Percentage"]

        col3.metric(
            "Attendance",
            f"{attendance_percentage:.2f}%"
            if pd.notna(attendance_percentage)
            else "N/A"
        )

    else:
        st.info("Attendance has not been entered yet.")


# ==================================================
#                 MAIN DASHBOARD
# ==================================================


def show_dashboard():

    st.title("📊 Student Performance Analytics")
    st.write("Welcome to the Student Analytics Dashboard!")

    st.success("Dashboard is connected and running!")

    # Overview metrics

    total_students_df = get_connection_data(
        "SELECT COUNT(*) AS total FROM students"
    )

    total_subjects_df = get_connection_data(
        "SELECT COUNT(*) AS total FROM subjects"
    )

    attendance_df = get_connection_data("""
        SELECT ROUND(
            SUM(attended_classes) * 100.0 /
            NULLIF(SUM(total_classes), 0), 2
        ) AS average_attendance
        FROM attendance
    """)

    total_students = int(total_students_df.iloc[0]["total"])
    total_subjects = int(total_subjects_df.iloc[0]["total"])

    average_attendance = attendance_df.iloc[0]["average_attendance"]

    if pd.isna(average_attendance):
        average_attendance = 0

    st.subheader("Project Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Students", total_students)
    col2.metric("Total Subjects", total_subjects)
    col3.metric("Average Attendance", f"{average_attendance}%")
    col4.metric("Project Status", "Active")

    # Course Navigation

    st.divider()
    st.subheader("🎓 Explore Students by Course")
    course_counts = get_connection_data("""
    SELECT course, COUNT(*) AS total
    FROM students
    GROUP BY course
    ORDER BY course
    """)

    if not course_counts.empty:

        for start in range(0, len(course_counts), 3):

            columns = st.columns(3)

            for index, (_, row) in enumerate(
                course_counts.iloc[start:start + 3].iterrows()
            ):

                course_name = row["course"]
                student_count = row["total"]

                with columns[index]:

                    st.button(
                        f"🎓 {course_name} ({student_count} Students)",
                        key=f"course_{start}_{index}",
                        use_container_width=True,
                        on_click=lambda c=course_name: setattr(
                            st.session_state,
                            "navigation",c
                            
                        )
                    )

    else:
        st.info("No courses available.")
       
    # Subject-wise chart
    
    st.divider()
    st.subheader("📊 Subject-wise Marks")
    
    marks_df = get_connection_data("""
        SELECT
        sub.subject_name AS Subject,
        AVG(m.marks_obtained) AS Marks
        FROM marks m
        JOIN subjects sub
        ON m.subject_id = sub.subject_id
        GROUP BY sub.subject_id, sub.subject_name""")

    if not marks_df.empty:
        show_bar_chart(
            marks_df,
            "Subject",
            "Marks",
            "Subject",
            "Average Marks"
        )
    else:
        st.info("No marks available yet.")

    # Overall performance

    st.divider()
    st.subheader("📈 Overall Performance Analysis")

    performance_df = get_performance_data()

    if not performance_df.empty:

        valid_percentages = performance_df["Percentage"].dropna()

        if not valid_percentages.empty:

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Average Percentage",
                f"{valid_percentages.mean():.2f}%"
            )

            col2.metric(
                "Highest Percentage",
                f"{valid_percentages.max():.2f}%"
            )

            col3.metric(
                "Total Marks Obtained",
                f"{performance_df['Total_Marks'].sum():.0f}"
            )

            chart_df = performance_df.dropna(subset=["Percentage"])

            if not chart_df.empty:
                show_bar_chart(
                    chart_df,
                    "Roll_No",
                    "Percentage",
                    "Roll Number",
                    "Percentage (%)"
                )

            top_student = performance_df.loc[
                valid_percentages.idxmax()
            ]

            st.success(
                f"🏆 Top Performer: {top_student['Student_Name']} "
                f"({top_student['Percentage']}%)"
            )

            csv_data = performance_df.to_csv(
                index=False
            ).encode("utf-8")

            st.download_button(
                label="📥 Download Student Report",
                data=csv_data,
                file_name="student_performance_report.csv",
                mime="text/csv"
            )

        else:
            st.info("Student marks are not available yet.")

    else:
        st.info("No students available yet.")


# ==================================================
#                 COURSE STUDENT PAGE
# ==================================================
def go_home():
    st.session_state.navigation = "Dashboard"

def show_course_page(course):

    st.button("← Back to Dashboard",on_click=go_home)
    st.title(f"🎓 {course} Students")
    st.write(f"All students enrolled in {course}.")

    performance_df = get_performance_data(course)

    if performance_df.empty:
        st.info("No students found in this course.")
        return

    # Course summary

    st.metric("Total Students", len(performance_df))

    # Search by roll number

    st.divider()
    st.subheader("🔍 Search Student by Roll Number")

    search_roll = st.text_input(
        "Enter Student Roll Number",
        key=f"search_{course}"
    )

    if search_roll.strip():

        search_result = performance_df[
            performance_df["Roll_No"].astype(str).str.strip()
            == search_roll.strip()
        ]

        if not search_result.empty:

            st.success("Student Found!")

            selected_student = search_result.iloc[0]

            show_student_details(selected_student)

        else:
            st.warning("No student found with this Roll Number.")

    # All course students

    st.divider()
    st.subheader(f"📋 All {course} Students")

    display_columns = [
        "Roll_No",
        "Student_Name",
        "Total_Marks",
        "Maximum_Marks",
        "Percentage",
        "Grade",
        "Result"
    ]

    st.dataframe(
        performance_df[display_columns],
        use_container_width=True,
        hide_index=True,
        height=600
    )

    # Download course report

    csv_data = performance_df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label=f"📥 Download {course} Report",
        data=csv_data,
        file_name=f"{course}_student_report.csv",
        mime="text/csv"
    )
# ==================================================
#                 ATTENDANCE PAGE
# ==================================================

def show_attendance_page():

    st.title("📅 Attendance Management")
    st.write("View attendance records of all students.")

    attendance_df = get_connection_data("""
        SELECT
            s.roll_no AS Roll_No,
            s.name AS Student_Name,
            s.course AS Course,
            COALESCE(a.total_classes, 0) AS Total_Classes,
            COALESCE(a.attended_classes, 0) AS Attended_Classes,
            ROUND(
                a.attended_classes * 100.0 /
                NULLIF(a.total_classes, 0), 2
            ) AS Attendance_Percentage
        FROM students s
        LEFT JOIN attendance a
            ON s.student_id = a.student_id
        ORDER BY s.roll_no ASC
    """)

    if attendance_df.empty:
        st.info("No students available.")
        return

    st.metric("Total Students", len(attendance_df))

    st.divider()
    st.subheader("🔍 Search by Roll Number")

    search_roll = st.text_input(
        "Enter Student Roll Number",
        key="attendance_search"
    )

    if search_roll.strip():

        result = attendance_df[
            attendance_df["Roll_No"].astype(str).str.strip()
            == search_roll.strip()
        ]

        if not result.empty:
            st.success("Student Found!")
            st.dataframe(result, use_container_width=True, hide_index=True)
        else:
            st.warning("Student not found.")

    st.divider()
    st.subheader("📋 All Attendance Records")

    st.dataframe(
        attendance_df,
        use_container_width=True,
        hide_index=True,
        height=600
    )

    csv_data = attendance_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        "📥 Download Attendance Report",
        data=csv_data,
        file_name="attendance_report.csv",
        mime="text/csv"
    )

# ==================================================
#              PERFORMANCE ANALYTICS
# ==================================================

def show_performance_analytics():

    st.title("📈 Performance Analytics")
    st.write("Analyze student performance across all courses.")

    performance_df = get_performance_data()

    if performance_df.empty:
        st.info("No student records available.")
        return

    valid_df = performance_df.dropna(subset=["Percentage"])

    if valid_df.empty:
        st.info("Student marks are not available yet.")
        return

    # Performance overview

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Average Percentage",
        f"{valid_df['Percentage'].mean():.2f}%"
    )

    col2.metric(
        "Highest Percentage",
        f"{valid_df['Percentage'].max():.2f}%"
    )

    col3.metric(
        "Total Marks",
        f"{performance_df['Total_Marks'].sum():.0f}"
    )

    # Performance chart

    st.divider()
    st.subheader("📊 Student-wise Performance")

    show_bar_chart(
        valid_df,
        "Roll_No",
        "Percentage",
        "Roll Number",
        "Percentage (%)"
    )

    # Top performer

    st.divider()
    st.subheader("🏆 Top Performer")

    top_student = valid_df.loc[
        valid_df["Percentage"].idxmax()
    ]

    st.success(
        f"{top_student['Student_Name']} "
        f"({top_student['Roll_No']}) — "
        f"{top_student['Percentage']}%"
    )

    # Performance table

    st.divider()
    st.subheader("📋 Performance Records")

    st.dataframe(
        performance_df,
        use_container_width=True,
        hide_index=True
    )

    # Download report

    csv_data = performance_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        "📥 Download Performance Report",
        data=csv_data,
        file_name="performance_report.csv",
        mime="text/csv"
    )
# ==================================================
#              DYNAMIC SIDEBAR NAVIGATION
# ==================================================

st.sidebar.title("📊 Student Analytics")
st.sidebar.markdown("---")

# Fetch courses automatically from MySQL

course_df = get_connection_data("""
    SELECT DISTINCT course
    FROM students
    ORDER BY course
""")

course_list = course_df["course"].dropna().tolist()

page_options = [
    "Dashboard",
    *course_list,
    "Attendance",
    "Performance Analytics"
]

page = st.sidebar.radio(
    "Navigation",
    page_options,
    key="navigation"
)

st.sidebar.markdown("---")
st.sidebar.caption("Student Performance Analytics System")


# ==================================================
#                  PAGE ROUTING
# ==================================================

if page == "Dashboard":

    show_dashboard()

elif page == "Attendance":

    show_attendance_page()

elif page == "Performance Analytics":

    show_performance_analytics()

elif page in course_list:

    show_course_page(page)

