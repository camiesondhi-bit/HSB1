# app.py — hsb1 entry point: login gate + home dashboard.

import streamlit as st
from datetime import datetime
from db import setup, get_conn
from auth import login, register, logout, current_user, page_header

st.set_page_config(page_title="hsb1", page_icon="🎓", layout="wide")

# One-time DB init + seed.
setup()


# ---------- Login / Register screen ----------
def auth_screen():
    st.markdown(
        "<h1 style='text-align:center;color:#2E2A26;'>hsb1</h1>"
        "<p style='text-align:center;color:#8A8178;'>Your unified campus companion</p>",
        unsafe_allow_html=True,
    )
    tab_login, tab_register = st.tabs(["Log in", "Register"])

    with tab_login:
        with st.form("login_form"):
            u = st.text_input("Username", value="demo")
            p = st.text_input("Password", type="password", value="demo123")
            submit = st.form_submit_button("Log in", use_container_width=True)
        if submit:
            if login(u, p):
                st.rerun()
            else:
                st.error("Invalid username or password.")
        st.caption("Demo account → username: **demo**, password: **demo123**")

    with tab_register:
        with st.form("register_form"):
            name = st.text_input("Full name")
            username = st.text_input("Choose a username")
            pw = st.text_input("Choose a password", type="password")
            roll = st.text_input("Roll number")
            program = st.text_input("Program", value="MBA")
            reg = st.form_submit_button("Create account", use_container_width=True)
        if reg:
            if not (name and username and pw):
                st.error("Name, username and password are required.")
            else:
                ok, msg = register(username, pw, name, roll, program)
                (st.success if ok else st.error)(msg)


# ---------- Home dashboard ----------
def home():
    user = current_user()
    with st.sidebar:
        st.markdown(f"### 👋 {user['name']}")
        st.caption(f"{user['program']} · {user['roll_no']}")
        if st.button("Log out", use_container_width=True):
            logout()
            st.rerun()

    page_header("🎓", "hsb1", f"Welcome back, {user['name'].split()[0]}")

    conn = get_conn()
    today = datetime.now().strftime("%A")
    now_hm = datetime.now().strftime("%H:%M")

    col1, col2, col3 = st.columns(3)

    # Next class today
    with col1:
        st.markdown("#### 📅 Next class today")
        nxt = conn.execute(
            "SELECT * FROM timetable WHERE user_id=? AND day=? AND end>=? ORDER BY start LIMIT 1",
            (user["id"], today, now_hm),
        ).fetchone()
        if nxt:
            st.info(f"**{nxt['subject']}**\n\n{nxt['start']}–{nxt['end']} · {nxt['room']} · {nxt['faculty']}")
        else:
            st.success("No more classes today 🎉")

    # Today's mess highlight
    with col2:
        st.markdown("#### 🍽️ Today's lunch")
        lunch = conn.execute(
            "SELECT items FROM mess_menu WHERE day=? AND meal='Lunch'", (today,)
        ).fetchone()
        st.info(lunch["items"] if lunch else "Menu not set.")

    # Cafeteria queue teaser
    with col3:
        st.markdown("#### 🎥 Cafeteria")
        st.info("Open **Cafeteria Queue** to check live congestion and pre-order a meal.")

    st.markdown("#### 📢 Latest notices")
    notices = conn.execute("SELECT * FROM notices ORDER BY ts DESC LIMIT 3").fetchall()
    for n in notices:
        tag = "🔴" if n["category"] == "Urgent" else "•"
        st.markdown(f"{tag} **{n['title']}** — {n['body']}  \n<span style='color:#8A8178;font-size:12px;'>{n['category']} · {n['posted_by']}</span>", unsafe_allow_html=True)

    conn.close()

    st.markdown("---")
    st.markdown("#### Jump to a module")
    st.caption("Use the sidebar pages: ID Access · Timetable · Mess Menu · Study Room Booking · Notices · Cafeteria Queue · Failure Resume")


# ---------- Router ----------
if "user" not in st.session_state:
    auth_screen()
else:
    home()
