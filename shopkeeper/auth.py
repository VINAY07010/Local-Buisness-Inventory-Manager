import bcrypt
import streamlit as st
from schema import get_connection

def hash_password(pw): return bcrypt.hashpw(pw.encode(), bcrypt.gensalt()).decode()
def check_password(pw, hashed):
    try: return bcrypt.checkpw(pw.encode(), hashed.encode())
    except: return False

def register_user(shop_name, owner_name, username, password):
    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO users (shop_name,owner_name,username,password_hash,role) VALUES (?,?,?,?,?)",
            (shop_name.strip(), owner_name.strip(), username.strip().lower(), hash_password(password), "admin")
        )
        conn.commit()
        return True, "Account created."
    except Exception as e:
        return False, "Username already taken." if "UNIQUE" in str(e) else str(e)
    finally:
        conn.close()

def login_user(username, password):
    conn = get_connection()
    row = conn.execute("SELECT * FROM users WHERE username=?", (username.strip().lower(),)).fetchone()
    conn.close()
    if row and check_password(password, row["password_hash"]):
        return True, dict(row)
    return False, None
