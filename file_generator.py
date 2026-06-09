import os
import csv
import logging
import zipfile
from datetime import datetime
import pandas as pd
import config

logger = logging.getLogger(__name__)

def update_master(extracted_data, quarter):
    """
    Appends the new data row to the Master CSV file.
    Returns True if updated, False if skipped (duplicate).
    """
    # Check if quarter already exists to avoid duplicates
    existing_quarters = []
    if os.path.exists(config.MASTER_FILE):
        try:
            df_check = pd.read_csv(config.MASTER_FILE, skiprows=2, header=None)
            existing_quarters = df_check[0].astype(str).tolist()
        except Exception:
            # If file is empty or malformed, we proceed
            pass
    
    if quarter in existing_quarters:
        logger.info(f"Data for quarter {quarter} already exists in master. Skipping update.")
        return False

    # Prepare the new row
    new_row = [quarter]
    for header in config.MASTER_HEADERS[1:]:
        new_row.append(extracted_data.get(header, ""))
    
    # Append to CSV
    file_exists = os.path.exists(config.MASTER_FILE)
    
    # Defensive check: Ensure file ends with a newline before appending
    if file_exists:
        with open(config.MASTER_FILE, 'rb+') as f:
            f.seek(0, os.SEEK_END)
            if f.tell() > 0:
                f.seek(-1, os.SEEK_END)
                last_char = f.read(1)
                if last_char != b'\n' and last_char != b'\r':
                    logger.info("Master file missing trailing newline. Adding one before append.")
                    f.write(b'\n')

    with open(config.MASTER_FILE, 'a', newline='') as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(config.MASTER_HEADERS)
            desc_row = [""] + [config.MASTER_DESCRIPTIONS.get(h, "") for h in config.MASTER_HEADERS[1:]]
            writer.writerow(desc_row)
        writer.writerow(new_row)
    
    logger.info(f"Updated master file with {quarter} data.")
    return True

def generate_outputs(metadata):
    """
    Generates timestamped XLSX output, Metadata XLSX, and a ZIP file.
    """
    if not os.path.exists(config.MASTER_FILE):
        logger.error("Master file not found. Cannot generate outputs.")
        return
    
    release_date_iso = metadata.get('release_date_iso')
    # Use formatted date for filenames: 2026-06-05T11:00:00 -> 20260605
    file_date = release_date_iso.split('T')[0].replace('-', '')
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    run_dir = os.path.join(config.OUTPUT_DIR, f"Run_{timestamp}")
    latest_dir = os.path.join(config.OUTPUT_DIR, "latest")
    
    os.makedirs(run_dir, exist_ok=True)
    os.makedirs(latest_dir, exist_ok=True)
    
    data_filename = f"GCLR_DATA_{file_date}.xlsx"
    meta_filename = f"GCLR_META_{file_date}.xlsx"
    zip_filename = f"GCLR_RUNBOOK_{file_date}.zip"
    
    # 1. Generate Data Excel
    df_master = pd.read_csv(config.MASTER_FILE, header=None)
    data_path = os.path.join(run_dir, data_filename)
    df_master.to_excel(data_path, index=False, header=False)
    
    # 2. Generate Meta Excel
    meta_path = os.path.join(run_dir, meta_filename)
    if os.path.exists(config.META_TEMPLATE):
        df_meta = pd.read_excel(config.META_TEMPLATE)
        # Update specific columns if needed, here we just copy and use it as template
        # Usually, SIMBA meta files have a column for release date or similar.
        # Based on inspection, we might want to update some values.
        # For now, we follow the naming convention.
        df_meta.to_excel(meta_path, index=False)
    else:
        logger.warning("Meta template not found. Creating a blank meta file.")
        pd.DataFrame().to_excel(meta_path)
    
    # 3. Create ZIP
    zip_path = os.path.join(run_dir, zip_filename)
    with zipfile.ZipFile(zip_path, 'w') as zipf:
        zipf.write(data_path, arcname=data_filename)
        zipf.write(meta_path, arcname=meta_filename)
        # Also include a copy of the master CSV
        zipf.write(config.MASTER_FILE, arcname="Master_GCLR_DATA.csv")
    
    # 4. Copy to Latest
    latest_data_path = os.path.join(latest_dir, "GCLR_DATA_Latest.xlsx")
    latest_meta_path = os.path.join(latest_dir, "GCLR_META_Latest.xlsx")
    latest_zip_path = os.path.join(latest_dir, "GCLR_RUNBOOK_Latest.zip")
    
    df_master.to_excel(latest_data_path, index=False, header=False)
    if os.path.exists(meta_path):
        pd.read_excel(meta_path).to_excel(latest_meta_path, index=False)
    
    # Re-zip for latest to be clean
    with zipfile.ZipFile(latest_zip_path, 'w') as zipf:
        zipf.write(latest_data_path, arcname="GCLR_DATA_Latest.xlsx")
        zipf.write(latest_meta_path, arcname="GCLR_META_Latest.xlsx")
    
    logger.info(f"Generated output ZIP: {zip_path}")
    return zip_path
