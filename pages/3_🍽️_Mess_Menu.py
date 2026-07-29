# Page 3 — Mess menu: today's meals on top, weekly table, and meal ratings.

import streamlit as st
import pandas as pd
from datetime import datetime
from db import get_conn
from auth import require_login, current_user, page_header

st.set_page_config(page_title="Mess Menu · hsb1", page_icon="🍽️", layout="wide")
require_login()
page_header("🍽️", "Mess Menu", "What's cooking this week")

user = current_user()
conn = get_conn()
MEALS = ["Breakfast", "Lunch", "Snacks", "Dinner"]
today = datetime.now().strftime("%A")

st.markdown(f"#### 🌟 Today ({today})")
cols = st.columns(4)
for i, meal in enumerate(MEALS):
    row = conn.execute(
        "SELECT items FROM mess_menu WHERE day=? AND meal=?", (today, meal)
    ).fetchone()
    avg = conn.execute(
        "SELECT AVG(rating) a FROM meal_ratings WHERE day=? AND meal=?", (today, meal)
    ).fetchone()["a"]
    with cols[i]:
        st.markdown(f"**{meal}**")
        st.caption(row["items"] if row else "—")
        if avg:
            st.caption(f"⭐ {avg:.1f}/5")
        rate = st.selectbox(f"Rate {meal}", ["—", 1, 2, 3, 4, 5], key=f"rate_{meal}")
        if rate != "—" and st.button(f"Submit {meal}", key=f"btn_{meal}"):
            conn.execute(
                "INSERT INTO meal_ratings (user_id, day, meal, rating, ts) VALUES (?,?,?,?,?)",
                (user["id"], today, meal, int(rate), datetime.now().isoformat()),
            )
            conn.commit()
            st.success("Thanks for rating!")
            st.rerun()

st.markdown("#### 📋 Weekly menu")
rows = conn.execute("SELECT day, meal, items FROM mess_menu").fetchall()
df = pd.DataFrame([dict(r) for r in rows])
if not df.empty:
    pivot = df.pivot_table(index="day", columns="meal", values="items", aggfunc="first")
    order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    pivot = pivot.reindex([d for d in order if d in pivot.index])
    st.dataframe(pivot[[m for m in MEALS if m in pivot.columns]], use_container_width=True)

conn.close()
