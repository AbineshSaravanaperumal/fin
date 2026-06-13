"""
Day 2 - PDF Parser
Extracts clean text from downloaded PDFs using PyMuPDF.
Handles scanned PDFs, noisy footers/headers, and encoding issues.
"""

import fitz  # PyMuPDF
import json
import logging
import re
from pathlib import Path
from typing import Optional
import sys

sys.path.append(str(Path(__file__).parent.parent))

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
log = logging.getLogger(__name__)

INDEX_PATH = Path("data/filings_index.json")
PARSED_DIR = Path("data/parsed")

# Sections we want to extract from annual reports
IMPORTANT_SECTIONS = [
    "management discussion", "financial highlights", "chairman", "ceo",
    "revenue", "profit", "ebitda", "margin", "guidance", "outlook",
    "risk", "npa", "credit", "capital adequacy", "loan", "deposit",
    "employee", "headcount", "attrition", "ai", "digital", "cloud",
    "acquisition", "dividend", "future", "strategy"
]


def clean_text(text: str) -> str:
    """Remove noise: page numbers, headers, excessive whitespace."""
    # Remove page numbers like "Page 12 of 340"
    text = re.sub(r'Page\s+\d+\s+of\s+\d+', '', text, flags=re.IGNORECASE)
    # Remove standalone numbers (page markers)
    text = re.sub(r'^\s*\d+\s*$', '', text, flags=re.MULTILINE)
    # Collapse multiple newlines to two
    text = re.sub(r'\n{3,}', '\n\n', text)
    # Collapse multiple spaces
    text = re.sub(r'[ \t]{2,}', ' ', text)
    # Remove null bytes and weird chars
    text = text.replace('\x00', '').replace('\uf0b7', '•')
    return text.strip()


def is_useful_page(text: str) -> bool:
    """Filter out pages that are mostly images, tables of contents, or blank."""
    if len(text.strip()) < 100:
        return False
    # Skip pages that look like pure TOC (lots of dots and page numbers)
    dot_ratio = text.count('...') / max(len(text), 1)
    if dot_ratio > 0.05:
        return False
    return True


def extract_text_from_pdf(pdf_path: str) -> Optional[dict]:
    """
    Extract all text from a PDF, page by page.
    Returns dict with full_text and page_texts list.
    """
    path = Path(pdf_path)
    if not path.exists():
        log.error(f"PDF not found: {pdf_path}")
        return None

    try:
        doc = fitz.open(pdf_path)
        page_texts = []
        full_text_parts = []

        for page_num in range(len(doc)):
            page = doc[page_num]
            text = page.get_text("text")  # plain text extraction

            if not text or len(text.strip()) < 50:
                # Try block extraction for two-column layouts
                blocks = page.get_text("blocks")
                text = "\n".join(b[4] for b in blocks if isinstance(b[4], str))

            cleaned = clean_text(text)

            if is_useful_page(cleaned):
                page_texts.append({
                    "page": page_num + 1,
                    "text": cleaned,
                    "char_count": len(cleaned)
                })
                full_text_parts.append(cleaned)

        doc.close()

        full_text = "\n\n".join(full_text_parts)
        log.info(f"  Extracted {len(page_texts)} useful pages, {len(full_text)} chars from {path.name}")

        return {
            "full_text": full_text,
            "page_texts": page_texts,
            "total_pages": len(page_texts),
            "char_count": len(full_text)
        }

    except Exception as e:
        log.error(f"Failed to parse {pdf_path}: {e}")
        return None


def parse_all_filings() -> list:
    """Parse all downloaded PDFs. Update filing index with parsed text paths."""
    PARSED_DIR.mkdir(parents=True, exist_ok=True)

    if not INDEX_PATH.exists():
        log.error("filings_index.json not found. Run Day 1 first.")
        return []

    with open(INDEX_PATH) as f:
        filings = json.load(f)

    downloaded = [f for f in filings if f.get("local_path") and Path(f["local_path"]).exists()]
    log.info(f"Parsing {len(downloaded)} downloaded PDFs...")

    for i, filing in enumerate(filings, 1):
        if not filing.get("local_path") or not Path(filing["local_path"]).exists():
            continue

        parsed_path = PARSED_DIR / f"{Path(filing['local_path']).stem}.json"

        # Skip if already parsed
        if parsed_path.exists():
            filing["parsed_path"] = str(parsed_path)
            log.info(f"[{i}] {filing['ticker']} already parsed — skipping")
            continue

        log.info(f"[{i}/{len(downloaded)}] Parsing {filing['ticker']} / {filing['filing_type']}...")
        result = extract_text_from_pdf(filing["local_path"])

        if result:
            # Save parsed text
            parsed_data = {
                "ticker":       filing["ticker"],
                "company_name": filing["company_name"],
                "sector":       filing["sector"],
                "filing_type":  filing["filing_type"],
                "date":         filing["date"],
                "source_pdf":   filing["local_path"],
                **result
            }
            with open(parsed_path, "w", encoding="utf-8") as f:
                json.dump(parsed_data, f, ensure_ascii=False, indent=2)

            filing["parsed_path"] = str(parsed_path)
            log.info(f"  Saved → {parsed_path.name}")
        else:
            filing["parsed_path"] = None
            log.warning(f"  Could not parse {filing['ticker']} / {filing['filing_type']}")

    # Save updated index
    with open(INDEX_PATH, "w") as f:
        json.dump(filings, f, indent=2, default=str)

    parsed_count = sum(1 for f in filings if f.get("parsed_path"))
    log.info(f"\nParsing done. {parsed_count} files parsed.")
    return filings


if __name__ == "__main__":
    parse_all_filings()
