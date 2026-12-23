import sqlite3, requests

DB_FILE = "internships.db"
GOOD_TITLE = ["intern", "trainee", "junior", "entry", "fresher", "graduate", "associate", "apprentice"]
DOMAIN = ["ai", "machine learning", "ml", "data", "python", "deep learning", "nlp", "llm", "analyst", "developer"]
BAD_TITLE = ["senior", "sr.", "lead", "principal", "staff", "manager", "director", "architect", "head of", "vp"]
INDIA_OK = ["india", "worldwide", "anywhere", "global", "apac", "remote", "asia", "bengaluru", "bangalore", "delhi", "noida", "gurgaon", "hyderabad", "pune", "mumbai", "lucknow"]

def init_db():
    conn = sqlite3.connect(DB_FILE)
    conn.execute("""CREATE TABLE IF NOT EXISTS internships (
        id TEXT PRIMARY KEY, title TEXT, company TEXT, location TEXT,
        url TEXT, description TEXT, status TEXT DEFAULT 'Found',
        match_score INTEGER, cover_letter TEXT)""")
    conn.commit()
    return conn

def is_relevant(title, desc, loc=""):
    t = title.lower()
    if any(b in t for b in BAD_TITLE): return False
    is_junior = any(g in t for g in GOOD_TITLE)
    is_tech = any(d in (t + " " + desc[:800].lower()) for d in DOMAIN)
    loc_ok = (not loc) or any(k in loc.lower() for k in INDIA_OK)
    return is_junior and is_tech and loc_ok

def fetch_all():
    jobs = []
    for term in ["intern", "ai intern", "data intern", "machine learning", "python"]:
        try:
            r = requests.get(f"https://remotive.com/api/remote-jobs?search={term}", timeout=12)
            if r.ok:
                for j in r.json().get("jobs", []):
                    jobs.append(("rem_" + str(j["id"]), j.get("title",""), j.get("company_name","Unknown"),
                                 j.get("candidate_required_location","Remote"), j.get("url",""), j.get("description","")))
        except Exception: pass
    try:
        r = requests.get("https://jobicy.com/api/v2/remote-jobs?count=50&geo=india", timeout=12)
        if r.ok:
            for j in r.json().get("jobs", []):
                jobs.append(("job_in_" + str(j["id"]), j.get("jobTitle",""), j.get("companyName","Unknown"),
                             j.get("jobGeo","India"), j.get("url",""), j.get("jobDescription","")))
    except Exception: pass
    try:
        r = requests.get("https://www.arbeitnow.com/api/job-board-api", timeout=12)
        if r.ok:
            for j in r.json().get("data", []):
                jobs.append(("arb_" + str(j.get("slug","")), j.get("title",""), j.get("company_name","Unknown"),
                             j.get("location","Remote"), j.get("url",""), j.get("description","")))
    except Exception: pass
    return jobs

def run_finder():
    conn = init_db()
    cur, added = conn.cursor(), 0
    for jid, title, comp, loc, url, desc in fetch_all():
        if is_relevant(title, desc, loc):
            cur.execute("INSERT OR IGNORE INTO internships (id,title,company,location,url,description) VALUES (?,?,?,?,?,?)",
                (jid, title, comp, loc, url, desc[:4000]))
            if cur.rowcount > 0: added += 1
    conn.commit(); conn.close()
    return added

if __name__ == "__main__":
    print(f"Done! {run_finder()} India/Worldwide intern roles save hui.")
