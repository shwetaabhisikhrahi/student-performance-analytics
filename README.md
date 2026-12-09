# Student Performance Analytics System 📊

A beginner-friendly data analytics project built using Python, MySQL, Streamlit, Pandas, and Plotly.

## 🚀 Features

- Student Management (Add, View, Search, Update, Delete)
- Subject-wise Marks Management
- Student Attendance Management
- Interactive Performance Dashboard
- Student-wise Performance Comparison
- Subject-wise Marks Visualization
- Automatic Grade and Result Calculation
- CSV Report Download
- MySQL Database Connectivity

## 🛠️ Technologies Used

- Python
- MySQL
- Streamlit
- Pandas
- Plotly
- Git & GitHub

## 📁 Project Modules

- `app.py` – Streamlit dashboard
- `database.py` – MySQL connection
- `student_manager.py` – Student CRUD operations
- `marks_manager.py` – Marks management
- `attendance_manager.py` – Attendance management
- `test_connection.py` – Database connection testing
- `requirements.txt` – Python dependencies

## ⚙️ Setup Instructions

1. Clone this repository.
2. Create and activate a Python virtual environment.
3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Create a `.env` file in the project folder and add your own database credentials:

```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=student_analytics
```

5. Make sure the MySQL database and required tables are created.
6. Run the dashboard:

```bash
streamlit run app.py
```

## 🎯 Project Objective

The objective of this project is to manage student academic records and analyze their performance through an interactive dashboard.

## 👩‍💻 Author

Created as a learning project to practice Python, MySQL, and Data Analytics.