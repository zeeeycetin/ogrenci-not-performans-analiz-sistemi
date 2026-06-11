from playwright.sync_api import sync_playwright
import os

SCREENSHOTS = r"C:\Users\zeyne\OneDrive\Masaüstü\ogrenci-not-ve-performans-analiz-sistemi"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    ctx = browser.new_context(viewport={"width": 1400, "height": 900})
    page = ctx.new_page()

    # ── Öğrenci login ───────────────────────────────────────────
    page.goto("http://127.0.0.1:5000/auth/login")
    page.fill("input[name=identifier]", "zeynep@uni.edu.tr")
    page.fill("input[name=password]", "Test1234!")
    page.click("button[type=submit]")
    page.wait_for_load_state("networkidle")
    print(f"After student login: {page.url}")

    # ── Öğrenci aktivite sayfası ────────────────────────────────
    page.goto("http://127.0.0.1:5000/activities/student")
    page.wait_for_load_state("networkidle")
    title = page.title()
    h4 = page.locator("h4").first.text_content() if page.locator("h4").count() else "N/A"
    print(f"Student activities page - title: {title}, h4: {h4}")
    page.screenshot(path=os.path.join(SCREENSHOTS, "screenshot_student_activities.png"), full_page=True)
    print("Student screenshot saved.")

    # ── Çıkış ───────────────────────────────────────────────────
    page.goto("http://127.0.0.1:5000/auth/logout")

    # ── Öğretmen login ──────────────────────────────────────────
    page.goto("http://127.0.0.1:5000/auth/login")
    page.fill("input[name=identifier]", "ahmet@uni.edu.tr")
    page.fill("input[name=password]", "Ogretmen123")
    page.click("button[type=submit]")
    page.wait_for_load_state("networkidle")
    print(f"After teacher login: {page.url}")

    # ── Öğretmen aktivite yönetim sayfası ──────────────────────
    page.goto("http://127.0.0.1:5000/activities/manage")
    page.wait_for_load_state("networkidle")
    title = page.title()
    h4 = page.locator("h4").first.text_content() if page.locator("h4").count() else "N/A"
    print(f"Teacher activities page - title: {title}, h4: {h4}")
    page.screenshot(path=os.path.join(SCREENSHOTS, "screenshot_teacher_activities.png"), full_page=True)
    print("Teacher screenshot saved.")

    browser.close()
    print("DONE")
