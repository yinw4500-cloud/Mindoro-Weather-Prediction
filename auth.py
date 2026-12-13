
import sqlite3
import os
import hashlib
import hmac
import secrets
import re

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "database", "users.db")


def get_connection():

    os.makedirs(os.path.dirname(DATABASE), exist_ok=True)

    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row

    return connection


def initialize_database():

    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            username TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'user',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_active INTEGER DEFAULT 1
        )
    """)

    connection.commit()
    connection.close()


def hash_password(password, salt=None):

    if salt is None:
        salt = secrets.token_bytes(16)
    else:
        salt = bytes.fromhex(salt)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        600000
    )

    return password_hash.hex(), salt.hex()


def register_user(full_name, *args):

    if len(args) == 2:
        username, password = args
        email = username.strip().lower() + "@teacher.local"

    elif len(args) == 3:
        email, username, password = args
        email = email.strip().lower()

    else:
        return False, "Invalid registration information."

    full_name = full_name.strip()
    username = username.strip()

    if not full_name or not username or not password:
        return False, "All fields are required."

    if len(full_name) > 100:
        return False, "Full name is too long."

    if len(username) < 3 or len(username) > 30:
        return False, "Username must be 3 to 30 characters."

    if not re.fullmatch(r"[A-Za-z0-9_]+", username):
        return False, "Username can only contain letters, numbers and underscores."

    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    password_hash, salt = hash_password(password)

    connection = get_connection()

    try:

        connection.execute("""
            INSERT INTO users (
                full_name,
                email,
                username,
                password_hash,
                salt,
                role
            )
            VALUES (?, ?, ?, ?, ?, 'user')
        """, (
            full_name,
            email,
            username,
            password_hash,
            salt
        ))

        connection.commit()

        return True, "Teacher account created successfully!"

    except sqlite3.IntegrityError:

        return False, "Username already exists. Please choose another."

    finally:
        connection.close()


def create_admin(full_name, email, username, password):

    password_hash, salt = hash_password(password)

    connection = get_connection()

    try:

        connection.execute("""
            INSERT INTO users (
                full_name,
                email,
                username,
                password_hash,
                salt,
                role
            )
            VALUES (?, ?, ?, ?, ?, 'admin')
        """, (
            full_name.strip(),
            email.strip().lower(),
            username.strip(),
            password_hash,
            salt
        ))

        connection.commit()

        return True, "Administrator account created!"

    except sqlite3.IntegrityError:

        return False, "Username or email already exists."

    finally:
        connection.close()


def authenticate_user(username, password):

    username = username.strip()

    connection = get_connection()

    user = connection.execute("""
        SELECT *
        FROM users
        WHERE username = ?
        AND is_active = 1
    """, (username,)).fetchone()

    connection.close()

    if user is None:
        return None

    password_hash, _ = hash_password(
        password,
        user["salt"]
    )

    if not hmac.compare_digest(
        password_hash,
        user["password_hash"]
    ):
        return None

    return {
        "id": user["id"],
        "full_name": user["full_name"],
        "email": user["email"],
        "username": user["username"],
        "role": user["role"]
    }


def get_user(user_id):

    connection = get_connection()

    user = connection.execute("""
        SELECT id, full_name, email, username,
               role, created_at, is_active
        FROM users
        WHERE id = ?
    """, (user_id,)).fetchone()

    connection.close()

    return dict(user) if user else None


def get_all_users():

    connection = get_connection()

    users = connection.execute("""
        SELECT id, full_name, email, username,
               role, created_at, is_active
        FROM users
        ORDER BY id DESC
    """).fetchall()

    connection.close()

    return [dict(user) for user in users]


def set_user_status(user_id, active):

    connection = get_connection()

    cursor = connection.execute("""
        UPDATE users
        SET is_active = ?
        WHERE id = ?
        AND role = 'user'
    """, (1 if active else 0, user_id))

    connection.commit()

    changed = cursor.rowcount

    connection.close()

   def change_password(user_id, current_password, new_password):
    if len(new_password) < 8:
        return False, "New password must be at least 8 characters."

    connection = get_connection()

    user = connection.execute("""
        SELECT password_hash, salt
        FROM users
        WHERE id = ?
    """, (user_id,)).fetchone()

    if not user:
        connection.close()
        return False, "User account not found."

    current_hash, _ = hash_password(
        current_password,
        user["salt"]
    )

    if not hmac.compare_digest(current_hash, user["password_hash"]):
        connection.close()
        return False, "Current password is incorrect."

    new_hash, new_salt = hash_password(new_password)

    connection.execute("""
        UPDATE users
        SET password_hash = ?, salt = ?
        WHERE id = ?
    """, (new_hash, new_salt, user_id))

    connection.commit()
    connection.close()

    return True, "Password changed successfully."


initialize_database()
