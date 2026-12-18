# Scheduled Sales Summary Script

This project automates the generation of a daily sales summary report that runs at 6 p.m. every day. The script logs the execution status and the number of rows processed, ensuring that you have a record of each run.

## Setup Instructions

1. **Install Dependencies**: Run `pip install -r requirements.txt` to install the necessary libraries.
2. **Configure Cron Job**: Add the following line to your crontab by running `crontab -e`:
   ```
   0 18 * * * /usr/bin/python3 /path/to/scheduled-sales-summary/src/main.py >> /path/to/scheduled-sales-summary/logs/run_log.txt 2>&1
   ```
   Replace `/path/to/scheduled-sales-summary` with the actual path to your project.
3. **Run the Script Manually**: Execute `python src/main.py` to test the script and ensure it logs correctly before relying on the scheduled execution.

Now your sales summary script is set up to run automatically!