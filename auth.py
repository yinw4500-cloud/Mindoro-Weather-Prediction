
import sqlite3
import os
import hashlib
import hmac
import secrets


# ==========================================
# DATABASE LOCATION
# ==========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATABASE = os.path.join(
    BASE_DIR,
    "database",
    "users.db"
)


# ==========================================
# CONNECT TO DATABASE
# ==========================================

def get_connection():

    os.makedirs(
        os.path.dirname(DATABASE),
        exist_ok=True
    )

    connection = sqlite3.connect(DATABASE)

    connection.row_factory = sqlite3.Row

    return connection


# ==========================================
# CREATE DATABASE TABLE
# ==========================================

def initialize_database():

    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS users (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            full_name TEXT,

            email TEXT UNIQUE,

            username TEXT UNIQUE NOT NULL,

            password_hash TEXT NOT NULL,

            salt TEXT NOT NULL,

            role TEXT DEFAULT 'teacher',

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            is_active INTEGER DEFAULT 1
        )
    """)

    connection.commit()
    connection.close()


# ==========================================
# PASSWORD SECURITY
# ==========================================

def hash_password(password, salt=None):

    if salt is None:

        salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        600000
    ).hex()

    return password_hash, salt


# ==========================================
# REGISTER TEACHER
# ==========================================

def register_user(username, password):

    username = username.strip()

    if not username or not password:

        return False, "Please fill in all fields."

    if len(username) < 3:

        return False, "Username must be at least 3 characters."

    if len(password) < 8:

        return False, "Password must be at least 8 characters."

    connection = get_connection()

    try:

        email = username.lower() + "@teacher.local"

        password_hash, salt = hash_password(password)

        connection.execute("""
            INSERT INTO users (
                full_name,
                email,
                username,
                password_hash,
                salt,
                role,
                is_active
            )
            VALUES (?, ?, ?, ?, ?, 'teacher', 1)
        """, (
            username,
            email,
            username,
            password_hash,
            salt
        ))

        connection.commit()

        return True, "Teacher account created successfully. Please log in."

    except sqlite3.IntegrityError:

        return False, "Username already exists."

    finally:

        connection.close()


# ==========================================
# CREATE ADMIN ACCOUNT
# ==========================================

def create_admin(full_name, email, username, password):

    full_name = full_name.strip()
    email = email.strip().lower()
    username = username.strip()

    if not full_name or not email or not username or not password:

        return False, "Please fill in all fields."

    if len(username) < 3:

        return False, "Username must be at least 3 characters."

    if len(password) < 8:

        return False, "Password must be at least 8 characters."

    connection = get_connection()

    try:

        password_hash, salt = hash_password(password)

        connection.execute("""
            INSERT INTO users (
                full_name,
                email,
                username,
                password_hash,
                salt,
                role,
                is_active
            )
            VALUES (?, ?, ?, ?, ?, 'admin', 1)
        """, (
            full_name,
            email,
            username,
            password_hash,
            salt
        ))

        connection.commit()

        return True, "Admin account created successfully."

    except sqlite3.IntegrityError:

        return False, "Username or email already exists."

    finally:

        connection.close()


# ==========================================
# LOGIN
# ==========================================

def authenticate_user(username, password):

    connection = get_connection()

    user = connection.execute("""
        SELECT *
        FROM users
        WHERE username = ?
        AND is_active = 1
    """, (
        username.strip(),
    )).fetchone()

    connection.close()

    if not user:

        return None

    password_hash, _ = hash_password(
        password,
        user["salt"]
    )

    if hmac.compare_digest(
        password_hash,
        user["password_hash"]
    ):

        return dict(user)

    return None


# ==========================================
# GET USER INFORMATION
# ==========================================

def get_user(user_id):

    connection = get_connection()

    user = connection.execute("""
        SELECT *
        FROM users
        WHERE id = ?
    """, (
        user_id,
    )).fetchone()

    connection.close()

    return dict(user) if user else None


# ==========================================
# GET ALL USERS
# ==========================================

def get_all_users():

    connection = get_connection()

    users = connection.execute("""
        SELECT
            id,
            full_name,
            email,
            username,
            role,
            created_at,
            is_active
        FROM users
        ORDER BY id DESC
    """).fetchall()

    connection.close()

    return [dict(user) for user in users]


# ==========================================
# ACTIVATE OR DEACTIVATE TEACHER
# ==========================================

def set_user_status(user_id, status):

    connection = get_connection()

    cursor = connection.execute("""
        UPDATE users
        SET is_active = ?
        WHERE id = ?
        AND role = 'teacher'
    """, (
        int(status),
        user_id
    ))

    connection.commit()

    changed = cursor.rowcount

    connection.close()

    return changed > 0


# ==========================================
# CHANGE PASSWORD
# ==========================================

def change_password(user_id, current_password, new_password):

    if len(new_password) < 8:

        return False, "New password must be at least 8 characters."

    connection = get_connection()

    try:

        user = connection.execute("""
            SELECT password_hash, salt
            FROM users
            WHERE id = ?
        """, (
            user_id,
        )).fetchone()

        if not user:

            return False, "User account not found."

        current_hash, _ = hash_password(
            current_password,
            user["salt"]
        )

        if not hmac.compare_digest(
            current_hash,
            user["password_hash"]
        ):

            return False, "Current password is incorrect."

        new_hash, new_salt = hash_password(new_password)

        connection.execute("""
            UPDATE users
            SET password_hash = ?,
                salt = ?
            WHERE id = ?
        """, (
            new_hash,
            new_salt,
            user_id
        ))

        connection.commit()

        return True, "Password changed successfully."

    finally:

        connection.close()


# ==========================================
# INITIALIZE DATABASE
# ==========================================

initialize_database()
