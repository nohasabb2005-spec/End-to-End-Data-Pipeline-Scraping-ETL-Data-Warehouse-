import os
import time
import random
import re
import csv
import logging
from datetime import datetime

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException, WebDriverException
from bs4 import BeautifulSoup

# =========================
# CONFIG
# =========================
BASE_URL = "https://www.avito.ma/fr/maroc/appartements-%C3%A0_vendre?has_price=true"

os.makedirs("logs", exist_ok=True)
os.makedirs("data/bronze", exist_ok=True)

logging.basicConfig(
    filename="logs/scrap.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# =========================
# DRIVER (DOCKER SAFE FIXED)
# =========================
def create_driver():
    options = webdriver.ChromeOptions()

    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--disable-blink-features=AutomationControlled")

    options.add_argument(
        "user-agent=Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36"
    )

    # IMPORTANT Docker Chromium path
    options.binary_location = "/usr/bin/chromium"

    # FIX Selenium (auto chromedriver via container install)
    driver = webdriver.Chrome(options=options)

    driver.set_page_load_timeout(40)
    return driver

# =========================
# SAFE GET
# =========================
def safe_get(driver, url, retries=3):
    for i in range(retries):
        try:
            driver.get(url)
            return True
        except (TimeoutException, WebDriverException) as e:
            logging.warning(f"Retry {i+1} - {url} - {str(e)}")
            time.sleep(3)
    return False

# =========================
# SCROLL
# =========================
def scroll_page(driver):
    try:
        for _ in range(4):
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)
    except Exception as e:
        logging.warning(f"Scroll error: {e}")

# =========================
# LINKS (FIXED SELENIUM)
# =========================
def get_links(driver, page):

    url = BASE_URL + f"&o={page}"
    logging.info(f"Page {page}")

    if not safe_get(driver, url):
        return []

    time.sleep(4)
    scroll_page(driver)

    links = set()

    try:
        elements = driver.find_elements(By.TAG_NAME, "a")

        for el in elements:
            href = el.get_attribute("href")

            if href and "avito.ma" in href and "/fr/" in href:
                links.add(href.split("?")[0])

    except Exception as e:
        logging.warning(f"Link extraction error: {e}")

    logging.info(f"{len(links)} links found")
    return list(links)

# =========================
# REGEX
# =========================
def extract(pattern, text):
    match = re.search(pattern, text, re.IGNORECASE)
    return match.group() if match else None

# =========================
# SCRAPE AD (ROBUST)
# =========================
def scrape_ad(driver, url):

    if not safe_get(driver, url):
        return None

    time.sleep(random.uniform(2, 4))

    soup = BeautifulSoup(driver.page_source, "html.parser")

    title = soup.find("h1")

    text = soup.get_text(" ", strip=True)

    # fallback ville
    ville = None
    ville_tag = soup.find("span")
    if ville_tag:
        ville = ville_tag.text.strip()

    return {
        "titre": title.text.strip() if title else None,
        "prix": extract(r"\d[\d\s]*DH", text),
        "ville": ville,
        "surface": extract(r"\d+\s*m²", text),
        "chambres": extract(r"\d+\s*(?:chambre|pièce)", text),
        "salles_bain": extract(r"\d+\s*salle", text),
        "etage": extract(r"\d+\s*étage", text),
        "annee": extract(r"20\d{2}", text),
        "lien": url,
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

# =========================
# SAVE
# =========================
def save(data):

    if not data:
        return

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_path = f"data/bronze/avito_{timestamp}.csv"

    with open(file_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)

    logging.info(f"Saved: {file_path} ({len(data)} rows)")

# =========================
# MAIN
# =========================
def main():

    driver = create_driver()
    results = []

    logging.info("SCRAP START")

    for page in range(1, 52):

        links = get_links(driver, page)

        if not links:
            logging.warning(f"Empty page {page}")
            continue

        for i, link in enumerate(links[:15]):

            logging.info(f"[{page}] {i+1} {link}")

            try:
                data = scrape_ad(driver, link)
                if data:
                    results.append(data)
            except Exception as e:
                logging.warning(f"Error: {e}")

            time.sleep(random.uniform(1.5, 3))

        if page % 5 == 0:
            save(results)
            results = []

        if page % 10 == 0:
            driver.quit()
            driver = create_driver()

    driver.quit()

    if results:
        save(results)

    logging.info("SCRAP FINISHED")

if __name__ == "__main__":
    main()