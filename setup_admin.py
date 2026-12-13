
import getpass

from auth import create_admin, initialize_database

def main():

    initialize_database()

    print("================================")
    print("MINDORO WEATHER PREDICTIONS")
    print("ADMIN ACCOUNT SETUP")
    print("================================")

    full_name = input("Full name: ").strip()
    email = input("Email: ").strip()
    username = input("Admin username: ").strip()

    password = getpass.getpass("Admin password: ")
    confirm = getpass.getpass("Confirm password: ")

    if password != confirm:
        print("\nPasswords do not match.")
        return

    if len(password) < 8:
        print("\nPassword must have at least 8 characters.")
        return

    success, message = create_admin(
        full_name,
        email,
        username,
        password
    )

    print("\n" + message)


if __name__ == "__main__":
    main()
