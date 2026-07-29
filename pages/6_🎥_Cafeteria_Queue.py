# Page 6 — Cafeteria queue tracking (camera/mock) + load-balanced meal pre-order.

import streamlit as st
import plotly.graph_objects as go
from datetime import datetime
from db import get_conn
from auth import require_login, current_user, page_header
from queue_tracker import status_from_count, mock_count, live_count

st.set_page_config(page_title="Cafeteria · hsb1", page_icon="🎥", layout="wide")
require_login()
page_header("🎥", "Cafeteria Queue & Pre-Order", "Beat the rush")

user = current_user()
conn = get_conn()

if "queue_history" not in st.session_state:
    st.session_state.queue_history = []

# ---------------- Queue tracking ----------------
st.markdown("#### 🎥 Live queue status")
mock = st.toggle("Demo mode (no camera)", value=True,
                 help="Turn off to use your webcam via OpenCV.")

count = None
if mock:
    slider_val = st.slider("Simulated people in queue", 0, 25, 8)
    count = mock_count(slider_val)
    st.caption("Demo mode — count is simulated.")
else:
    if st.button("📸 Scan queue now"):
        c, err = live_count()
        if err:
            st.error(err + " Falling back to demo mode is recommended.")
        else:
            count = c
            st.caption("Live — estimated from a webcam frame (face detection).")

if count is not None:
    label, color, wait = status_from_count(count)
    st.session_state.queue_history.append(count)
    c1, c2, c3 = st.columns(3)
    c1.metric("People in queue", count)
    c2.markdown(f"<h3 style='color:{color};'>{label}</h3>", unsafe_allow_html=True)
    c3.metric("Est. wait", f"~{wait} min")

    hist = st.session_state.queue_history[-20:]
    fig = go.Figure(go.Scatter(y=hist, mode="lines+markers", line=dict(color="#C99A5B")))
    fig.update_layout(height=220, margin=dict(l=10, r=10, t=10, b=10),
                      yaxis_title="count", xaxis_title="reading")
    st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# ---------------- Meal pre-order ----------------
st.markdown("#### 🍔 Pre-order & skip the line")
st.caption("Pre-ordering spreads demand across pickup slots, cutting congestion at the counter.")

items = conn.execute("SELECT name, price, prep_min FROM food_items").fetchall()
SLOTS = [f"{h:02d}:00" for h in range(11, 16)]

c1, c2 = st.columns(2)
with c1:
    item = st.selectbox("Item", [f"{i['name']} — ₹{i['price']:.0f}" for i in items])
    item_name = item.split(" — ")[0]
    item_price = next(i["price"] for i in items if i["name"] == item_name)
with c2:
    desired = st.selectbox("Preferred pickup", SLOTS)

# Load balancing: count existing orders per slot, suggest the lightest near the desired one.
def slot_load(slot):
    return conn.execute(
        "SELECT COUNT(*) c FROM orders WHERE pickup_slot=? AND status!='Collected'", (slot,)
    ).fetchone()["c"]

suggested = desired
if slot_load(desired) >= 3:  # busy
    suggested = min(SLOTS, key=lambda s: slot_load(s))
    st.warning(f"{desired} is busy. Suggested lighter slot: **{suggested}**.")

pickup = st.radio("Confirm pickup slot", sorted({desired, suggested}), horizontal=True)

if st.button("🧾 Place pre-order", use_container_width=True):
    try:
        cur = conn.execute(
            "INSERT INTO orders (user_id, item, price, pickup_slot, status, ts) VALUES (?,?,?,?,?,?)",
            (user["id"], item_name, item_price, pickup, "Placed", datetime.now().isoformat()),
        )
        conn.commit()
        st.success(f"Order #{cur.lastrowid} placed — pick up at {pickup}. Show this number at the counter.")
    except Exception as e:
        st.error(f"Could not place order: {e}")

st.markdown("#### 🧾 My orders")
mine = conn.execute(
    "SELECT id, item, price, pickup_slot, status FROM orders WHERE user_id=? ORDER BY id DESC",
    (user["id"],),
).fetchall()
if mine:
    st.table([
        {"Order #": o["id"], "Item": o["item"], "₹": f"{o['price']:.0f}",
         "Pickup": o["pickup_slot"], "Status": o["status"]}
        for o in mine
    ])
else:
    st.caption("No orders yet.")

conn.close()
