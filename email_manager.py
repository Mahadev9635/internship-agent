import os, json, base64, requests
from email.message import EmailMessage
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/gmail.modify", "https://www.googleapis.com/auth/gmail.compose"]
MODEL = "gemini-3.5-flash-lite"

def get_gmail_service():
    creds = Credentials.from_authorized_user_file("token.json", SCOPES) if os.path.exists("token.json") else None
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists("credentials.json"):
                raise FileNotFoundError("credentials.json is folder me rakho (Google Cloud Console se).")
            creds = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES).run_local_server(port=0)
        with open("token.json", "w", encoding="utf-8") as f: f.write(creds.to_json())
    return build("gmail", "v1", credentials=creds)

def get_or_create_label(service, name):
    for lbl in service.users().labels().list(userId="me").execute().get("labels", []):
        if lbl["name"] == name: return lbl["id"]
    return service.users().labels().create(userId="me", body={"name": name, "labelListVisibility": "labelShow", "messageListVisibility": "show"}).execute()["id"]

def classify_email(subject, snippet, api_key):
    prompt = f'Classify email as Interview, Assessment, Rejection, or Other. Return ONLY JSON {{"category":"...","reply_draft":"short 2 sentence reply for Interview/Assessment else empty"}}.\nSubject: {subject}\nSnippet: {snippet}'
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent?key={api_key}"
    r = requests.post(url, json={"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"responseMimeType": "application/json"}}, timeout=25)
    r.raise_for_status()
    return json.loads(r.json()["candidates"][0]["content"]["parts"][0]["text"])

def sync_internship_emails(api_key, max_results=10):
    service = get_gmail_service()
    msgs = service.users().messages().list(userId="me", q="internship OR intern OR shortlisted OR interview OR assessment", maxResults=max_results).execute().get("messages", [])
    out = []
    for m in msgs:
        msg = service.users().messages().get(userId="me", id=m["id"], format="metadata", metadataHeaders=["Subject", "From"]).execute()
        h = {x["name"]: x["value"] for x in msg["payload"].get("headers", [])}
        subj, sender, snip, tid = h.get("Subject", "(No Subject)"), h.get("From", ""), msg.get("snippet", ""), msg.get("threadId")
        res = classify_email(subj, snip, api_key)
        cat = res.get("category", "Other")
        if cat in ("Interview", "Assessment", "Rejection"):
            service.users().messages().modify(userId="me", id=m["id"], body={"addLabelIds": [get_or_create_label(service, f"Internship/{cat}")]}).execute()
            reply = res.get("reply_draft", "").strip()
            if reply and cat in ("Interview", "Assessment"):
                em = EmailMessage(); em.set_content(reply); em["To"] = sender; em["Subject"] = f"Re: {subj}"
                service.users().drafts().create(userId="me", body={"message": {"raw": base64.urlsafe_b64encode(em.as_bytes()).decode(), "threadId": tid}}).execute()
        out.append({"subject": subj, "from": sender, "category": cat})
    return out
