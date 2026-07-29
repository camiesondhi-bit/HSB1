# Page 4 — Study room booking with double-booking prevention + my bookings.

import streamlit as st
from datetime import date
from db import get_conn
from auth import require_login, current_user, page_header

st.set_page_config(page_title="Study Rooms · hsb1", page_icon="📚", layout="wide")
require_login()
page_header("📚", "Study Room Booking", "Reserve a quiet space")

user = current_user()
conn = get_conn()

rooms = conn.execute("SELECT name, capacity FROM rooms ORDER BY name").fetchall()
SLOTS = [f"{h:02d}:00-{h+1:02d}:00" for h in range(8, 20)]

st.markdown("#### 🗓️ New booking")
c1, c2, c3 = st.columns(3)
with c1:
    room = st.selectbox("Room", [f"{r['name']} (cap {r['capacity']})" for r in rooms])
    room_name = room.split(" ")[0]
with c2:
    bdate = st.date_input("Date", value=date.today(), min_value=date.today())
with c3:
    slot = st.selectbox("Time slot", SLOTS)
purpose = st.text_input("Purpose", placeholder="e.g. Case prep with team")

if st.button("📌 Book room", use_container_width=True):
    exists = conn.execute(
        "SELECT 1 FROM bookings WHERE room=? AND date=? AND slot=?",
        (room_name, bdate.isoformat(), slot),
    ).fetchone()
    if exists:
        st.error("That room + slot is already booked. Pick another.")
    else:
        try:
            conn.execute(
                "INSERT INTO bookings (user_id, room, date, slot, purpose) VALUES (?,?,?,?,?)",
                (user["id"], room_name, bdate.isoformat(), slot, purpose),
            )
            conn.commit()
            st.success(f"Booked {room_name} on {bdate} at {slot}.")
        except Exception as e:
            st.error(f"Could not book: {e}")

st.markdown("#### 🔍 Availability for selected room & date")
booked = {
    r["slot"]
    for r in conn.execute(
        "SELECT slot FROM bookings WHERE room=? AND date=?", (room_name, bdate.isoformat())
    ).fetchall()
}
cols = st.columns(4)
for i, s in enumerate(SLOTS):
    with cols[i % 4]:
        if s in booked:
            st.markdown(f"🔴 {s}")
        else:
            st.markdown(f"🟢 {s}")

st.markdown("#### 📎 My bookings")
mine = conn.execute(
    "SELECT id, room, date, slot, purpose FROM bookings WHERE user_id=? ORDER BY date, slot",
    (user["id"],),
).fetchall()
if mine:
    for b in mine:
        c1, c2 = st.columns([4, 1])
        c1.write(f"**{b['room']}** · {b['date']} · {b['slot']} — {b['purpose'] or '—'}")
        if c2.button("Cancel", key=f"cancel_{b['id']}"):
            conn.execute("DELETE FROM bookings WHERE id=?", (b["id"],))
            conn.commit()
            st.rerun()
else:
    st.caption("You have no bookings yet.")

conn.close()
