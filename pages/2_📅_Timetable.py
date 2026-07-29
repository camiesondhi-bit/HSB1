# Page 2 — Weekly timetable: editable grid + current/next class highlight.

import streamlit as st
import pandas as pd
from datetime import datetime
from db import get_conn
from auth import require_login, current_user, page_header

st.set_page_config(page_title="Timetable · hsb1", page_icon="📅", layout="wide")
require_login()
page_header("📅", "Timetable", "Your week at a glance")

user = current_user()
conn = get_conn()
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

rows = conn.execute(
    "SELECT id, day, start, end, subject, room, faculty FROM timetable WHERE user_id=? ORDER BY start",
    (user["id"],),
).fetchall()
df = pd.DataFrame([dict(r) for r in rows]) if rows else pd.DataFrame(
    columns=["id", "day", "start", "end", "subject", "room", "faculty"]
)

# Highlight current / next class today
today = datetime.now().strftime("%A")
now_hm = datetime.now().strftime("%H:%M")
todays = df[df["day"] == today].sort_values("start") if not df.empty else df
if not todays.empty:
    ongoing = todays[(todays["start"] <= now_hm) & (todays["end"] >= now_hm)]
    upcoming = todays[todays["start"] > now_hm]
    if not ongoing.empty:
        r = ongoing.iloc[0]
        st.success(f"🟢 In progress: **{r['subject']}** ({r['start']}–{r['end']}) · {r['room']}")
    elif not upcoming.empty:
        r = upcoming.iloc[0]
        st.info(f"⏭️ Next: **{r['subject']}** at {r['start']} · {r['room']}")
    else:
        st.caption("All classes done for today.")
else:
    st.caption("No classes scheduled today.")

st.markdown("#### ✏️ Edit your timetable")
st.caption("Add, edit or delete rows, then click Save.")
edit_df = df.drop(columns=["id"]) if "id" in df.columns else df
edited = st.data_editor(
    edit_df,
    num_rows="dynamic",
    use_container_width=True,
    column_config={"day": st.column_config.SelectboxColumn("day", options=DAYS)},
    key="tt_editor",
)

if st.button("💾 Save timetable", use_container_width=True):
    try:
        conn.execute("DELETE FROM timetable WHERE user_id=?", (user["id"],))
        for _, r in edited.iterrows():
            if str(r.get("subject", "")).strip():
                conn.execute(
                    "INSERT INTO timetable (user_id, day, start, end, subject, room, faculty) VALUES (?,?,?,?,?,?,?)",
                    (user["id"], r["day"], r["start"], r["end"], r["subject"], r.get("room", ""), r.get("faculty", "")),
                )
        conn.commit()
        st.success("Timetable saved.")
    except Exception as e:
        st.error(f"Could not save: {e}")

st.markdown("#### 📖 Day-by-day view")
for d in DAYS:
    day_rows = df[df["day"] == d] if not df.empty else df
    if not day_rows.empty:
        with st.expander(d):
            for _, r in day_rows.sort_values("start").iterrows():
                st.write(f"**{r['start']}–{r['end']}** · {r['subject']} · {r['room']} · {r['faculty']}")

conn.close()
