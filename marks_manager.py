
from database import get_connection


def get_student(cursor, roll_no):
    cursor.execute(
        "SELECT student_id, name FROM students WHERE roll_no = %s",
        (roll_no,)
    )
    return cursor.fetchone()


def get_valid_marks(max_marks):
    while True:
        try:
            marks = float(
                input(f"Enter marks (out of {max_marks}): ")
            )

            if 0 <= marks <= max_marks:
                return marks

            print(f"Marks must be between 0 and {max_marks}.")

        except ValueError:
            print("Please enter valid numeric marks.")


def add_marks():
    conn = get_connection()

    if conn is None:
        print("Database connection failed.")
        return

    cursor = conn.cursor(dictionary=True)

    try:
        roll_no = input("Enter Student Roll Number: ").strip()
        student = get_student(cursor, roll_no)

        if not student:
            print("Student not found!")
            return

        cursor.execute(
            "SELECT subject_id, subject_name, max_marks FROM subjects"
        )
        subjects = cursor.fetchall()

        if not subjects:
            print("No subjects found!")
            return

        for subject in subjects:
            cursor.execute(
                """SELECT mark_id FROM marks
                   WHERE student_id = %s AND subject_id = %s""",
                (student["student_id"], subject["subject_id"])
            )

            if cursor.fetchone():
                print(f"{subject['subject_name']}: Marks already exist.")
                continue

            print(f"\nSubject: {subject['subject_name']}")
            marks = get_valid_marks(float(subject["max_marks"]))

            cursor.execute(
                """INSERT INTO marks
                   (student_id, subject_id, marks_obtained)
                   VALUES (%s, %s, %s)""",
                (student["student_id"], subject["subject_id"], marks)
            )

        conn.commit()
        print("\nMarks processed successfully!")

    except Exception as e:
        conn.rollback()
        print("Error:", e)

    finally:
        cursor.close()
        conn.close()


def view_marks():
    conn = get_connection()

    if conn is None:
        print("Database connection failed.")
        return

    cursor = conn.cursor(dictionary=True)

    try:
        roll_no = input("Enter Student Roll Number: ").strip()
        student = get_student(cursor, roll_no)

        if not student:
            print("Student not found!")
            return

        cursor.execute(
            """SELECT sub.subject_name, m.marks_obtained,
                      sub.max_marks
               FROM marks m
               JOIN subjects sub ON m.subject_id = sub.subject_id
               WHERE m.student_id = %s
               ORDER BY sub.subject_name""",
            (student["student_id"],)
        )

        records = cursor.fetchall()

        if not records:
            print("No marks found for this student.")
            return

        print("\n===== STUDENT MARKS =====")
        print("Student:", student["name"])
        print("Roll No:", roll_no)

        for record in records:
            print(
                f"{record['subject_name']}: "
                f"{record['marks_obtained']}/"
                f"{record['max_marks']}"
            )

    except Exception as e:
        print("Error:", e)

    finally:
        cursor.close()
        conn.close()


def update_marks():
    conn = get_connection()

    if conn is None:
        print("Database connection failed.")
        return

    cursor = conn.cursor(dictionary=True)

    try:
        roll_no = input("Enter Student Roll Number: ").strip()
        student = get_student(cursor, roll_no)

        if not student:
            print("Student not found!")
            return

        cursor.execute(
            """SELECT m.mark_id, sub.subject_name,
                      m.marks_obtained, sub.max_marks
               FROM marks m
               JOIN subjects sub ON m.subject_id = sub.subject_id
               WHERE m.student_id = %s
               ORDER BY sub.subject_name""",
            (student["student_id"],)
        )

        records = cursor.fetchall()

        if not records:
            print("No marks available to update.")
            return

        print("\n===== SELECT SUBJECT =====")

        for i, record in enumerate(records, start=1):
            print(
                f"{i}. {record['subject_name']} "
                f"({record['marks_obtained']}/{record['max_marks']})"
            )

        try:
            choice = int(input("Enter subject number: "))

            if not 1 <= choice <= len(records):
                print("Invalid choice!")
                return

        except ValueError:
            print("Please enter a valid number.")
            return

        selected = records[choice - 1]

        print(f"\nUpdating {selected['subject_name']}")
        new_marks = get_valid_marks(float(selected["max_marks"]))

        cursor.execute(
            "UPDATE marks SET marks_obtained = %s WHERE mark_id = %s",
            (new_marks, selected["mark_id"])
        )

        conn.commit()
        print("Marks updated successfully!")

    except Exception as e:
        conn.rollback()
        print("Error:", e)

    finally:
        cursor.close()
        conn.close()


def delete_marks():
    conn = get_connection()

    if conn is None:
        print("Database connection failed.")
        return

    cursor = conn.cursor(dictionary=True)

    try:
        roll_no = input("Enter Student Roll Number: ").strip()
        student = get_student(cursor, roll_no)

        if not student:
            print("Student not found!")
            return

        cursor.execute(
            """SELECT m.mark_id, sub.subject_name
               FROM marks m
               JOIN subjects sub ON m.subject_id = sub.subject_id
               WHERE m.student_id = %s
               ORDER BY sub.subject_name""",
            (student["student_id"],)
        )

        records = cursor.fetchall()

        if not records:
            print("No marks found for this student.")
            return

        print("\n===== DELETE MARKS =====")
        print("1. Delete marks of one subject")
        print("2. Delete all marks of this student")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            for i, record in enumerate(records, start=1):
                print(f"{i}. {record['subject_name']}")

            try:
                subject_choice = int(input("Select subject number: "))

                if not 1 <= subject_choice <= len(records):
                    print("Invalid choice!")
                    return

            except ValueError:
                print("Please enter a valid number.")
                return

            selected = records[subject_choice - 1]

            confirm = input(
                f"Delete {selected['subject_name']} marks? (yes/no): "
            ).strip().lower()

            if confirm == "yes":
                cursor.execute(
                    "DELETE FROM marks WHERE mark_id = %s",
                    (selected["mark_id"],)
                )
                conn.commit()
                print("Subject marks deleted successfully!")
            else:
                print("Deletion cancelled.")

        elif choice == "2":
            confirm = input(
                f"Delete ALL marks of {student['name']}? (yes/no): "
            ).strip().lower()

            if confirm == "yes":
                cursor.execute(
                    "DELETE FROM marks WHERE student_id = %s",
                    (student["student_id"],)
                )
                conn.commit()
                print("All student marks deleted successfully!")
            else:
                print("Deletion cancelled.")

        else:
            print("Invalid choice!")

    except Exception as e:
        conn.rollback()
        print("Error:", e)

    finally:
        cursor.close()
        conn.close()


def marks_menu():
    while True:
        print("\n================================")
        print("       MARKS MANAGEMENT")
        print("================================")
        print("1. Add Marks")
        print("2. View Marks")
        print("3. Update Marks")
        print("4. Delete Marks")
        print("5. Exit")
        print("================================")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            add_marks()
        elif choice == "2":
            view_marks()
        elif choice == "3":
            update_marks()
        elif choice == "4":
            delete_marks()
        elif choice == "5":
            print("Exiting Marks Management.")
            break
        else:
            print("Invalid choice! Please try again.")


if __name__ == "__main__":
    marks_menu()
