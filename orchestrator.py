import logging
import scraper
import extractor
import file_generator
import config

logger = logging.getLogger(__name__)

def run_pipeline():
    try:
        logger.info("Starting GCLR Runbook Pipeline...")
        
        # 1. Scrape
        scrape_res = scraper.scrape()
        if not scrape_res:
            logger.info("Pipeline stopped (no new data or check failed).")
            return
        
        html = scrape_res['html']
        quarter = scrape_res['quarter']
        latest_date = scrape_res['date_str']
        
        # 2. Extract
        logger.info("Extracting data and metadata from HTML...")
        extract_res = extractor.extract(html)
        
        if not extract_res or not extract_res.get('figures'):
            logger.error("Extraction failed to find any data.")
            return
        
        extracted_data = extract_res['figures']
        metadata = extract_res['metadata']
        quarter = metadata['quarter']
        release_date_iso = metadata['release_date_iso']
        
        logger.info(f"Extracted data for {quarter} (Released: {release_date_iso})")
        
        # 3. Update Master
        logger.info("Updating Master file...")
        updated = file_generator.update_master(extracted_data, quarter)
        
        if not updated:
            logger.info(f"Pipeline stopped: Data for {quarter} already exists in Master.")
            return

        # 4. Generate Outputs
        logger.info("Generating output files (Data, Meta, ZIP)...")
        file_generator.generate_outputs(metadata)
        
        # 5. Save metadata
        scraper.save_last_run_metadata(latest_date)
        
        logger.info("Pipeline completed successfully.")
        
    except Exception as e:
        logger.error(f"Pipeline failed: {str(e)}", exc_info=True)
        raise
