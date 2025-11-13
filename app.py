from flask import Flask, render_template, request, jsonify
import json, os, re

app = Flask(__name__)
USER_FILE = "users.json"

# ---------- Utility ----------
def load_users():
    if not os.path.exists(USER_FILE):
        return {}
    with open(USER_FILE, "r") as f:
        return json.load(f)

def save_users(data):
    with open(USER_FILE, "w") as f:
        json.dump(data, f, indent=4)

# ---------- Cipher Functions ----------
def atbash(text):
    result = ""
    for c in text:
        if c.isalpha():
            base = ord('A') if c.isupper() else ord('a')
            result += chr(base + (25 - (ord(c) - base)))
        else:
            result += c
    return result

def caesar(text, shift, decrypt=False):
    if decrypt:
        shift = -shift
    result = ""
    for c in text:
        if c.isupper():
            result += chr((ord(c) - 65 + shift) % 26 + 65)
        elif c.islower():
            result += chr((ord(c) - 97 + shift) % 26 + 97)
        else:
            result += c
    return result

def vigenere(text, key, decrypt=False):
    result, j = "", 0
    key = key.lower()
    for c in text:
        if c.isalpha():
            shift = ord(key[j % len(key)]) - 97
            if decrypt:
                shift = -shift
            base = ord('A') if c.isupper() else ord('a')
            result += chr((ord(c) - base + shift) % 26 + base)
            j += 1
        else:
            result += c
    return result

# ---------- Routes ----------
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/register", methods=["POST"])
def register():
    users = load_users()
    data = request.json
    username, password = data["username"], data["password"]

    if len(username) < 6:
        return jsonify({"success": False, "message": "Username must be at least 6 characters."})
    if (len(password) < 8 or not re.search(r"[A-Za-z]", password) or 
        not re.search(r"\d", password) or not re.search(r"[^A-Za-z0-9]", password)):
        return jsonify({"success": False, "message": "Password must be ≥8 chars, include letters, numbers, and symbols."})
    if username in users:
        return jsonify({"success": False, "message": "Username already exists."})

    users[username] = {"password": password, "attempts": 0, "blocked": False}
    save_users(users)
    return jsonify({"success": True, "message": "Registration successful!"})

@app.route("/login", methods=["POST"])
def login():
    users = load_users()
    data = request.json
    username, password = data["username"], data["password"]

    if username not in users:
        return jsonify({"success": False, "message": "User not found."})
    if users[username]["blocked"]:
        return jsonify({"success": False, "message": "User is blocked."})

    if users[username]["password"] == password:
        users[username]["attempts"] = 0
        save_users(users)
        return jsonify({"success": True, "message": "Login successful!"})
    else:
        users[username]["attempts"] += 1
        if users[username]["attempts"] >= 3:
            users[username]["blocked"] = True
            save_users(users)
            return jsonify({"success": False, "message": "User blocked after 3 failed attempts."})
        save_users(users)
        return jsonify({"success": False, "message": "Wrong password."})

@app.route("/cipher", methods=["POST"])
def cipher():
    data = request.json
    text, cipher_type, mode, extra = data["text"], data["cipher"], data["mode"], data.get("extra")
    result = ""

    if cipher_type == "atbash":
        result = atbash(text)
    elif cipher_type == "caesar":
        if not extra or not extra.isdigit():
            return jsonify({"success": False, "message": "Shift required for Caesar."})
        result = caesar(text, int(extra), decrypt=(mode == "decrypt"))
    elif cipher_type == "vigenere":
        if not extra:
            return jsonify({"success": False, "message": "Key required for Vigenère."})
        result = vigenere(text, extra, decrypt=(mode == "decrypt"))

    return jsonify({"success": True, "result": result})

@app.route("/logout", methods=["POST"])
def logout():
    return jsonify({"success": True, "message": "Logged out successfully!"})

if __name__ == "__main__":
    app.run(debug=True)
