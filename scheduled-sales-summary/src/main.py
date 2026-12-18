import schedule
import time
from sales_summary import generate_sales_summary
import logging
from logging_config import setup_logging

def run_sales_summary():
    logging.info("Starting sales summary generation...")
    try:
        rows_processed = generate_sales_summary()
        logging.info(f"Sales summary generated successfully. Rows processed: {rows_processed}")
    except Exception as e:
        logging.error(f"Error generating sales summary: {e}")

if __name__ == "__main__":
    setup_logging()
    schedule.every().day.at("18:00").do(run_sales_summary)

    while True:
        schedule.run_pending()
        time.sleep(30)  # Check every 30 seconds