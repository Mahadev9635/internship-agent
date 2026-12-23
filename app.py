import os, sqlite3, subprocess, sys, requests
import streamlit as st
from finder import init_db, run_finder
from matcher import analyze_job
from resume_builder import build_ats_resume_pdf

DB_FILE = "internships.db"
STATUSES = ["Found", "Applied", "Interview", "Rejected"]

st.set_page_config(page_title="AI Internship Agent", page_icon="🤖", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
  .hero-box { background: linear-gradient(135deg, #1E3A8A 0%, #312E81 50%, #0F172A 100%); border: 1px solid rgba(96,165,250,0.3); border-radius: 16px; padding: 26px 32px; margin-bottom: 18px; }
  .hero-title { font-size: 2rem; font-weight: 800; color: #F8FAFC; margin: 0 0 6px 0; }
  .hero-sub { color: #CBD5E1; font-size: 0.98rem; margin: 0; }
  .kpi-card { background: #111827; border: 1px solid #1F2937; border-radius: 12px; padding: 16px 20px; text-align: center; }
  .kpi-num { font-size: 1.9rem; font-weight: 800; color: #60A5FA; margin: 0; }
  .kpi-lbl { font-size: 0.85rem; color: #94A3B8; margin: 4px 0 0 0; }
  .badge { display: inline-block; padding: 3px 10px; border-radius: 999px; font-size: 0.78rem; font-weight: 600; margin-right: 6px; }
  .badge-high { background: rgba(16,185,129,0.2); color: #34D399; border: 1px solid rgba(16,185,129,0.4); }
  .badge-mid  { background: rgba(245,158,11,0.2); color: #FBBF24; border: 1px solid rgba(245,158,11,0.4); }
  .badge-low  { background: rgba(239,68,68,0.2);  color: #F87171; border: 1px solid rgba(239,68,68,0.4); }
  .badge-loc  { background: rgba(59,130,246,0.18); color: #93C5FD; border: 1px solid rgba(59,130,246,0.35); }
</style>
""", unsafe_allow_html=True)

init_db().close()

with st.sidebar:
    st.markdown("## Control Center")
    api_key = st.text_input("Gemini API Key (apni key dalo)", value=os.getenv("GEMINI_API_KEY", ""), type="password")
    gmail_url = st.text_input("Gmail Web App URL (optional)", value=os.getenv("GMAIL_WEBAPP_URL", ""), type="password")
    if st.button("Fetch New Internships", type="primary", use_container_width=True):
        with st.spinner("Searching India & Remote APIs..."):
            added = run_finder()
        st.success(f"{added} new internships added!")
        st.rerun()
    st.divider()
    filt = st.selectbox("Filter by Status", ["All"] + STATUSES)
    search_q = st.text_input("Search role or company", placeholder="e.g. Python, ML, Data...")

st.markdown("""
<div class="hero-box">
  <p class="hero-title">AI Internship Agent</p>
  <p class="hero-sub">Public Career Toolkit &nbsp;·&nbsp; India + Remote Internships, AI Match Scoring, ATS Resume Builder &amp; Gmail Sync</p>
</div>
""", unsafe_allow_html=True)

conn = sqlite3.connect(DB_FILE)
all_rows = conn.execute("SELECT status, match_score FROM internships").fetchall()
scored = [sc for _, sc in all_rows if sc is not None]
k1, k2, k3, k4 = st.columns(4)
for col, num, lbl in [
    (k1, len(all_rows), "Total Found"),
    (k2, sum(1 for s, _ in all_rows if s == "Applied"), "Applied"),
    (k3, sum(1 for s, _ in all_rows if s == "Interview"), "Interviews"),
    (k4, f"{round(sum(scored)/len(scored))}%" if scored else "—", "Avg AI Match"),
]:
    col.markdown(f'<div class="kpi-card"><p class="kpi-num">{num}</p><p class="kpi-lbl">{lbl}</p></div>', unsafe_allow_html=True)

st.write("")
tab1, tab2, tab3 = st.tabs(["Internships", "Live Gmail Updates", "ATS Resume Builder"])

with tab1:
    q = "SELECT id, title, company, location, url, status, match_score, cover_letter FROM internships"
    params, clauses = [], []
    if filt != "All": clauses.append("status = ?"); params.append(filt)
    if search_q.strip():
        clauses.append("(LOWER(title) LIKE ? OR LOWER(company) LIKE ?)")
        like = f"%{search_q.strip().lower()}%"; params.extend([like, like])
    if clauses: q += " WHERE " + " AND ".join(clauses)
    rows = conn.execute(q + " ORDER BY match_score DESC NULLS LAST", params).fetchall()

    if not rows:
        st.info("Left sidebar me 'Fetch New Internships' dabao taaki fresh India + Remote roles load hon.")
    for jid, title, comp, loc, url, status, score, letter in rows:
        with st.container(border=True):
            c1, c2, c3 = st.columns([4.2, 1.5, 1.8])
            with c1:
                st.markdown(f"### {title}")
                b = f'<span class="badge badge-loc">{loc}</span>'
                if score is not None:
                    cls = "badge-high" if score >= 75 else ("badge-mid" if score >= 50 else "badge-low")
                    b += f'<span class="badge {cls}">Match: {score}/100</span>'
                st.markdown(f"**{comp}** &nbsp; {b}", unsafe_allow_html=True)
                if score is not None: st.progress(min(max(score, 0), 100) / 100)
            with c2:
                ns = st.selectbox("Status", STATUSES, index=STATUSES.index(status), key=f"st_{jid}")
                if ns != status:
                    conn.execute("UPDATE internships SET status=? WHERE id=?", (ns, jid)); conn.commit(); st.rerun()
            with c3:
                st.link_button("Open Link", url, use_container_width=True)
                if st.button("Auto-Fill Bot", key=f"bot_{jid}", use_container_width=True):
                    subprocess.Popen([sys.executable, "applier.py", url]); st.info("Chromium khul gaya!")
                if st.button("AI Score & Draft", key=f"ai_{jid}", use_container_width=True):
                    if not api_key: st.warning("Gemini API Key dalo!")
                    else:
                        with st.spinner("Analyzing..."): analyze_job(jid, api_key)
                        st.rerun()
            if letter:
                with st.expander("View Tailored Cover Letter / Cold Email"):
                    st.text_area("Copy & paste:", value=letter, height=130, key=f"cl_{jid}")

with tab2:
    if not gmail_url:
        st.info("Left sidebar me apna Apps Script Gmail Web App URL paste karo.")
    elif st.button("Refresh Gmail Emails", type="primary"):
        try:
            items = requests.get(gmail_url, timeout=15).json()
            if not items:
                st.success("Connected! Abhi tak koi Interview/Assessment/Rejection email label nahi hua hai.")
            for it in items:
                cat = it.get("category", "Other")
                cls = "badge-high" if cat == "Interview" else ("badge-mid" if cat == "Assessment" else "badge-low")
                st.markdown(f'<div style="background:#111827;border:1px solid #1F2937;border-radius:10px;padding:12px 16px;margin-bottom:8px;"><span class="badge {cls}">{cat}</span> <b>{it.get("subject","")}</b><br><small style="color:#94A3B8">{it.get("from","")} · {it.get("date","")}</small></div>', unsafe_allow_html=True)
        except Exception as e:
            st.error(f"Error: {e}")

with tab3:
    st.subheader("Create Your Clean, ATS-Friendly Resume (PDF)")
    st.caption("Apni details bharo — instant single-column PDF resume download ready!")
    with st.form("resume_form"):
        r1, r2 = st.columns(2)
        name = r1.text_input("Full Name", value="Your Name")
        location = r2.text_input("City, State, Country", value="Shahjahanpur, Uttar Pradesh, India")
        email = r1.text_input("Email")
        phone = r2.text_input("Phone")
        linkedin = r1.text_input("LinkedIn URL")
        github = r2.text_input("GitHub URL")
        summary = st.text_area("Professional Summary", height=80)
        skills = st.text_area("Skills (comma-separated)", height=70)
        e1, e2, e3 = st.columns([2.5, 1, 1.5])
        exp_title = e1.text_input("Project / Experience Title", placeholder="e.g. AI Trainee — Self-Directed Project")
        exp_date = e2.text_input("Date", placeholder="e.g. May 2025")
        exp_loc = e3.text_input("Location / Mode", placeholder="e.g. Remote")
        exp_bullets = st.text_area("Key Bullet Points (ek line per bullet)", height=100)
        d1, d2, d3 = st.columns([2.5, 1, 1.5])
        degree = d1.text_input("Degree", placeholder="e.g. BCA — AI Specialization")
        grad_year = d2.text_input("Graduation Year", placeholder="e.g. Expected 2027")
        college = d3.text_input("University / College")
        activities = st.text_area("Activities & Interests (ek line per bullet)", height=70)
        submitted = st.form_submit_button("Generate ATS Resume PDF", type="primary")

    if submitted:
        pdf_bytes = build_ats_resume_pdf({
            "name": name, "location": location, "email": email, "phone": phone,
            "linkedin": linkedin, "github": github, "summary": summary, "skills": skills,
            "exp_title": exp_title, "exp_date": exp_date, "exp_loc": exp_loc,
            "exp_bullets": exp_bullets, "degree": degree, "grad_year": grad_year,
            "college": college, "activities": activities,
        })
        fname = f"{name.strip().replace(' ', '_') or 'ATS'}_Resume.pdf"
        st.success("ATS Resume PDF ready!")
        st.download_button("Download Resume PDF", data=pdf_bytes, file_name=fname, mime="application/pdf", type="primary")

conn.close()
