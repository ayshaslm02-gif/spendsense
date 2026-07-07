import hashlib
import os
from db.connection import get_cursor

def _hash_password(password):
    salt = os.urandom(16).hex()
    hashed = hashlib.sha256((salt + password).encode()).hexdigest()
    return f"{salt}:{hashed}"

def _verify_password(password, stored_hash):
    salt, hashed = stored_hash.split(":")
    return hashlib.sha256((salt + password).encode()).hexdigest() == hashed

def register_student(full_name, email, password, college=None):
    with get_cursor() as cur:
        cur.execute("SELECT id FROM students WHERE email = %s;", (email,))
        if cur.fetchone():
            raise ValueError(f"Email '{email}' is already registered.")
        password_hash = _hash_password(password)
        cur.execute("""
            INSERT INTO students (full_name, email, password_hash, college)
            VALUES (%s, %s, %s, %s)
            RETURNING id, full_name, email, college, created_at;
        """, (full_name, email, password_hash, college))
        student = dict(cur.fetchone())
    print(f"Student registered: {student['full_name']} ({student['email']})")
    return student

def login_student(email, password):
    with get_cursor() as cur:
        cur.execute("""
            SELECT id, full_name, email, college, password_hash, created_at
            FROM students WHERE email = %s;
        """, (email,))
        student = cur.fetchone()
    if not student or not _verify_password(password, student["password_hash"]):
        raise ValueError("Invalid email or password.")
    result = {k: v for k, v in student.items() if k != "password_hash"}
    print(f"Login successful: {result['full_name']}")
    return result

def get_student_by_id(student_id):
    with get_cursor() as cur:
        cur.execute("""
            SELECT id, full_name, email, college, created_at
            FROM students WHERE id = %s;
        """, (student_id,))
        student = cur.fetchone()
    if not student:
        raise ValueError(f"No student found with id '{student_id}'.")
    return dict(student)

def list_students():
    with get_cursor() as cur:
        cur.execute("""
            SELECT id, full_name, email, college, created_at
            FROM students ORDER BY created_at DESC;
        """)
        return [dict(r) for r in cur.fetchall()]
