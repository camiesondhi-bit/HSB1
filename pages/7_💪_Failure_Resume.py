# Page 7 — Failure Resume: log setbacks + lessons, see growth, share with juniors.

import streamlit as st
from datetime import date
from collections import defaultdict
from db import get_conn
from auth import require_login, current_user, page_header
from ai_insights import generate_growth_insight

st.set_page_config(page_title="Failure Resume · hsb1", page_icon="💪", layout="wide")
require_login()
page_header("💪", "Failure Resume", "A portfolio of resilience — not achievements")

st.markdown(
    "<div style='background:#F2E9DE;padding:12px 16px;border-radius:10px;color:#5C544B;'>"
    "This is a safe space. Log the rejections, the flubbed interviews, the losses — and what "
    "each one taught you. Over time, you'll see exactly how far you've come. And your lessons "
    "can quietly help juniors who are where you once were.</div>",
    unsafe_allow_html=True,
)

user = current_user()
conn = get_conn()
CATS = ["Rejected Internship", "Failed Interview", "Case Competition Loss", "Mistake / Misstep", "Other"]

tab_log, tab_timeline, tab_growth, tab_wall = st.tabs(
    ["➕ Log a setback", "🧭 My timeline", "📈 My growth", "🧱 Wall of Lessons"]
)

# ---------- Log ----------
with tab_log:
    cat = st.selectbox("Category", CATS)
    title = st.text_input("Title", placeholder="e.g. Rejected from XYZ summer internship")
    what = st.text_area("What happened", placeholder="A sentence or two.")
    lesson = st.text_area("Lesson learned *", placeholder="The single most important takeaway.")
    tags = st.text_input("Tags (comma-separated skills)", placeholder="communication, structuring")
    d = st.date_input("Date", value=date.today())
    share = st.checkbox("Share this lesson anonymously on the Wall of Lessons")
    if st.button("Save entry", use_container_width=True):
        if not lesson.strip():
            st.error("The lesson is the whole point — please add one.")
        else:
            conn.execute(
                "INSERT INTO failures (user_id, category, title, what_happened, lesson, tags, date, shareable) "
                "VALUES (?,?,?,?,?,?,?,?)",
                (user["id"], cat, title, what, lesson, tags, d.isoformat(), 1 if share else 0),
            )
            conn.commit()
            st.success("Logged. Every entry here is proof you tried.")
            st.rerun()

# fetch my entries
mine = conn.execute(
    "SELECT * FROM failures WHERE user_id=? ORDER BY date DESC", (user["id"],)
).fetchall()
entries = [dict(r) for r in mine]

# ---------- Timeline ----------
with tab_timeline:
    if not entries:
        st.info("Log your first setback to start your timeline.")
    else:
        by_year = defaultdict(list)
        for e in entries:
            by_year[e["date"][:4]].append(e)
        for yr in sorted(by_year, reverse=True):
            st.markdown(f"### {yr}")
            for e in by_year[yr]:
                c1, c2 = st.columns([6, 1])
                with c1:
                    st.markdown(
                        f"""
                        <div style="border-left:4px solid #C99A5B;background:#FBF7F1;
                                    padding:12px 16px;border-radius:8px;margin-bottom:10px;">
                          <div style="font-size:12px;color:#8A8178;">{e['date']} · {e['category']}</div>
                          <div style="font-weight:700;color:#2E2A26;">{e['title']}</div>
                          <div style="color:#5C544B;margin-top:2px;">{e['what_happened'] or ''}</div>
                          <div style="margin-top:6px;color:#2E7D5B;">💡 <b>Lesson:</b> {e['lesson']}</div>
                          <div style="color:#8A8178;font-size:12px;margin-top:4px;">{e['tags'] or ''}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                if c2.button("🗑️", key=f"del_{e['id']}"):
                    conn.execute("DELETE FROM failures WHERE id=?", (e["id"],))
                    conn.commit()
                    st.rerun()

# ---------- Growth ----------
with tab_growth:
    cats = {e["category"] for e in entries}
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Setbacks logged", len(entries))
    c2.metric("Lessons captured", sum(1 for e in entries if e["lesson"]))
    c3.metric("Categories", len(cats))
    c4.metric("Shared", sum(1 for e in entries if e["shareable"]))

    st.markdown("#### 🌱 How far you've come")
    if st.button("Show how far I've come", use_container_width=True):
        with st.spinner("Reflecting on your journey..."):
            insight = generate_growth_insight(entries)
        st.markdown(
            f"<div style='background:#EAF4EE;padding:16px;border-radius:12px;color:#22503A;'>{insight}</div>",
            unsafe_allow_html=True,
        )
        st.caption("Tip: set ANTHROPIC_API_KEY for a richer, AI-written reflection.")

# ---------- Wall of Lessons ----------
with tab_wall:
    st.caption("Anonymized lessons shared by students across campus. No names — just hard-won wisdom.")
    shared = conn.execute(
        "SELECT category, lesson, tags FROM failures WHERE shareable=1 ORDER BY id DESC LIMIT 100"
    ).fetchall()
    if not shared:
        st.info("No shared lessons yet. Be the first to help a junior.")
    else:
        for s in shared:
            st.markdown(
                f"""
                <div style="background:#FBF7F1;border:1px solid #EADFD2;border-radius:8px;
                            padding:12px 16px;margin-bottom:8px;">
                  <span style="font-size:11px;color:#fff;background:#C99A5B;
                               padding:2px 8px;border-radius:10px;">{s['category']}</span>
                  <div style="color:#2E2A26;margin-top:6px;">💡 {s['lesson']}</div>
                  <div style="color:#8A8178;font-size:12px;margin-top:4px;">{s['tags'] or ''}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

conn.close()
