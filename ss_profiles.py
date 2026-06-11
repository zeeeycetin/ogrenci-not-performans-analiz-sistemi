from playwright.sync_api import sync_playwright
import os

OUT = r"C:\Users\zeyne\OneDrive\Masaüstü\ogrenci-not-ve-performans-analiz-sistemi"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)

    # Öğrenci profili
    page = browser.new_context(viewport={"width": 1400, "height": 900}).new_page()
    page.goto("http://127.0.0.1:5000/auth/login")
    page.fill("input[name=identifier]", "zeynep@uni.edu.tr")
    page.fill("input[name=password]", "Test1234!")
    page.click("button[type=submit]")
    page.wait_for_load_state("networkidle")
    page.goto("http://127.0.0.1:5000/profile")
    page.wait_for_load_state("networkidle")
    page.screenshot(path=os.path.join(OUT, "ss_student_profile.png"), full_page=True)
    print("Student profile done")

    # Öğretmen profili
    page2 = browser.new_context(viewport={"width": 1400, "height": 900}).new_page()
    page2.goto("http://127.0.0.1:5000/auth/login")
    page2.fill("input[name=identifier]", "ahmet@uni.edu.tr")
    page2.fill("input[name=password]", "Ogretmen123")
    page2.click("button[type=submit]")
    page2.wait_for_load_state("networkidle")
    page2.goto("http://127.0.0.1:5000/profile")
    page2.wait_for_load_state("networkidle")
    page2.screenshot(path=os.path.join(OUT, "ss_teacher_profile.png"), full_page=True)
    print("Teacher profile done")

    browser.close()
