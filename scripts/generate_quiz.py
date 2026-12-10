import json
import os
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
import requests

API_KEY = os.environ.get("GEMINI_API_KEY")
if not API_KEY:
    print("Error: GEMINI_API_KEY environment variable not set.", file=sys.stderr)
    sys.exit(1)

IST = timezone(timedelta(hours=5, minutes=30))
now_ist = datetime.now(IST)
date_str = now_ist.strftime("%Y-%m-%d")
display_date = now_ist.strftime("%d %b %Y (%A)")

event_name = os.environ.get("GITHUB_EVENT_NAME", "workflow_dispatch")
target_time_str = (os.environ.get("QUIZ_TIME_IST") or "07:00").strip()
custom_chapter = (os.environ.get("CUSTOM_CHAPTER") or "").strip()

out_path = Path("data/daily_quiz.json")
state_path = Path("data/state.json")

if event_name == "schedule":
    try:
        target_hour, target_min = map(int, target_time_str.split(":"))
    except ValueError:
        target_hour, target_min = 7, 0

    current_minutes = now_ist.hour * 60 + now_ist.minute
    target_minutes = target_hour * 60 + target_min

    if current_minutes < target_minutes:
        print(f"Current IST time {now_ist.strftime('%H:%M')} is before target {target_hour:02d}:{target_min:02d}. Skipping.")
        sys.exit(0)

    if out_path.exists():
        try:
            existing = json.loads(out_path.read_text(encoding="utf-8"))
            if existing.get("date") == date_str:
                print(f"Quiz for {date_str} is already generated. Skipping.")
                sys.exit(0)
        except Exception:
            pass

CHAPTERS = [
    ("Physics", "Ch 9: Light - Reflection and Refraction", "English"),
    ("SST (History)", "Ch 1: The Rise of Nationalism in Europe", "English"),
    ("Chemistry", "Ch 1: Chemical Reactions and Equations", "English"),
    ("Biology", "Ch 5: Life Processes", "English"),
    ("SST (Civics)", "Ch 1: Power Sharing", "English"),
    ("English", "Grammar: Tenses, Modals & Subject-Verb Concord", "English"),
    ("Physics", "Ch 10: The Human Eye and the Colourful World", "English"),
    ("SST (Geography)", "Ch 1: Resources and Development", "English"),
    ("Chemistry", "Ch 2: Acids, Bases and Salts", "English"),
    ("Biology", "Ch 6: Control and Coordination", "English"),
    ("SST (Economics)", "Ch 1: Development", "English"),
    ("Hindi", "व्याकरण: रचना के आधार पर वाक्य भेद, वाच्य और पद परिचय", "Hindi (Devanagari)"),
    ("Physics", "Ch 11: Electricity", "English"),
    ("SST (History)", "Ch 2: Nationalism in India", "English"),
    ("Chemistry", "Ch 3: Metals and Non-metals", "English"),
    ("Biology", "Ch 7: How do Organisms Reproduce?", "English"),
    ("SST (Civics)", "Ch 2: Federalism", "English"),
    ("English", "First Flight: A Letter to God & Nelson Mandela", "English"),
    ("Physics", "Ch 12: Magnetic Effects of Electric Current", "English"),
    ("SST (Geography)", "Ch 4: Agriculture", "English"),
    ("Chemistry", "Ch 4: Carbon and its Compounds", "English"),
    ("Biology", "Ch 8: Heredity", "English"),
    ("SST (Economics)", "Ch 2: Sectors of the Indian Economy & Money and Credit", "English"),
    ("Hindi", "क्षितिज भाग-2: सूरदास के पद और राम-लक्ष्मण-परशुराम संवाद", "Hindi (Devanagari)"),
    ("Biology", "Ch 13: Our Environment", "English"),
    ("SST (Civics)", "Ch 4: Political Parties & Outcomes of Democracy", "English"),
    ("SST (Geography)", "Ch 5: Minerals & Manufacturing Industries", "English"),
]

state = {"next_index": 0}
if state_path.exists():
    try:
        state = json.loads(state_path.read_text(encoding="utf-8"))
    except Exception:
        pass

idx = state.get("next_index", 0) % len(CHAPTERS)

if custom_chapter:
    subject = "Custom Chapter"
    chapter = custom_chapter
    language = "English"
else:
    subject, chapter, language = CHAPTERS[idx]


def is_valid_question(q):
    return (
        isinstance(q, dict)
        and isinstance(q.get("q"), str)
        and isinstance(q.get("options"), list)
        and len(q["options"]) == 4
        and isinstance(q.get("answer"), int)
        and 0 <= q["answer"] <= 3
    )


def generate_set(set_num, focus_desc):
    url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-latest:generateContent"
    headers = {
        "Content-Type": "application/json",
        "X-goog-api-key": API_KEY
    }
    prompt = f"""Generate exactly 25 Class 10 NCERT/CBSE multiple-choice questions strictly from ONLY this single chapter:
Subject: {subject}
Chapter: {chapter}
Set Focus: {focus_desc}
Language: {language}

Rules:
1. Return ONLY a valid JSON array of 25 objects.
2. Each object must have: "q" (question), "options" (4 short strings), "answer" (0-3), "explanation" (1 short sentence).
3. Keep questions crisp and strictly from this chapter."""

    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseMimeType": "application/json",
            "temperature": 0.7
        }
    }

    max_attempts = 6
    for attempt in range(max_attempts):
        try:
            resp = requests.post(url, headers=headers, json=payload, timeout=240)
            resp.raise_for_status()
            data = resp.json()
            text = data["candidates"][0]["content"]["parts"][0]["text"]
            questions = json.loads(text)
            if isinstance(questions, list):
                good = [q for q in questions if is_valid_question(q)]
                for q in good:
                    q.setdefault("explanation", "")
                if len(good) >= 20:
                    return good[:25]
                print(f"Set {set_num}: only {len(good)} valid questions, retrying.", file=sys.stderr)
        except Exception as e:
            print(f"Set {set_num} attempt {attempt + 1}/{max_attempts} failed: {e}", file=sys.stderr)
        if attempt < max_attempts - 1:
            wait = 30 * (attempt + 1)
            print(f"Waiting {wait}s before retry...", file=sys.stderr)
            time.sleep(wait)
    raise ValueError(f"Set {set_num} failed after {max_attempts} attempts")


print(f"Generating 1-chapter quiz for {display_date}: {subject} - {chapter}")
set1 = generate_set(1, "Core Concepts, Definitions & NCERT Basics (25 Qs)")
set2 = generate_set(2, "Board Exam Tricky, Case-Based & Numericals (25 Qs)")

output = {
    "date": date_str,
    "display_date": display_date,
    "subject": subject,
    "chapter": chapter,
    "sets": [
        {
            "id": "set1",
            "title": "Set 1 (25 Qs)",
            "topic": f"{chapter} — Core Concepts",
            "questions": set1
        },
        {
            "id": "set2",
            "title": "Set 2 (25 Qs)",
            "topic": f"{chapter} — Board Level",
            "questions": set2
        }
    ]
}

out_path.parent.mkdir(parents=True, exist_ok=True)
out_path.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")

# Chapter counter sirf success ke baad aage badhta hai
if not custom_chapter:
    state["next_index"] = (idx + 1) % len(CHAPTERS)
    state_path.parent.mkdir(parents=True, exist_ok=True)
    state_path.write_text(json.dumps(state, indent=2), encoding="utf-8")

print(f"Saved {len(set1)} + {len(set2)} questions for {chapter}")
