# Page 5 — Notice board: filter/search feed + admin posting.

import streamlit as st
from datetime import datetime
from db import get_conn
from auth import require_login, current_user, page_header

st.set_page_config(page_title="Notices · hsb1", page_icon="📢", layout="wide")
require_login()
page_header("📢", "Notices", "Campus announcements")

user = current_user()
conn = get_conn()
CATS = ["Academic", "Event", "Urgent", "General"]

# Admin can post
if user["role"] == "admin":
    with st.expander("➕ Post a notice (admin)"):
        t = st.text_input("Title")
        b = st.text_area("Body")
        cat = st.selectbox("Category", CATS)
        if st.button("Publish notice"):
            if t and b:
                conn.execute(
                    "INSERT INTO notices (title, body, category, posted_by, ts) VALUES (?,?,?,?,?)",
                    (t, b, cat, user["name"], datetime.now().isoformat()),
                )
                conn.commit()
                st.success("Notice published.")
                st.rerun()
            else:
                st.error("Title and body are required.")
else:
    st.caption("You have read-only access. Admins can post notices.")

# Filters
c1, c2 = st.columns([2, 1])
q = c1.text_input("🔍 Search", placeholder="Search titles and text")
fcat = c2.selectbox("Category", ["All"] + CATS)

rows = conn.execute("SELECT * FROM notices ORDER BY ts DESC").fetchall()

# Pin urgent to top
rows = sorted(rows, key=lambda r: (r["category"] != "Urgent", r["ts"]), reverse=False)
rows = sorted(rows, key=lambda r: r["ts"], reverse=True)
rows = sorted(rows, key=lambda r: r["category"] != "Urgent")

for n in rows:
    if fcat != "All" and n["category"] != fcat:
        continue
    if q and q.lower() not in (n["title"] + n["body"]).lower():
        continue
    border = "#D64545" if n["category"] == "Urgent" else "#EADFD2"
    st.markdown(
        f"""
        <div style="border-left:4px solid {border};background:#FBF7F1;padding:12px 16px;
                    border-radius:8px;margin-bottom:10px;">
          <div style="font-weight:700;color:#2E2A26;">{n['title']}
            <span style="font-size:11px;color:#fff;background:{border};
                         padding:2px 8px;border-radius:10px;margin-left:8px;">{n['category']}</span>
          </div>
          <div style="color:#5C544B;margin-top:4px;">{n['body']}</div>
          <div style="color:#8A8178;font-size:12px;margin-top:6px;">
            {n['posted_by']} · {n['ts'][:16].replace('T',' ')}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

conn.close()
