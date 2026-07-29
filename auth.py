# auth.py — registration, login/logout, and a shared page header for hsb1.

import streamlit as st
import bcrypt
from db import get_conn


def _check(pw: str, pw_hash: str) -> bool:
    try:
        return bcrypt.checkpw(pw.encode(), pw_hash.encode())
    except Exception:
        return False


def register(username, password, name, roll_no, program):
    conn = get_conn()
    try:
        conn.execute(
            "INSERT INTO users (username, password_hash, name, roll_no, program, role) VALUES (?,?,?,?,?,?)",
            (username, bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode(),
             name, roll_no, program, "student"),
        )
        conn.commit()
        return True, "Account created. Please log in."
    except Exception as e:
        return False, f"Could not create account: {e}"
    finally:
        conn.close()


def login(username, password):
    conn = get_conn()
    row = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    conn.close()
    if row and _check(password, row["password_hash"]):
        st.session_state.user = {
            "id": row["id"], "username": row["username"], "name": row["name"],
            "roll_no": row["roll_no"], "program": row["program"], "role": row["role"],
        }
        return True
    return False


def logout():
    st.session_state.pop("user", None)


def current_user():
    return st.session_state.get("user")


def require_login():
    """Call at the top of every page. Stops rendering if not logged in."""
    if "user" not in st.session_state:
        st.warning("Please log in from the Home page to continue.")
        st.stop()


def page_header(icon: str, title: str, subtitle: str = ""):
    """Consistent header with an icon-in-circle motif."""
    st.markdown(
        f"""
        <div style="display:flex;align-items:center;gap:14px;margin-bottom:4px;">
          <div style="width:52px;height:52px;border-radius:50%;
                      background:#F2E9DE;display:flex;align-items:center;
                      justify-content:center;font-size:26px;">{icon}</div>
          <div>
            <div style="font-size:26px;font-weight:700;color:#2E2A26;">{title}</div>
            <div style="font-size:14px;color:#8A8178;">{subtitle}</div>
          </div>
        </div>
        <hr style="border:none;border-top:1px solid #EADFD2;margin:8px 0 18px;">
        """,
        unsafe_allow_html=True,
    )
