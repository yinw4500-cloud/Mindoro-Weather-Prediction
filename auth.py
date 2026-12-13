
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
