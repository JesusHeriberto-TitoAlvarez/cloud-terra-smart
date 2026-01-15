#!/bin/bash

# Entry point to run all Google Sheets monitor scripts in sequence.
# Intended to be used by the container image.

# Move to the expected working directory
cd /app || exit

# Execute each monitor script using absolute paths
python3 /app/src/google_sheets/monitor_google_sheets_incomplete.py
python3 /app/src/google_sheets/monitor_google_sheets_campaign_processing.py
python3 /app/src/google_sheets/monitor_google_sheets_campaign_ready.py
python3 /app/src/google_sheets/monitor_google_sheets_ad_processing.py
