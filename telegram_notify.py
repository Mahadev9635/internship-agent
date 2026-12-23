import os, requests
from finder import fetch_all, is_relevant

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "").strip()

INDIA_PORTALS = [
    ("Internshala — AI/ML WFH", "https://internshala.com/internships/artificial-intelligence,machine-learning-internship/work-from-home/"),
    ("Unstop — AI/Data Internships", "https://unstop.com/internships?oppstatus=open&search=artificial+intelligence"),
    ("Wellfound — India Remote", "https://wellfound.com/role/l/machine-learning-engineer/india"),
    ("LinkedIn — India AI Intern", "https://www.linkedin.com/jobs/search/?keywords=AI%20Intern&location=India&f_TPR=r86400"),
]

def send_telegram(text):
    r = requests.post(
        f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
        json={"chat_id": CHAT_ID, "text": text, "parse_mode": "HTML", "disable_web_page_preview": True},
        timeout=15
    )
    r.raise_for_status()

def main():
    found, seen = [], set()
    for jid, title, comp, loc, url, desc in fetch_all():
        if jid in seen: continue
        seen.add(jid)
        if is_relevant(title, desc, loc):
            found.append((title, comp, loc, url))
        if len(found) >= 6: break

    lines = ["<b>Sir, aaj ki India + Remote AI/ML internships:</b>\n"]
    for i, (title, comp, loc, url) in enumerate(found, start=1):
        lines.append(f'{i}. <b>{title}</b>\n   {comp} ({loc})\n   <a href="{url}">Apply Link</a>\n')
    if not found:
        lines.append("API me aaj koi nayi intern role nahi mili — niche India portals check karo:\n")

    lines.append("<b>India Live Portals (Fresh Today):</b>")
    for name, url in INDIA_PORTALS:
        lines.append(f'• <a href="{url}">{name}</a>')

    send_telegram("\n".join(lines))
    print("Sent India + Remote digest to Telegram!")

if __name__ == "__main__":
    main()
