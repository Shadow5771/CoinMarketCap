# scraper.py (FINAL VERSION — FULLY STABLE)

import time
import os
import logging
from datetime import datetime, UTC
import pandas as pd
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
import chromedriver_autoinstaller

# ----------------- CONFIG -----------------
TOP_N = 60
DATA_DIR = "data"
SNAPSHOT_FILE = os.path.join(DATA_DIR, "crypto_snapshot.csv")
HISTORY_FILE = os.path.join(DATA_DIR, "crypto_history.csv")

os.makedirs(DATA_DIR, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

# ----------------- HELPERS -----------------
def try_float(x):
    try: return float(x)
    except: return 0.0

def clean_number(text):
    if not text: return 0.0
    t = text.replace("$","").replace(",","").replace("—","").strip()
    if t.startswith("<"): t = t[1:].strip()

    digits = "".join(c for c in t if c.isdigit() or c in ".-")
    try: return float(digits)
    except: return 0.0

def clean_percent(text):
    if not text: return 0.0
    t = text.replace("%","").replace("+","").replace(",","").strip()
    digits = "".join(c for c in t if c.isdigit() or c in ".-")
    try: return float(digits)
    except: return 0.0

def clean_mcap(text):
    if not text: return 0.0
    t = text.replace("$","").replace(",","").strip()

    try:
        if t.endswith("B"): return float(t[:-1]) * 1e9
        if t.endswith("M"): return float(t[:-1]) * 1e6
        if t.endswith("K"): return float(t[:-1]) * 1e3
        digits = "".join(c for c in t if c.isdigit() or c in ".-")
        return float(digits) if digits else 0.0
    except:
        digits = "".join(c for c in t if c.isdigit() or c in ".-")
        return float(digits) if digits else 0.0

def slugify(name):
    return "".join(c for c in name.lower() if c.isalnum() or c==" ").strip().replace(" ","-")


# ----------------- SELENIUM DRIVER -----------------
def create_driver():
    chromedriver_autoinstaller.install()   # auto-download correct version
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--window-size=1920,1080")
    driver = webdriver.Chrome(options=options)
    driver.set_page_load_timeout(40)
    return driver


# ----------------- PARSER -----------------
def parse_coinmarketcap(html):
    soup = BeautifulSoup(html, "lxml")

    rows = soup.select("table tbody tr")
    if not rows:
        raise RuntimeError("No rows found. Layout changed.")

    results = []

    for r in rows[:TOP_N]:
        try:
            name_el = r.select_one("td:nth-of-type(3) a:nth-of-type(2)") or r.select_one("td:nth-of-type(3) a")
            name = name_el.get_text(strip=True)

            symbol_el = r.select_one("td:nth-of-type(3) span")
            symbol = symbol_el.get_text(strip=True)

            price_el = r.select_one("td:nth-of-type(4) a") or r.select_one("td:nth-of-type(4) span")
            price = clean_number(price_el.get_text(strip=True))

            change_el = r.select_one("td:nth-of-type(6)")
            change = clean_percent(change_el.get_text(strip=True))

            mcap_el = (r.select_one("td:nth-of-type(8) p") or 
                       r.select_one("td:nth-of-type(7) p") or 
                       r.select_one("td:nth-of-type(7)"))
            mcap = clean_mcap(mcap_el.get_text(strip=True))

            vol_el = (r.select_one("td:nth-of-type(7) a") or
                      r.select_one("td:nth-of-type(8) a") or
                      r.select_one("td:nth-of-type(7)"))
            volume = clean_mcap(vol_el.get_text(strip=True))

            results.append({
                "id": slugify(name),
                "name": name,
                "symbol": symbol,
                "current_price": price,
                "market_cap": mcap,
                "total_volume": volume,
                "price_change_24h": change
            })
        except:
            continue

    return results


# ----------------- SCRAPER -----------------
def scrape():
    url = "https://coinmarketcap.com/"
    logging.info("Loading: %s", url)

    driver = create_driver()
    driver.get(url)

    # Wait for JS to load
    time.sleep(4)

    # Scroll to load all 60 rows
    for _ in range(12):
        driver.execute_script("window.scrollBy(0, 500);")
        time.sleep(0.6)

    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    time.sleep(2)

    html = driver.page_source
    driver.quit()

    records = parse_coinmarketcap(html)
    logging.info("Parsed %d coins", len(records))

    return records


# ----------------- SAVE DATA -----------------
def save_records(records):
    if not records:
        logging.error("No data to save.")
        return

    df = pd.DataFrame(records)
    df["scrape_time"] = datetime.now(UTC).isoformat()

    # Save snapshot
    df.to_csv(SNAPSHOT_FILE, index=False)
    logging.info("Saved snapshot → %s", SNAPSHOT_FILE)

    # Save history
    if os.path.exists(HISTORY_FILE):
        df.to_csv(HISTORY_FILE, mode="a", index=False, header=False)
    else:
        df.to_csv(HISTORY_FILE, index=False)
    logging.info("Saved history → %s", HISTORY_FILE)


# ----------------- MAIN -----------------
if __name__ == "__main__":
    logging.info("Scraper started (TOP %d)", TOP_N)
    data = scrape()
    save_records(data)
    logging.info("Scraper finished successfully.")
