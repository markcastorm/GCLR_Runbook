import os
import sys
import time
import json
import logging
import random
import subprocess
from datetime import datetime

import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium_stealth import stealth

import config

logger = logging.getLogger(__name__)

def _get_chrome_version():
    """Detects the exact major version of Chrome installed on the OS."""
    if sys.platform == 'win32':
        try:
            import winreg
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r'Software\Google\Chrome\BLBeacon',
            )
            ver = winreg.QueryValueEx(key, 'version')[0]
            return int(ver.split('.')[0])
        except Exception:
            pass
    for cmd in ['google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser']:
        try:
            out = subprocess.check_output(
                [cmd, '--version'], stderr=subprocess.DEVNULL
            ).decode()
            return int(out.strip().split()[-1].split('.')[0])
        except Exception:
            continue
    return None

def _human_delay(lo=1.0, hi=3.0):
    time.sleep(random.uniform(lo, hi))

def setup_driver():
    chrome_options = uc.ChromeOptions()
    
    if config.HEADLESS_MODE:
        chrome_options.add_argument("--headless=new")
    
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    
    # Required for Linux/Docker
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    
    # Fetch exact Chrome major version
    ver = _get_chrome_version()
    logger.info(f"Detected Chrome major version: {ver}")
    
    # Build undetected_chromedriver
    driver = uc.Chrome(options=chrome_options, version_main=ver)
    
    # Determine platform for stealth
    stealth_platform = "Win32" if os.name == "nt" else "Linux x86_64"
    
    # Layer selenium-stealth on top
    stealth(driver,
            languages=["en-US", "en"],
            vendor="Google Inc.",
            platform=stealth_platform,
            webgl_vendor="Intel Inc.",
            renderer="Intel Iris OpenGL Engine",
            fix_hairline=True,
            )
    
    return driver

def check_new_data(latest_date_str):
    """Checks if the latest date is newer than the one saved in last_run_metadata.json."""
    if config.BYPASS_DATE_CHECK:
        return True
    
    if not os.path.exists(config.LAST_RUN_JSON):
        return True
    
    try:
        with open(config.LAST_RUN_JSON, 'r') as f:
            data = json.load(f)
            return data.get("latest_date") != latest_date_str
    except Exception:
        return True

def save_last_run_metadata(latest_date_str):
    with open(config.LAST_RUN_JSON, 'w') as f:
        json.dump({"latest_date": latest_date_str}, f)

def scrape():
    driver = setup_driver()
    wait = WebDriverWait(driver, config.WAIT_TIMEOUT)
    
    try:
        logger.info(f"Navigating to {config.BASE_URL}")
        driver.get(config.BASE_URL)
        _human_delay(2, 4)
        
        # 1. Accept Cookies
        try:
            cookie_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[@data-accept-cookies='true']")))
            driver.execute_script("arguments[0].click();", cookie_btn)
            logger.info("Accepted cookies")
            _human_delay(1, 2)
        except Exception:
            logger.info("Cookie banner not found or already dismissed")

        # 2. Find target publication
        items = driver.find_elements(By.CSS_SELECTOR, "li.gem-c-document-list__item")
        target_link = None
        target_date_str = None
        target_title = None

        for item in items:
            title_el = item.find_element(By.CSS_SELECTOR, ".gem-c-document-list__item-title a")
            date_el = item.find_element(By.CSS_SELECTOR, "time")
            
            pub_date_str = date_el.text.strip() # e.g. "5 June 2026"
            pub_title = title_el.text.strip()
            pub_href = title_el.get_attribute("href")
            
            if config.TARGET_REPORT_DATE:
                if pub_date_str == config.TARGET_REPORT_DATE:
                    target_link = pub_href
                    target_date_str = pub_date_str
                    target_title = pub_title
                    break
            else:
                # Latest report
                target_link = pub_href
                target_date_str = pub_date_str
                target_title = pub_title
                break
        
        if not target_link:
            raise RuntimeError("Could not find target publication link.")
        
        logger.info(f"Selected report: {target_title} ({target_date_str})")
        
        if not check_new_data(target_date_str):
            logger.info("No new data detected. Skipping run.")
            return None

        # 3. Navigate to publication page
        driver.get(target_link)
        _human_delay(2, 3)
        
        # 4. Find HTML version
        attachments = driver.find_elements(By.CSS_SELECTOR, "section.gem-c-attachment")
        html_link = None
        for attachment in attachments:
            attr = attachment.find_element(By.CSS_SELECTOR, ".gem-c-attachment__attribute").text
            if "HTML" in attr:
                html_link = attachment.find_element(By.CSS_SELECTOR, ".gem-c-attachment__title a").get_attribute("href")
                break
        
        if not html_link:
            raise RuntimeError("Could not find HTML version of the report.")
        
        logger.info(f"Navigating to HTML report: {html_link}")
        driver.get(html_link)
        _human_delay(2, 4)
        
        html_content = driver.page_source
        
        # Derive Quarter for master data (e.g. "March 2026" -> "2026-Q1")
        # Simple mapping for now based on title
        quarter = "Unknown"
        if "March" in target_title:
            year = "".join(filter(str.isdigit, target_title))
            quarter = f"{year}-Q1"
        elif "June" in target_title:
            year = "".join(filter(str.isdigit, target_title))
            quarter = f"{year}-Q2"
        elif "September" in target_title:
            year = "".join(filter(str.isdigit, target_title))
            quarter = f"{year}-Q3"
        elif "December" in target_title:
            year = "".join(filter(str.isdigit, target_title))
            quarter = f"{year}-Q4"
            
        return {
            "html": html_content,
            "date_str": target_date_str,
            "quarter": quarter,
            "title": target_title
        }

    finally:
        driver.quit()

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    res = scrape()
    if res:
        print(f"Scraped {res['quarter']} data successfully.")