import json, sqlite3, requests

DB_FILE = "internships.db"
MODEL = "gemini-3.5-flash-lite"

def score_and_draft(title, company, description, api_key):
    with open("resume_profile.txt", "r", encoding="utf-8") as f:
        profile = f.read()
    prompt = f"""Compare candidate with job. Return ONLY valid JSON with keys:
"score" (integer 0-100) and "cover_letter" (3-4 sentence tailored email).
CANDIDATE:\n{profile}\nJOB:\n{title} at {company}\n{description[:2500]}"""
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent?key={api_key}"
    r = requests.post(url, json={"contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json"}}, timeout=30)
    r.raise_for_status()
    return json.loads(r.json()["candidates"][0]["content"]["parts"][0]["text"])

def analyze_job(job_id, api_key):
    conn = sqlite3.connect(DB_FILE)
    row = conn.execute("SELECT title, company, description FROM internships WHERE id=?", (job_id,)).fetchone()
    if not row: conn.close(); return None
    res = score_and_draft(row[0], row[1], row[2], api_key)
    conn.execute("UPDATE internships SET match_score=?, cover_letter=? WHERE id=?",
        (int(res.get("score", 0)), res.get("cover_letter", ""), job_id))
    conn.commit(); conn.close()
    return res
