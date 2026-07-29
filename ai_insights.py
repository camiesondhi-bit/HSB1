# ai_insights.py — growth reflection for the Failure Resume.
# Uses the Anthropic API if ANTHROPIC_API_KEY is set; otherwise a local summarizer.

import os
from collections import Counter
from dotenv import load_dotenv

load_dotenv()


def _local_summary(entries):
    """Rule-based, personalized growth summary that never needs a network."""
    if not entries:
        return "Log your first setback to see how much you've grown."

    n = len(entries)
    cats = Counter(e["category"] for e in entries)
    top_cat, top_n = cats.most_common(1)[0]

    # tag frequency
    tag_words = []
    for e in entries:
        if e.get("tags"):
            tag_words += [t.strip() for t in e["tags"].split(",") if t.strip()]
    top_tags = ", ".join(t for t, _ in Counter(tag_words).most_common(3)) or "resilience"

    # rough timeline signal
    dates = sorted(e["date"] for e in entries)
    span = f"{dates[0]} → {dates[-1]}" if len(dates) > 1 else dates[0]

    lines = [
        f"You've logged **{n} setback{'s' if n != 1 else ''}** across {len(cats)} "
        f"categor{'ies' if len(cats) != 1 else 'y'} ({span}).",
        f"Your most common growth area has been **{top_cat}** ({top_n} entries) — "
        f"a clear sign you keep putting yourself in the arena.",
        f"Recurring themes in your lessons point to strengths in **{top_tags}**.",
        "Every entry here is proof you tried, reflected, and adjusted. "
        "That loop — attempt, learn, retry — is exactly what growth looks like.",
    ]
    return "\n\n".join(lines)


def generate_growth_insight(entries):
    """
    entries: list of dicts with keys category, title, what_happened, lesson, tags, date.
    Returns a short, encouraging, specific reflection string.
    """
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        return _local_summary(entries)

    try:
        import anthropic

        client = anthropic.Anthropic(api_key=api_key)

        # Anonymize: only category + lesson + tags go to the model.
        payload = "\n".join(
            f"- [{e['category']}] lesson: {e['lesson']} (tags: {e.get('tags','')})"
            for e in entries
        )
        prompt = (
            "These are setbacks a student logged in their 'Failure Resume', with the "
            "lessons they took away. Write a short (120-160 words), warm, HONEST reflection "
            "on how they've grown: name specific patterns, recurring strengths, and how they "
            "seem to have evolved over time. Be encouraging but not flattering or generic. "
            "Address the student as 'you'.\n\n"
            f"{payload}"
        )
        msg = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=400,
            messages=[{"role": "user", "content": prompt}],
        )
        text = "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")
        return text.strip() or _local_summary(entries)
    except Exception:
        # Any failure (no package, network, quota) -> graceful fallback.
        return _local_summary(entries)
