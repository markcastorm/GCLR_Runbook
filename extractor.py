import re
import logging
from datetime import datetime
from bs4 import BeautifulSoup
import config

logger = logging.getLogger(__name__)

def parse_value(text):
    """Extracts numeric value from text like '£76.84 billion'."""
    match = re.search(r'£([\d,.]+)\s+billion', text)
    if match:
        return match.group(1).replace(',', '')
    return None

def format_quarter(title):
    """Converts 'March 2026' in title to '2026-Q1'."""
    year_match = re.search(r'(\d{4})', title)
    if not year_match:
        return "Unknown"
    year = year_match.group(1)
    
    if "March" in title:
        return f"{year}-Q1"
    elif "December" in title:
        return f"{year}-Q4"
    elif "September" in title:
        return f"{year}-Q3"
    elif "June" in title:
        return f"{year}-Q2"
    return "Unknown"

def format_release_date(date_text):
    """Converts '5 June 2026' to '2026-06-05T11:00:00'."""
    date_text = date_text.replace('Updated ', '').strip()
    try:
        dt = datetime.strptime(date_text, '%d %B %Y')
        return dt.strftime('%Y-%m-%dT11:00:00')
    except Exception:
        return None

def extract(html):
    """
    Parses the headline figures and header metadata from the report HTML.
    Returns a dictionary of mapped values and metadata.
    """
    soup = BeautifulSoup(html, 'html.parser')
    
    # 1. Extract Header Metadata
    title_el = soup.find('h1', class_='gem-c-heading__text')
    title = title_el.get_text(strip=True) if title_el else "Unknown"
    
    updated_el = soup.find('p', class_='gem-c-inverse-header__subtext')
    updated_text = updated_el.get_text(strip=True) if updated_el else ""
    
    quarter = format_quarter(title)
    release_date_iso = format_release_date(updated_text)
    
    # 2. Extract Headline Figures
    headline_header = soup.find('h2', id='headline-figures')
    if not headline_header:
        headline_header = soup.find(lambda tag: tag.name == "h2" and "Headline figures" in tag.text)
    
    if not headline_header:
        raise RuntimeError("Could not find 'Headline figures' section in HTML.")
    
    figures_list = headline_header.find_next('ul')
    if not figures_list:
        raise RuntimeError("Could not find figures list under 'Headline figures'.")
    
    items = figures_list.find_all('li')
    data = {
        "metadata": {
            "title": title,
            "quarter": quarter,
            "release_date": updated_text.replace('Updated ', '').strip(),
            "release_date_iso": release_date_iso
        },
        "figures": {}
    }
    
    for item in items:
        text = item.get_text(strip=True)
        if ':' not in text:
            continue
            
        parts = text.split(':', 1)
        val_text = parts[0].strip()
        label_text = parts[1].strip().lower()
        
        for label, header in config.COLUMN_MAPPING.items():
            if label.lower() == label_text:
                val = parse_value(val_text)
                if val:
                    data["figures"][header] = val
                break
                
    return data
