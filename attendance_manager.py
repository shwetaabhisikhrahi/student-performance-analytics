from database import get_connection


def add_attendance():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        roll_no = input("Enter Student Roll Number: ")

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
            """SELECT attendance_id FROM attendance
               WHERE student_id = %s""",
            (student["student_id"],)
        )

        existing = cursor.fetchone()

        if existing:
            cursor.execute(
                """UPDATE attendance
                   SET total_classes = %s,
                       attended_classes = %s
                   WHERE student_id = %s""",
                (total, attended, student["student_id"])
            )
        else:
            cursor.execute(
                """INSERT INTO attendance
                   (student_id, total_classes, attended_classes)
                   VALUES (%s, %s, %s)""",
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


def attendance_menu():
    while True:
        print("\n================================")
        print("      ATTENDANCE MANAGEMENT")
        print("================================")
        print("1. Add / Update Attendance")
        print("0. Back to Main Menu")
        print("================================")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            add_attendance()
        elif choice == "0":
            break
        else:
            print("Invalid choice!")


if __name__ == "__main__":
    attendance_menu()

    add_attendance()
