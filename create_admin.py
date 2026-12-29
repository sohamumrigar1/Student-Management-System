
import sqlite3
from getpass import getpass
from werkzeug.security import generate_password_hash

# Get admin details
username = input("Enter admin username: ").strip()
password = getpass("Enter admin password: ")

if not username or len(password) < 8:
    print("Username is required and password must be at least 8 characters.")
else:
    conn = sqlite3.connect("database/students.db")

    conn.execute("""
        CREATE TABLE IF NOT EXISTS admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    try:
        hashed_password = generate_password_hash(password)

        conn.execute(
            "INSERT INTO admins (username, password) VALUES (?, ?)",
            (username, hashed_password)
        )

        conn.commit()
        print("Admin account created successfully!")

    except sqlite3.IntegrityError:
        print("This username already exists.")

    finally:
        conn.close()
