from playwright.sync_api import sync_playwright
import os

OUT = r"C:\Users\zeyne\OneDrive\Masaüstü\ogrenci-not-ve-performans-analiz-sistemi"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_context(viewport={"width": 1400, "height": 900}).new_page()

    page.goto("http://127.0.0.1:5000/auth/login")
    page.fill("input[name=identifier]", "admin@edutrack.com")
    page.fill("input[name=password]", "Admin123")
    page.click("button[type=submit]")
    page.wait_for_load_state("networkidle")

    page.goto("http://127.0.0.1:5000/admin/")
    page.wait_for_load_state("networkidle")
    page.screenshot(path=os.path.join(OUT, "ss_admin_dashboard.png"), full_page=True)
    print("Done:", page.url)
    browser.close()
