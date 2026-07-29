# hsb1 — Campus Super-App 🎓

A unified campus companion built with **Streamlit + SQLite**. One app for:

- 🪪 **Digital ID & Access** — student ID card, QR code, access log
- 📅 **Timetable** — editable weekly schedule with current/next-class highlight
- 🍽️ **Mess Menu** — weekly menu, today's meals, star ratings
- 📚 **Study Room Booking** — double-booking-proof room reservations
- 📢 **Notices** — searchable, filterable board with urgent pinning
- 🎥 **Cafeteria Queue & Pre-Order** — camera/mock queue tracking + load-balanced meal pre-ordering to cut congestion
- 💪 **Failure Resume** — log rejections, failed interviews, losses & lessons; AI shows how you've grown; anonymized "Wall of Lessons" for juniors

No paid services. Runs fully offline (the AI feature optionally uses the Anthropic API, but falls back to a local summarizer).

---

## Run it in VS Code (macOS / zsh) — copy-paste, step by step

**1. Open the project folder in VS Code**
```bash
cd ~/Downloads/hsb1
code .
```

**2. Create a virtual environment**
```bash
python3 -m venv venv
```

**3. Activate it**
```bash
source venv/bin/activate
```

**4. Upgrade pip**
```bash
pip install --upgrade pip
```

**5. Install dependencies**
```bash
pip install -r requirements.txt
```

**6. Run the app**
```bash
streamlit run app.py
```

**7. Open in browser** (Streamlit opens it automatically; if not, visit)
```
http://localhost:8501
```

**8. Log in with the demo account**
```
username: demo
password: demo123
```
Admin account (can post notices):
```
username: admin
password: admin123
```

**9. Stop the app** when done — in the terminal press `Ctrl + C`.

---

## Optional: enable AI-written growth reflections

The Failure Resume works without this (local summarizer). For a richer, AI-written reflection:

**1. Copy the env template**
```bash
cp .env.example .env
```
**2. Edit `.env` and paste your key**
```
ANTHROPIC_API_KEY=your_key_here
```
Restart the app. If the key is missing or the call fails, it silently falls back.

---

## Camera notes (Cafeteria Queue page)

- **Demo mode is ON by default** — use the slider to simulate a queue. No camera needed.
- To use a real webcam, toggle demo mode **off** and click **Scan queue now**. macOS will ask for camera permission the first time (System Settings → Privacy & Security → Camera → allow your terminal / VS Code).
- Face detection uses OpenCV Haar cascades (CPU only, no GPU, no paid API).

---

## Push to GitHub (optional)

```bash
git init
git add .
git commit -m "Initial commit: hsb1 campus super-app"
git branch -M main
git remote add origin https://github.com/<your-username>/hsb1.git
git push -u origin main
```
`data/*.db` and `.env` are git-ignored, so no secrets or local data get pushed.

---

## Project structure

```
hsb1/
├── app.py                 # login gate + home dashboard
├── db.py                  # SQLite schema + seed data
├── auth.py                # login/register + shared header
├── ai_insights.py         # growth reflection (API + local fallback)
├── queue_tracker.py       # OpenCV queue count + mock mode
├── pages/                 # the 7 feature pages
├── .streamlit/config.toml # theme
├── requirements.txt
├── .env.example
└── .gitignore
```

## Troubleshooting

- **`command not found: streamlit`** → make sure the venv is active (step 3) and deps installed (step 5).
- **`opencv` install is slow/heavy** → it's only needed for live camera; the app still runs in demo mode if it's missing.
- **Reset all data** → delete `data/hsb1.db` and restart; it re-seeds automatically.
