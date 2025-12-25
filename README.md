# 🎓 Student and Course Management System

A comprehensive backend system for managing students and their associated courses, built with Flask (Python) and SQLite.

## 📋 Features

- **Role-Based Access Control**: Admin and Student roles with appropriate permissions
- **Course Management**: Create and manage courses with unique codes
- **Student Management**: Full CRUD operations with course associations
- **Transaction Management**: Ensures data consistency with rollback on errors
- **Data Validation**: Email format validation, required field checks
- **Cascade Delete Options**: Flexible deletion with force option
- **RESTful API**: Clean REST endpoints for all operations
- **Frontend Interface**: Streamlit-based UI for easy interaction

## 🛠️ Tech Stack

- **Backend**: Flask (Python 3.x)
- **Database**: SQLite3
- **Frontend**: Streamlit
- **Authentication**: Werkzeug (password hashing)
- **API Testing**: Requests library

## 📊 Database Schema

### Courses Table
```sql
- id (PRIMARY KEY, AUTOINCREMENT)
- course_name (TEXT, NOT NULL)
- course_code (TEXT, UNIQUE, NOT NULL)
- course_duration (INTEGER, NOT NULL, > 0)
```

### Students Table
```sql
- id (PRIMARY KEY, AUTOINCREMENT)
- student_name (TEXT, NOT NULL)
- email (TEXT, UNIQUE, NOT NULL, valid format)
- password (TEXT, NOT NULL, hashed)
- role (TEXT, DEFAULT 'student', CHECK: 'admin' OR 'student')
- course_id (FOREIGN KEY → courses.id, ON DELETE SET NULL)
```

## 🚀 Setup Instructions

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Installation

1. **Clone the repository**
```bash
cd backend-task
```

2. **Install dependencies**
```bash
pip install flask werkzeug streamlit requests pandas
```

3. **Initialize the database**
```bash
python init_db.py
```

This creates:
- `database.db` with tables and indexes
- Sample courses (CS101, DS201, WD301)
- Admin user (admin@test.com / admin123)

4. **Run the backend server**
```bash
python app.py
```
Server runs on `http://127.0.0.1:5000`

5. **Run the frontend (optional)**
```bash
streamlit run frontend.py
```
Opens in browser automatically


