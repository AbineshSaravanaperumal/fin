"""
Day 1 - PDF Downloader
Reads filings_index.json, downloads each PDF, updates index with local paths.
Handles retries, timeouts, and partial downloads safely.
"""

import requests
import json
import time
import logging
import hashlib
from pathlib import Path
from typing import Optional
import sys

sys.path.append(str(Path(__file__).parent.parent))

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler("logs/downloader.log"),
        logging.StreamHandler()
    ]
)
log = logging.getLogger(__name__)

PDF_DIR     = Path("data/pdfs")
INDEX_PATH  = Path("data/filings_index.json")
MAX_RETRIES = 3
TIMEOUT_SEC = 60
MIN_PDF_SIZE = 10_000  # bytes — anything smaller is likely an error page

DOWNLOAD_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept": "application/pdf,*/*",
    "Referer": "https://www.bseindia.com/",
}


def build_local_filename(filing: dict) -> str:
    """
    Build a clean, unique local filename from filing metadata.
    Format: TICKER_FILINGTYPE_DATE_HASH.pdf
    Example: INFY_annual_report_2024-06-15_a3f2.pdf
    """
    ticker     = filing["ticker"].lower()
    ftype      = filing["filing_type"].replace(" ", "_")
    date       = filing["date"][:10]  # YYYY-MM-DD
    # Short hash of URL for uniqueness
    url_hash   = hashlib.md5(filing["pdf_url"].encode()).hexdigest()[:6]
    return f"{ticker}_{ftype}_{date}_{url_hash}.pdf"


def download_pdf(url: str, dest_path: Path, retries: int = MAX_RETRIES) -> bool:
    """
    Download a single PDF with retry logic.
    Returns True on success, False on failure.
    """
    for attempt in range(1, retries + 1):
        try:
            log.info(f"    Attempt {attempt}/{retries}: {url[:80]}...")
            resp = requests.get(
                url,
                headers=DOWNLOAD_HEADERS,
                timeout=TIMEOUT_SEC,
                stream=True
            )
            resp.raise_for_status()

            # Check content type — BSE sometimes returns HTML error pages
            content_type = resp.headers.get("Content-Type", "")
            if "html" in content_type.lower():
                log.warning(f"    Got HTML instead of PDF — likely a 404 page")
                return False

            # Stream write to avoid loading whole PDF into memory
            bytes_written = 0
            with open(dest_path, "wb") as f:
                for chunk in resp.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        bytes_written += len(chunk)

            # Sanity check: reject tiny files
            if bytes_written < MIN_PDF_SIZE:
                log.warning(f"    File too small ({bytes_written} bytes) — likely error page")
                dest_path.unlink(missing_ok=True)
                return False

            log.info(f"    ✓ {bytes_written / 1024:.1f} KB → {dest_path.name}")
            return True

        except requests.exceptions.Timeout:
            log.warning(f"    Timeout on attempt {attempt}")
        except requests.exceptions.HTTPError as e:
            log.warning(f"    HTTP {e.response.status_code} on attempt {attempt}")
            if e.response.status_code in (403, 404):
                break  # no point retrying permanent failures
        except Exception as e:
            log.warning(f"    Error on attempt {attempt}: {e}")

        if attempt < retries:
            wait = 2 ** attempt  # exponential backoff: 2s, 4s, 8s
            log.info(f"    Waiting {wait}s before retry...")
            time.sleep(wait)

    # Clean up partial file if exists
    dest_path.unlink(missing_ok=True)
    return False


def download_all(filings: Optional[list] = None) -> list:
    """
    Main function: download all PDFs from the filing index.
    Updates each filing's local_path on success.
    Returns updated filings list.
    """
    PDF_DIR.mkdir(parents=True, exist_ok=True)

    # Load index if not passed in
    if filings is None:
        if not INDEX_PATH.exists():
            log.error(f"Filing index not found at {INDEX_PATH}. Run scraper.py first.")
            return []
        with open(INDEX_PATH) as f:
            filings = json.load(f)

    log.info("=" * 60)
    log.info(f"FinSight India — PDF Downloader")
    log.info(f"Total filings to download: {len(filings)}")
    log.info("=" * 60)

    success = 0
    skipped = 0
    failed  = 0

    for i, filing in enumerate(filings, 1):
        ticker   = filing["ticker"]
        ftype    = filing["filing_type"]
        date     = filing["date"]
        url      = filing["pdf_url"]

        log.info(f"\n[{i}/{len(filings)}] {ticker} | {ftype} | {date}")

        # Skip if already downloaded
        if filing.get("local_path") and Path(filing["local_path"]).exists():
            log.info(f"  Already downloaded — skipping")
            skipped += 1
            continue

        # Build destination path
        filename  = build_local_filename(filing)
        dest_path = PDF_DIR / ticker / filename
        dest_path.parent.mkdir(parents=True, exist_ok=True)

        # Download
        ok = download_pdf(url, dest_path)

        if ok:
            filing["local_path"] = str(dest_path)
            success += 1
        else:
            filing["local_path"] = None
            failed += 1
            log.error(f"  ✗ Failed to download {ticker} / {ftype}")

        # Save index after every file so progress isn't lost on crash
        with open(INDEX_PATH, "w") as f:
            json.dump(filings, f, indent=2, default=str)

        time.sleep(1.5)  # be polite

    log.info("\n" + "=" * 60)
    log.info(f"Download complete")
    log.info(f"  ✓ Success : {success}")
    log.info(f"  ↷ Skipped : {skipped}")
    log.info(f"  ✗ Failed  : {failed}")
    log.info("=" * 60)

    return filings


if __name__ == "__main__":
    updated = download_all()
    downloaded = [f for f in updated if f.get("local_path")]
    print(f"\nDone. {len(downloaded)}/{len(updated)} PDFs downloaded.")
