
import sqlite3
import os
import hashlib
import hmac
import secrets
import re

DATABASE = "database/users.db"


def get_connection():
    os.makedirs("database", exist_ok=True)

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
        salt_hex = salt.hex()
    else:
        salt = bytes.fromhex(salt)
        salt_hex = salt.hex()

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        600000
    )

    return password_hash.hex(), salt_hex


def register_user(*args):

    if len(args) == 2:
        username, password = args
        full_name = username
        email = username.lower() + "@teacher.local"

    elif len(args) == 4:
        full_name, email, username, password = args

    else:
        return False, "Invalid registration information."

    full_name = full_name.strip()
    email = email.strip().lower()
    username = username.strip()

    if not username or not password:
        return False, "Please complete all fields."

    if len(username) < 3 or len(username) > 30:
        return False, "Username must be 3 to 30 characters."

    if not re.fullmatch(r"[A-Za-z0-9_]+", username):
        return False, "Invalid username."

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
                role,
                is_active
            )
            VALUES (?, ?, ?, ?, ?, 'user', 1)
        """, (
            full_name,
            email,
            username,
            password_hash,
            salt
        ))

        connection.commit()

        return True, "Account created successfully!"

    except sqlite3.IntegrityError:
        return False, "Username already exists."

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
                role,
                is_active
            )
            VALUES (?, ?, ?, ?, ?, 'admin', 1)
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

    connection = get_connection()

    user = connection.execute("""
        SELECT *
        FROM users
        WHERE username = ?
        AND is_active = 1
    """, (username.strip(),)).fetchone()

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


def change_password(user_id, current_password, new_password):

    if not current_password or not new_password:
        return False, "Please complete all fields."

    if len(new_password) < 8:
        return False, "Password must contain at least 8 characters."

    connection = get_connection()

    try:
        user = connection.execute("""
            SELECT password_hash, salt
            FROM users
            WHERE id = ?
            AND is_active = 1
        """, (user_id,)).fetchone()

        if user is None:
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

        return True, "Password changed successfully!"

    finally:
        connection.close()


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

    return changed > 0


initialize_database()
