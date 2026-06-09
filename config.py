import os

# --- Scraping Configuration ---
BASE_URL = "https://www.gov.uk/government/collections/covid-19-loan-guarantee-schemes-repayment-data"

# If None, scraper looks for the latest report. 
# Otherwise, provide a string matching the report date format (e.g., "5 June 2026")
TARGET_REPORT_DATE = None 

# If True, bypasses the check for new data (JSON file check)
BYPASS_DATE_CHECK = False

HEADLESS_MODE = True
WAIT_TIMEOUT = 20

# --- Path Configuration ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_INFO_DIR = os.path.join(BASE_DIR, "Project_Information")
MASTER_DATA_DIR = os.path.join(BASE_DIR, "Master_Data")
OUTPUT_DIR = os.path.join(BASE_DIR, "Output")

MASTER_FILE = os.path.join(MASTER_DATA_DIR, "Master_GCLR_DATA.csv")
META_TEMPLATE = os.path.join(PROJECT_INFO_DIR, "GCLR_META_20250722.xlsx")
LAST_RUN_JSON = os.path.join(BASE_DIR, "last_run_metadata.json")

# --- Column Mappings ---
# Maps extracted labels to Master File headers
COLUMN_MAPPING = {
    "the total drawn value": "GCLR.TOTALDRAWVALUE.Q",
    "the outstanding balance of total drawn loans making payments on schedule": "GCLR.OUTBALTOTALDRAWLOANMAKING.Q",
    "the outstanding balance of loans in arrears that have not yet progressed to defaulted": "GCLR.OUTBALLOANARREAR.Q",
    "the outstanding balance of loans defaulted that have not yet progressed to claimed": "GCLR.OUTBALLOANDEFAULTED.Q",
    "the outstanding balance of loans claimed that have not yet progressed to settled": "GCLR.OUTBALLOANCLAIMED.Q"
}

# The order of columns in the Master File
MASTER_HEADERS = [
    "", # Quarter column
    "GCLR.TOTALDRAWVALUE.Q",
    "GCLR.OUTBALTOTALDRAWLOANMAKING.Q",
    "GCLR.OUTBALLOANARREAR.Q",
    "GCLR.OUTBALLOANDEFAULTED.Q",
    "GCLR.OUTBALLOANCLAIMED.Q"
]

# Mapping for the second row (human-readable descriptions)
MASTER_DESCRIPTIONS = {
    "GCLR.TOTALDRAWVALUE.Q": "The total drawn value",
    "GCLR.OUTBALTOTALDRAWLOANMAKING.Q": "The outstanding balance of total drawn loans making payments on schedule",
    "GCLR.OUTBALLOANARREAR.Q": "The outstanding balance of loans in arrears that have not yet progressed to defaulted",
    "GCLR.OUTBALLOANDEFAULTED.Q": "The outstanding balance of loans defaulted that have not yet progressed to claimed",
    "GCLR.OUTBALLOANCLAIMED.Q": "The outstanding balance of loans claimed that have not yet progressed to settled"
}
