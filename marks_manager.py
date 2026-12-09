
from database import get_connection



def add_marks():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        roll_no = input("Enter Student Roll Number: ")

        # Check student
        cursor.execute(
            "SELECT student_id FROM students WHERE roll_no = %s",
            (roll_no,)
        )
        student = cursor.fetchone()

        if not student:
            print("Student not found!")
            return

        # Get all subjects
        cursor.execute(
            "SELECT subject_id, subject_name, max_marks FROM subjects"
        )
        subjects = cursor.fetchall()

        if not subjects:
            print("No subjects found!")
            return

        print("\n===== ENTER STUDENT MARKS =====")

        for subject in subjects:

            subject_name = subject["subject_name"]
            subject_id = subject["subject_id"]
            max_marks = float(subject["max_marks"])

            # Check existing marks
            cursor.execute(
                """SELECT mark_id FROM marks
                   WHERE student_id = %s AND subject_id = %s""",
                (student["student_id"], subject_id)
            )

            if cursor.fetchone():
                print(f"\nMarks already exist for {subject_name}. Skipping...")
                continue

            # Take marks input
            while True:
                try:
                    marks = float(
                        input(f"\nEnter marks for {subject_name} (out of {max_marks}): ")
                    )

                    if marks < 0 or marks > max_marks:
                        print("Invalid marks! Please enter again.")
                        continue

                    break

                except ValueError:
                    print("Please enter valid numeric marks.")

            # Insert marks
            cursor.execute(
                """INSERT INTO marks
                   (student_id, subject_id, marks_obtained)
                   VALUES (%s, %s, %s)""",
                (student["student_id"], subject_id, marks)
            )

        conn.commit()
        print("\nAll available subject marks processed successfully!")

    except Exception as e:
        conn.rollback()
        print("Error:", e)

    finally:
        cursor.close()
        conn.close()


def view_marks():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        roll_no = input("Enter Student Roll Number: ")

        query = """
            SELECT
                s.name,
                s.roll_no,
                sub.subject_name,
                m.marks_obtained,
                sub.max_marks
            FROM marks m
            JOIN students s
                ON m.student_id = s.student_id
            JOIN subjects sub
                ON m.subject_id = sub.subject_id
            WHERE s.roll_no = %s
        """

        cursor.execute(query, (roll_no,))
        records = cursor.fetchall()

        if records:
            print("\n===== STUDENT MARKS =====")
            print("Student:", records[0]["name"])
            print("Roll No:", records[0]["roll_no"])

            for record in records:
                print(
                    f'{record["subject_name"]}: '
                    f'{record["marks_obtained"]}/'
                    f'{record["max_marks"]}'
                )
        else:
            print("No marks found for this student.")

    except Exception as e:
        print("Error:", e)

    finally:
        cursor.close()
        conn.close()


if __name__ == "__main__":

    add_marks()