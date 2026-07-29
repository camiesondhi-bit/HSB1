# Page 1 — Digital ID card with QR code + access log.

import streamlit as st
import qrcode
import io
from datetime import datetime
from db import get_conn
from auth import require_login, current_user, page_header

st.set_page_config(page_title="ID Access · hsb1", page_icon="🪪", layout="wide")
require_login()
page_header("🪪", "Digital ID & Access", "Your campus identity")

user = current_user()
conn = get_conn()

left, right = st.columns([1, 1])

with left:
    st.markdown("#### 🪪 Student ID card")
    photo = st.file_uploader("Upload photo (optional)", type=["png", "jpg", "jpeg"])
    st.markdown(
        f"""
        <div style="border-radius:16px;padding:20px;background:linear-gradient(135deg,#F2E9DE,#EADFD2);
                    border:1px solid #E0D3C2;max-width:360px;">
          <div style="font-size:12px;letter-spacing:2px;color:#8A8178;">HSB CAMPUS</div>
          <div style="font-size:22px;font-weight:700;color:#2E2A26;margin-top:6px;">{user['name']}</div>
          <div style="color:#5C544B;margin-top:4px;">{user['program']}</div>
          <div style="color:#5C544B;">Roll: {user['roll_no']}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if photo:
        st.image(photo, width=160, caption="Photo")

with right:
    st.markdown("#### 🔳 Access QR")
    qr = qrcode.make(f"HSB1|{user['id']}|{user['roll_no']}")
    buf = io.BytesIO()
    qr.save(buf, format="PNG")
    st.image(buf.getvalue(), width=200, caption="Scan at gates / library")

    if st.button("📍 Tap in (log access)", use_container_width=True):
        conn.execute(
            "INSERT INTO access_log (user_id, location, ts) VALUES (?,?,?)",
            (user["id"], "Main Gate", datetime.now().isoformat()),
        )
        conn.commit()
        st.success("Access logged.")

st.markdown("#### 🕒 Recent access")
rows = conn.execute(
    "SELECT location, ts FROM access_log WHERE user_id=? ORDER BY ts DESC LIMIT 10",
    (user["id"],),
).fetchall()
if rows:
    st.table([{"Location": r["location"], "Time": r["ts"][:19].replace("T", " ")} for r in rows])
else:
    st.caption("No access entries yet. Tap in above to create one.")

conn.close()
