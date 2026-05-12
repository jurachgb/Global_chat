import sqlite3

def validation_name(name):
    if not name or not name.strip():
        return "Name is missing"
    elif name.strip().isdigit():
        return "Name cannot be a number"
    return None

def validation_email(email):
    if not email or not email.strip():
        return "Email is missing"
    elif "@" not in email or "." not in email:
        return "Invalid email format"
    return None

def validation_password(password):
    if not password or not password.strip():
        return "Password is missing"
    elif len(password) < 6:
        return "Password must be at least 6 characters long"
    return None