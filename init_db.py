import sqlite3
from werkzeug.security import generate_password_hash

# 1. Connect to database (creates it if it doesn't exist)
connection = sqlite3.connect('database.db')

# 2. Create a cursor to execute SQL commands
cur = connection.cursor()

# 3. Read and execute schema from schema.sql
with open('schema.sql', 'r') as f:
    schema_script = f.read()
    cur.executescript(schema_script)

# 4. Seed Data: Create Courses
courses_data = [
    ('Computer Science', 'CS101', 24),
    ('Data Science', 'DS201', 18),
    ('Web Development', 'WD301', 12)
]

for course in courses_data:
    try:
        cur.execute("INSERT INTO courses (course_name, course_code, course_duration) VALUES (?, ?, ?)", course)
    except sqlite3.IntegrityError:
        pass # Already exists

# 5. Seed Data: Create the Admin User
admin_password = generate_password_hash('admin123')

try:
    cur.execute("INSERT INTO students (student_name, email, password, role) VALUES (?, ?, ?, ?)",
                ('Super Admin', 'admin@test.com', admin_password, 'admin'))
    print("✅ Database initialized successfully.")
    print("👉 Admin Login: admin@test.com / admin123")
    print("📚 Sample courses created: CS101, DS201, WD301")
except sqlite3.IntegrityError:
    print("ℹ️  Database already initialized.")

# 6. Save and Close
connection.commit()
connection.close()