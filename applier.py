import os, sys
from playwright.sync_api import sync_playwright

PROFILE = {
    "name": "Nishant Agnihotri", "first": "Nishant", "last": "Agnihotri",
    "email": "nishantagnihotri89@gmail.com", "phone": "+91 70541 48782",
    "linkedin": "https://www.linkedin.com/in/nishant-agnihotri-7b3879309",
    "github": "https://github.com/Mahadev9635",
    "resume": "Nishant_Agnihotri_AI_Resume.pdf",
}

def fill(page, sels, val):
    for s in sels:
        try:
            loc = page.locator(s).first
            if loc.count() > 0 and loc.is_visible(): loc.fill(val); return
        except Exception: pass

def assisted_apply(url):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        page.goto(url, wait_until="domcontentloaded", timeout=30000)
        fill(page, ['input[name*="first" i]', 'input[placeholder*="first name" i]'], PROFILE["first"])
        fill(page, ['input[name*="last" i]', 'input[placeholder*="last name" i]'], PROFILE["last"])
        fill(page, ['input[name*="name" i]', 'input[placeholder*="full name" i]'], PROFILE["name"])
        fill(page, ['input[type="email"]', 'input[name*="email" i]'], PROFILE["email"])
        fill(page, ['input[type="tel"]', 'input[name*="phone" i]'], PROFILE["phone"])
        fill(page, ['input[name*="linkedin" i]', 'input[placeholder*="linkedin" i]'], PROFILE["linkedin"])
        fill(page, ['input[name*="github" i]', 'input[placeholder*="github" i]'], PROFILE["github"])
        if os.path.exists(PROFILE["resume"]):
            fi = page.locator('input[type="file"]')
            if fi.count() > 0:
                try: fi.first.set_input_files(os.path.abspath(PROFILE["resume"]))
                except Exception: pass
        input("Check details & click Submit manually. Press ENTER to close browser...")
        browser.close()

if __name__ == "__main__":
    if len(sys.argv) > 1: assisted_apply(sys.argv[1])
