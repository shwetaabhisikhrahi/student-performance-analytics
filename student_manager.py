from database import get_connection

def add_student():
    print("\n--- Student Registration ---")

    roll_no = input("Enter Roll Number: ")
    name = input("Enter Student Name: ")
    course = input("Enter Course: ")

    connection = get_connection()

    if connection:
        cursor = connection.cursor()

        query = """
        INSERT INTO students (roll_no, name, course)
        VALUES (%s, %s, %s)
        """

        values = (roll_no, name, course)

        try:
            cursor.execute(query, values)
            connection.commit()
            print("\nStudent added successfully!")

        except Exception as error:
            connection.rollback()
            print("Error:", error)

        finally:
            cursor.close()
            connection.close()

def view_students():
    connection = get_connection()

    if connection:
        cursor = connection.cursor()

        cursor.execute("SELECT * FROM students")
        students = cursor.fetchall()

        print("\n===== STUDENT RECORDS =====")

        if students:
            for student in students:
                print(f"""
Student ID: {student[0]}
Roll No: {student[1]}
Name: {student[2]}
Course: {student[3]}
----------------------------
""")
        else:
            print("No students found.")

        cursor.close()
        connection.close()


def search_student():
    roll_no = input("Enter Roll Number to Search: ")

    connection = get_connection()

    if connection:
        cursor = connection.cursor()

        query = "SELECT * FROM students WHERE roll_no = %s"

        cursor.execute(query, (roll_no,))
        student = cursor.fetchone()

        if student:
            print("\n===== STUDENT FOUND =====")
            print("Student ID:", student[0])
            print("Roll No:", student[1])
            print("Name:", student[2])
            print("Course:", student[3])
        else:
            print("\nStudent not found!")

        cursor.close()
        connection.close()


def update_student():
    roll_no = input("Enter Roll Number: ")

    connection = get_connection()

    if connection:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT * FROM students WHERE roll_no = %s",
            (roll_no,)
        )

        student = cursor.fetchone()

        if student:
            print("Current Name:", student[2])
            print("Current Course:", student[3])

            new_name = input("Enter New Name: ")
            new_course = input("Enter New Course: ")

            query = """
            UPDATE students
            SET name = %s, course = %s
            WHERE roll_no = %s
            """

            cursor.execute(
                query,
                (new_name, new_course, roll_no)
            )

            connection.commit()
            print("Student updated successfully!")

        else:
            print("Student not found!")

        cursor.close()
        connection.close()


def delete_student():
    roll_no = input("Enter Roll Number to Delete: ")

    connection = get_connection()

    if connection:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT * FROM students WHERE roll_no = %s",
            (roll_no,)
        )

        student = cursor.fetchone()

        if student:
            print("Student Name:", student[2])

            confirm = input("Are you sure? (yes/no): ")

            if confirm.lower() == "yes":
                cursor.execute(
                    "DELETE FROM students WHERE roll_no = %s",
                    (roll_no,)
                )

                connection.commit()
                print("Student deleted successfully!")
            else:
                print("Deletion cancelled.")

        else:
            print("Student not found!")

        cursor.close()
        connection.close()


if __name__ == "__main__":
    
    def main_menu():
        while True:
            print("\n==============================")
            print(" STUDENT MANAGEMENT SYSTEM")
            print("==============================")
            print("1. Add Student")
            print("2. View All Students")
            print("3. Search Student")
            print("4. Update Student")
            print("5. Delete Student")
            print("0. Exit")
            print("==============================")

            choice = input("Enter your choice: ")

            if choice == "1":
                add_student()

            elif choice == "2":
                view_students()

            elif choice == "3":
                search_student()

            elif choice == "4":
                update_student()

            elif choice == "5":
                delete_student()

            elif choice == "0":
                print("Thank you for using Student Management System!")
                break

            else:
                print("Invalid choice! Please try again.")



def student_menu():
    while True:
        print("\n================================")
        print("       STUDENT MANAGEMENT")
        print("================================")
        print("1. Add Student")
        print("2. View All Students")
        print("3. Search Student")
        print("4. Update Student")
        print("5. Delete Student")
        print("0. Back to Main Menu")
        print("================================")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            add_student()
        elif choice == "2":
            view_students()
        elif choice == "3":
            search_student()
        elif choice == "4":
            update_student()
        elif choice == "5":
            delete_student()
        elif choice == "0":
            break
        else:
            print("Invalid choice!")
            

if __name__ == "__main__":
    student_menu()
