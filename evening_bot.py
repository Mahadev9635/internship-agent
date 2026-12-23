import sqlite3, subprocess, sys
from finder import run_finder, init_db

def main():
    print("\n=== AI Internship Agent — Evening Check-in ===")
    print("Nayi internships check kar raha hoon...\n")
    added = run_finder()
    init_db().close()

    conn = sqlite3.connect("internships.db")
    rows = conn.execute(
        "SELECT id, title, company, location, url FROM internships WHERE status = 'Found' LIMIT 10"
    ).fetchall()

    if not rows:
        print("Sir, aaj koi nayi pending internship nahi mili.")
        conn.close()
        input("\nBand karne ke liye ENTER dabao...")
        return

    print(f"Sir, aaj {added} nayi aayi hain. Pending list ({len(rows)}):")
    for idx, (jid, title, comp, loc, url) in enumerate(rows, start=1):
        print(f"  {idx}. {title} — {comp} ({loc})")

    ans = input("\nBatao sir, apply kar doon? ('all' / numbers jaise '1,3' / 'nahi'): ").strip().lower()
    if ans in ("nahi", "no", "n", ""):
        print("Theek hai sir, kal phir puchunga!")
        conn.close()
        return

    if ans in ("all", "haan", "yes", "ha", "y"):
        picked = rows
    else:
        nums = [int(x.strip()) for x in ans.split(",") if x.strip().isdigit()]
        picked = [rows[n - 1] for n in nums if 1 <= n <= len(rows)]

    for jid, title, comp, loc, url in picked:
        print(f"\nOpening Auto-Fill Bot for: {title} @ {comp}")
        subprocess.call([sys.executable, "applier.py", url])
        conn.execute("UPDATE internships SET status = 'Applied' WHERE id = ?", (jid,))
        conn.commit()

    conn.close()
    print("\nDone sir! Selected internships 'Applied' mark ho gayi hain.")
    input("Band karne ke liye ENTER dabao...")

if __name__ == "__main__":
    main()
