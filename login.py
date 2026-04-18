from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

import json


# ===== SETUP =====
service = Service(r"C:\Users\DELL\Projects\scrapy_projects\selenium\chromedriver.exe")
driver = webdriver.Chrome(service=service)
wait = WebDriverWait(driver, 15)

driver.get("http://quotes.toscrape.com/login")

print("🔐 Logging in...")

# ===== LOGIN =====
username = wait.until(EC.presence_of_element_located((By.NAME, "username")))
password = driver.find_element(By.NAME, "password")

username.send_keys("admin")
password.send_keys("admin")

driver.find_element(By.CSS_SELECTOR, "input[type='submit']").click()

# ===== VERIFY LOGIN SUCCESS =====
try:
    wait.until(EC.presence_of_element_located((By.LINK_TEXT, "Logout")))
    print("✅ Login successful")
except:
    print("❌ Login failed")
    driver.quit()
    exit()


# ===== SCRAPE DATA =====
data = []

while True:
    quotes = driver.find_elements(By.CLASS_NAME, "quote")

    for quote in quotes:
        try:
            text = quote.find_element(By.CLASS_NAME, "text").text
        except:
            text = None

        try:
            author = quote.find_element(By.CLASS_NAME, "author").text
        except:
            author = None

        try:
            tags = [tag.text for tag in quote.find_elements(By.CLASS_NAME, "tag")]
        except:
            tags = []

        data.append({
            "text": text,
            "author": author,
            "tags": tags
        })

    # ===== PAGINATION =====
    try:
        next_btn = driver.find_element(By.CSS_SELECTOR, "li.next a")
        next_btn.click()
        wait.until(EC.staleness_of(quotes[0]))
    except:
        print("✅ No more pages")
        break


# ===== SAVE DATA =====
with open("quotes.json", "w", encoding="utf-8") as f:
    json.dump(data, f, indent=4, ensure_ascii=False)

print(f"💾 Saved {len(data)} quotes")

driver.quit()