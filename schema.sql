-- Course Table
CREATE TABLE IF NOT EXISTS courses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    course_name TEXT NOT NULL,
    course_code TEXT UNIQUE NOT NULL,
    course_duration INTEGER NOT NULL CHECK(course_duration > 0)
);

-- Student Table with Foreign Key
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL CHECK(email LIKE '%@%'),
    password TEXT NOT NULL,
    role TEXT DEFAULT 'student' CHECK(role IN ('admin', 'student')),
    course_id INTEGER,
    FOREIGN KEY (course_id) REFERENCES courses (id) ON DELETE SET NULL
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_student_email ON students(email);
CREATE INDEX IF NOT EXISTS idx_course_code ON courses(course_code);
CREATE INDEX IF NOT EXISTS idx_student_course ON students(course_id);
