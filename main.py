
from student_manager import student_menu
from marks_manager import marks_menu
from attendance_manager import attendance_menu


def main_menu():
    while True:
        print("\n================================")
        print("   STUDENT PERFORMANCE SYSTEM")
        print("================================")
        print("1. Student Management")
        print("2. Marks Management")
        print("3. Attendance Management")
        print("0. Exit")
        print("================================")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            student_menu()

        elif choice == "2":
            marks_menu()

        elif choice == "3":
            attendance_menu()

        elif choice == "0":
            print("Thank you for using Student Performance System!")
            break

        else:
            print("Invalid choice! Please try again.")


if __name__ == "__main__":
    main_menu()
