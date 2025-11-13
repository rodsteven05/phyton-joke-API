import sqlite3
import bcrypt
import pyotp
import qrcode
from IPython.display import display

# Connect to SQLite (creates file if it doesn't exist)
conn = sqlite3.connect("users.db")
cursor = conn.cursor()

# Create table for users
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash BLOB NOT NULL,
    email TEXT NOT NULL,
    secret TEXT NOT NULL
)
""")
conn.commit()

def register_user(username, password, email):
    # Check if username exists
    cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
    if cursor.fetchone():
        print("⚠️ Username already exists!")
        return

    # Hash password
    hashed_pw = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())

    # Generate Google Authenticator secret
    secret = pyotp.random_base32()

    # Save user into database
    cursor.execute("INSERT INTO users (username, password_hash, email, secret) VALUES (?, ?, ?, ?)",
                   (username, hashed_pw, email, secret))
    conn.commit()

    # Generate provisioning URI
    uri = pyotp.totp.TOTP(secret).provisioning_uri(
        name=email,
        issuer_name="IT312_OTP_SQLLite"
    )

    # Generate QR code for user to scan
    img = qrcode.make(uri)
    print(f"✅ User '{username}' registered successfully!")
    print("📱 Scan this QR code with Google Authenticator:")
    display(img)
