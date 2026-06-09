import logging
import config
import extractor
import file_generator
import os

# Setup logging
logging.basicConfig(level=logging.INFO)

def test_full_flow():
    # Simulate a scrape result using sample3.txt
    html_path = os.path.join("Project_Information", "sample3.txt")
    with open(html_path, "r") as f:
        html = f.read()
    
    # 1. Extract
    print("\n--- Testing Extraction ---")
    extract_res = extractor.extract(html)
    print(f"Metadata: {extract_res['metadata']}")
    print(f"Figures: {extract_res['figures']}")
    
    # 2. Update Master
    print("\n--- Testing Master Update ---")
    file_generator.update_master(extract_res['figures'], extract_res['metadata']['quarter'])
    
    # 3. Generate Outputs
    print("\n--- Testing File Generation ---")
    zip_path = file_generator.generate_outputs(extract_res['metadata'])
    print(f"ZIP generated at: {zip_path}")

if __name__ == "__main__":
    test_full_flow()
