import sqlite3
import re
from flask import Flask, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)

def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

def validate_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_student_data(data, is_update=False):
    """Validate student data"""
    errors = []
    
    if not is_update or 'name' in data:
        if not data.get('name') or len(data['name'].strip()) < 2:
            errors.append("Name must be at least 2 characters")
    
    if not is_update or 'email' in data:
        if not data.get('email') or not validate_email(data['email']):
            errors.append("Invalid email format")
    
    if not is_update and not data.get('password'):
        errors.append("Password is required")
    
    if not is_update or 'course_id' in data:
        if not data.get('course_id'):
            errors.append("Course ID is required")
    
    return errors

# --- 1. LOGIN ---
@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM students WHERE email = ?', (data.get('email'),)).fetchone()
    conn.close()

    if user and check_password_hash(user['password'], data.get('password')):
        return jsonify({'message': 'Success', 'user_id': user['id'], 'role': user['role']})
    return jsonify({'error': 'Invalid credentials'}), 401

# --- 2. ADD STUDENT (Admin Only) ---
@app.route('/students', methods=['POST'])
def add_student():
    if request.headers.get('Role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403

    data = request.get_json()
    
    # Validate input data
    validation_errors = validate_student_data(data)
    if validation_errors:
        return jsonify({'error': ', '.join(validation_errors)}), 400
    
    conn = get_db_connection()
    
    try:
        # Begin transaction
        conn.execute('BEGIN')
        
        # Validation: Course must exist
        if not conn.execute('SELECT 1 FROM courses WHERE id = ?', (data['course_id'],)).fetchone():
            conn.rollback()
            return jsonify({'error': 'Course ID not found'}), 400

        pw_hash = generate_password_hash(data['password'])
        conn.execute('INSERT INTO students (student_name, email, password, role, course_id) VALUES (?, ?, ?, ?, ?)',
                     (data['name'], data['email'], pw_hash, 'student', data['course_id']))
        conn.commit()
        return jsonify({'message': 'Student created successfully'}), 201
    except sqlite3.IntegrityError as e:
        conn.rollback()
        if 'email' in str(e):
            return jsonify({'error': 'Email already exists'}), 400
        return jsonify({'error': 'Database constraint violation'}), 400
    except Exception as e:
        conn.rollback()
        return jsonify({'error': f'Server error: {str(e)}'}), 500
    finally:
        conn.close()

# --- 3. GET STUDENTS (Smart Logic) ---
@app.route('/students', methods=['GET'])
def get_students():
    role = request.headers.get('Role')
    user_id = request.headers.get('User-ID')

    conn = get_db_connection()
    
    query = '''SELECT s.id, s.student_name as name, s.email, s.course_id,
               c.course_name, c.course_code, c.course_duration 
               FROM students s LEFT JOIN courses c ON s.course_id = c.id
               WHERE s.role != 'admin' '''
    
    if role == 'admin':
        students = conn.execute(query).fetchall()
    else:
        query += " AND s.id = ?"
        students = conn.execute(query, (user_id,)).fetchall()
        
    conn.close()
    return jsonify([dict(row) for row in students])

# --- 4. GET STUDENTS BY COURSE (New Requirement) ---
@app.route('/courses/<int:course_id>/students', methods=['GET'])
def get_students_by_course(course_id):
    conn = get_db_connection()
    
    # Verify course exists
    if not conn.execute('SELECT 1 FROM courses WHERE id = ?', (course_id,)).fetchone():
        conn.close()
        return jsonify({'error': 'Course not found'}), 404
    
    students = conn.execute('''
        SELECT s.id, s.student_name as name, s.email, 
               c.course_name, c.course_code, c.course_duration 
        FROM students s JOIN courses c ON s.course_id = c.id
        WHERE s.course_id = ? AND s.role != 'admin'
    ''', (course_id,)).fetchall()
    conn.close()
    return jsonify([dict(row) for row in students])

# --- 5. UPDATE STUDENT (Enhanced with Transaction) ---
@app.route('/students/<int:student_id>', methods=['PUT'])
def update_student(student_id):
    if request.headers.get('Role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403

    data = request.get_json()
    
    # Validate input data
    validation_errors = validate_student_data(data, is_update=True)
    if validation_errors:
        return jsonify({'error': ', '.join(validation_errors)}), 400
    
    conn = get_db_connection()
    
    try:
        conn.execute('BEGIN')
        
        # Check if student exists
        if not conn.execute('SELECT 1 FROM students WHERE id = ?', (student_id,)).fetchone():
            conn.rollback()
            return jsonify({'error': 'Student not found'}), 404
        
        # Validate course exists if provided
        if 'course_id' in data:
            if not conn.execute('SELECT 1 FROM courses WHERE id = ?', (data['course_id'],)).fetchone():
                conn.rollback()
                return jsonify({'error': 'Course does not exist'}), 400

        # Build dynamic update query
        update_fields = []
        values = []
        
        if 'name' in data:
            update_fields.append('student_name = ?')
            values.append(data['name'])
        if 'course_id' in data:
            update_fields.append('course_id = ?')
            values.append(data['course_id'])
        
        if not update_fields:
            conn.rollback()
            return jsonify({'error': 'No fields to update'}), 400
        
        values.append(student_id)
        query = f"UPDATE students SET {', '.join(update_fields)} WHERE id = ?"
        
        conn.execute(query, tuple(values))
        conn.commit()
        return jsonify({'message': 'Student updated successfully'})
    except sqlite3.IntegrityError as e:
        conn.rollback()
        return jsonify({'error': 'Database constraint violation'}), 400
    except Exception as e:
        conn.rollback()
        return jsonify({'error': f'Server error: {str(e)}'}), 500
    finally:
        conn.close()

# --- 6. DELETE STUDENT (Enhanced with Options) ---
@app.route('/students/<int:student_id>', methods=['DELETE'])
def delete_student(student_id):
    if request.headers.get('Role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403

    # Optional query parameter to control deletion behavior
    force = request.args.get('force', 'false').lower() == 'true'
    
    conn = get_db_connection()
    
    try:
        conn.execute('BEGIN')
        
        # Check if student exists and get course association
        student = conn.execute('SELECT course_id FROM students WHERE id = ?', (student_id,)).fetchone()
        
        if not student:
            conn.rollback()
            return jsonify({'error': 'Student not found'}), 404
        
        # Option 1: Restrict deletion if student has a course (unless force=true)
        if student['course_id'] and not force:
            conn.rollback()
            return jsonify({
                'error': 'Student is enrolled in a course. Use ?force=true to delete anyway.',
                'course_id': student['course_id']
            }), 409
        
        # Proceed with deletion
        conn.execute('DELETE FROM students WHERE id = ?', (student_id,))
        conn.commit()
        return jsonify({'message': 'Student deleted successfully'})
    except Exception as e:
        conn.rollback()
        return jsonify({'error': f'Server error: {str(e)}'}), 500
    finally:
        conn.close()

# --- 7. NEW: Get All Courses ---
@app.route('/courses', methods=['GET'])
def get_courses():
    conn = get_db_connection()
    courses = conn.execute('SELECT * FROM courses ORDER BY course_name').fetchall()
    conn.close()
    return jsonify([dict(row) for row in courses])

if __name__ == '__main__':
    app.run(debug=True, port=5000)