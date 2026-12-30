
from database import get_connection


# ---------------- ADD / UPDATE ATTENDANCE ----------------

def add_attendance():

    conn = get_connection()

    if conn is None:
        return

    cursor = conn.cursor(dictionary=True)

    try:
        roll_no = input("Enter Student Roll Number: ").strip()

        cursor.execute(
            "SELECT student_id, name FROM students WHERE roll_no = %s",
            (roll_no,)
        )

        student = cursor.fetchone()

        if not student:
            print("Student not found!")
            return

        total = int(input("Enter Total Classes: "))
        attended = int(input("Enter Attended Classes: "))

        if total <= 0 or attended < 0 or attended > total:
            print("Invalid attendance details!")
            return

        cursor.execute(
            "SELECT attendance_id FROM attendance WHERE student_id = %s",
            (student["student_id"],)
        )

        existing = cursor.fetchone()

        if existing:
            cursor.execute(
                """
                UPDATE attendance
                SET total_classes = %s,
                    attended_classes = %s
                WHERE student_id = %s
                """,
                (total, attended, student["student_id"])
            )
        else:
            cursor.execute(
                """
                INSERT INTO attendance
                (student_id, total_classes, attended_classes)
                VALUES (%s, %s, %s)
                """,
                (student["student_id"], total, attended)
            )

        conn.commit()
        print("Attendance saved successfully!")

    except ValueError:
        print("Please enter valid whole numbers.")

    except Exception as e:
        print("Error:", e)

    finally:
        cursor.close()
        conn.close()


# ---------------- VIEW ATTENDANCE ----------------

def view_attendance():

    conn = get_connection()

    if conn is None:
        return

    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT
                s.roll_no,
                s.name,
                s.course,
                a.total_classes,
                a.attended_classes,
                ROUND(
                    a.attended_classes * 100.0 /
                    NULLIF(a.total_classes, 0), 2
                ) AS attendance_percentage
            FROM students s
            JOIN attendance a
                ON s.student_id = a.student_id
            ORDER BY s.roll_no ASC
            """
        )

        records = cursor.fetchall()

        if not records:
            print("No attendance records found!")
            return

        print("\n============== ATTENDANCE RECORDS ==============")

        for record in records:
            print("-----------------------------------------------")
            print("Roll Number:", record["roll_no"])
            print("Name:", record["name"])
            print("Course:", record["course"])
            print("Total Classes:", record["total_classes"])
            print("Attended Classes:", record["attended_classes"])
            print("Attendance:", f'{record["attendance_percentage"]}%')

        print("-----------------------------------------------")

    except Exception as e:
        print("Error:", e)

    finally:
        cursor.close()
        conn.close()


# ---------------- SEARCH ATTENDANCE ----------------

def search_attendance():

    conn = get_connection()

    if conn is None:
        return

    cursor = conn.cursor(dictionary=True)

    try:
        roll_no = input("Enter Student Roll Number: ").strip()

        cursor.execute(
            """
            SELECT
                s.roll_no,
                s.name,
                s.course,
                a.total_classes,
                a.attended_classes,
                ROUND(
                    a.attended_classes * 100.0 /
                    NULLIF(a.total_classes, 0), 2
                ) AS attendance_percentage
            FROM students s
            JOIN attendance a
                ON s.student_id = a.student_id
            WHERE s.roll_no = %s
            """,
            (roll_no,)
        )

        record = cursor.fetchone()

        if record:
            print("\n========== ATTENDANCE DETAILS ==========")
            print("Roll Number:", record["roll_no"])
            print("Name:", record["name"])
            print("Course:", record["course"])
            print("Total Classes:", record["total_classes"])
            print("Attended Classes:", record["attended_classes"])
            print("Attendance:", f'{record["attendance_percentage"]}%')
            print("========================================")

        else:
            print("No attendance record found for this Roll Number!")

    except Exception as e:
        print("Error:", e)

    finally:
        cursor.close()
        conn.close()


# ---------------- ATTENDANCE MENU ----------------

def attendance_menu():

    while True:
        print("\n================================")
        print("      ATTENDANCE MANAGEMENT")
        print("================================")
        print("1. Add / Update Attendance")
        print("2. View All Attendance")
        print("3. Search Attendance")
        print("0. Back to Main Menu")
        print("================================")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            add_attendance()

        elif choice == "2":
            view_attendance()

        elif choice == "3":
            search_attendance()

        elif choice == "0":
            break

        else:
            print("Invalid choice!")


if __name__ == "__main__":
    attendance_menu()
