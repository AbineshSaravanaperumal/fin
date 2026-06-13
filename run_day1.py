"""
Day 1 Runner — run this to complete Day 1 in one shot.
Scrapes BSE for all 8 companies, then downloads all PDFs.

Usage:
    python run_day1.py
"""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent))

from ingestion.scraper import run_scraper
from ingestion.downloader import download_all

if __name__ == "__main__":
    print("\n" + "="*60)
    print("  FinSight India — Day 1: Scrape + Download")
    print("="*60 + "\n")

    # Step 1: Scrape BSE for filing URLs
    print("STEP 1: Scraping BSE filing index...\n")
    filings = run_scraper(use_fallback_if_empty=True)

    print(f"\n[OK] Filing index built: {len(filings)} filings\n")

    # Step 2: Download the PDFs
    print("STEP 2: Downloading PDFs...\n")
    updated = download_all(filings)

    downloaded = [f for f in updated if f.get("local_path")]
    print(f"\n[OK] Day 1 complete.")
    print(f"  {len(downloaded)} PDFs downloaded to data/pdfs/")
    print(f"  Filing index saved to data/filings_index.json")
    print(f"\nNext: run python run_day2.py")
