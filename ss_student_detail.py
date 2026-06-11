from playwright.sync_api import sync_playwright
import os, sys

OUT = r"C:\Users\zeyne\OneDrive\Masaüstü\ogrenci-not-ve-performans-analiz-sistemi"

sys.path.insert(0, OUT)
from dotenv import load_dotenv; load_dotenv()
from app.database.connection import get_db
db = get_db(__import__('os').getenv('MONGO_URI'), __import__('os').getenv('DB_NAME'))
student = db.students.find_one({"full_name": "Zeynep Kaya"})
student_id = str(student["_id"]) if student else None
print("Student ID:", student_id)

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_context(viewport={"width": 1400, "height": 900}).new_page()
    page.goto("http://127.0.0.1:5000/auth/login")
    page.fill("input[name=identifier]", "ahmet@uni.edu.tr")
    page.fill("input[name=password]", "Ogretmen123")
    page.click("button[type=submit]")
    page.wait_for_load_state("networkidle")

    page.goto(f"http://127.0.0.1:5000/students/{student_id}")
    page.wait_for_load_state("networkidle")
    page.screenshot(path=os.path.join(OUT, "ss_student_detail.png"), full_page=True)
    print("Done:", page.url)
    browser.close()
