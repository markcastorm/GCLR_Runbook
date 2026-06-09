import logging
import file_generator
import extractor
import os

# Setup logging
logging.basicConfig(level=logging.INFO)

# Data for missing quarters
BACKFILL_DATA = {
    "2025-Q3": {
        "metadata": {
            "quarter": "2025-Q3",
            "release_date_iso": "2026-02-04T11:00:00" # Based on site
        },
        "figures": {
            "GCLR.TOTALDRAWVALUE.Q": "76.84",
            "GCLR.OUTBALTOTALDRAWLOANMAKING.Q": "8.65",
            "GCLR.OUTBALLOANARREAR.Q": "0.96",
            "GCLR.OUTBALLOANDEFAULTED.Q": "0.24",
            "GCLR.OUTBALLOANCLAIMED.Q": "0.25"
        }
    },
    "2025-Q4": {
        "metadata": {
            "quarter": "2025-Q4",
            "release_date_iso": "2026-05-12T11:00:00" # Based on site
        },
        "figures": {
            "GCLR.TOTALDRAWVALUE.Q": "76.84",
            "GCLR.OUTBALTOTALDRAWLOANMAKING.Q": "7.04",
            "GCLR.OUTBALLOANARREAR.Q": "0.81",
            "GCLR.OUTBALLOANDEFAULTED.Q": "0.24",
            "GCLR.OUTBALLOANCLAIMED.Q": "0.2"
        }
    }
}

def run_backfill():
    # 1. Backfill 2025-Q3 and 2025-Q4
    for q, data in BACKFILL_DATA.items():
        print(f"\n--- Backfilling {q} ---")
        file_generator.update_master(data['figures'], q)
        file_generator.generate_outputs(data['metadata'])
    
    # 2. Process 2026-Q1 from Sample HTML (as requested)
    print("\n--- Processing 2026-Q1 from Sample ---")
    html_path = os.path.join("Project_Information", "sample3.txt")
    with open(html_path, "r") as f:
        html = f.read()
    
    extract_res = extractor.extract(html)
    q_2026 = extract_res['metadata']['quarter'] # "2026-Q1"
    
    file_generator.update_master(extract_res['figures'], q_2026)
    file_generator.generate_outputs(extract_res['metadata'])
    
    print("\nBackfill complete. Master file updated to 2026-Q1.")

if __name__ == "__main__":
    run_backfill()
