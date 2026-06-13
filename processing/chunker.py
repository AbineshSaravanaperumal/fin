"""
Day 2 - Text Chunker
Splits parsed text into overlapping chunks with rich metadata.
This metadata is what makes retrieval precise — not just "find similar text"
but "find similar text from HDFC Bank Q2 2024 annual report".
"""

import json
import logging
from pathlib import Path
from typing import List, Dict
import re
import sys

sys.path.append(str(Path(__file__).parent.parent))

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
log = logging.getLogger(__name__)

PARSED_DIR  = Path("data/parsed")
CHUNKS_DIR  = Path("data/chunks")
INDEX_PATH  = Path("data/filings_index.json")

CHUNK_SIZE    = 500   # characters per chunk
CHUNK_OVERLAP = 80    # overlap between chunks to preserve context


def detect_section(text: str) -> str:
    """
    Heuristically detect which section of the document a chunk belongs to.
    Used as metadata for better retrieval filtering.
    """
    text_lower = text.lower()
    if any(k in text_lower for k in ["management discussion", "md&a", "business review"]):
        return "management_discussion"
    if any(k in text_lower for k in ["financial highlight", "key metrics", "financial summary"]):
        return "financial_highlights"
    if any(k in text_lower for k in ["chairman", "managing director", "ceo letter", "dear shareholder"]):
        return "chairman_letter"
    if any(k in text_lower for k in ["risk factor", "risk management", "principal risks"]):
        return "risk_factors"
    if any(k in text_lower for k in ["outlook", "guidance", "future", "next year", "going forward"]):
        return "outlook_guidance"
    if any(k in text_lower for k in ["revenue", "profit", "ebitda", "net income", "earnings"]):
        return "financials"
    if any(k in text_lower for k in ["employee", "headcount", "attrition", "talent", "workforce"]):
        return "human_resources"
    if any(k in text_lower for k in ["npa", "gross npa", "credit quality", "slippage", "provision"]):
        return "asset_quality"   # banking specific
    if any(k in text_lower for k in ["digital", "technology", "ai ", "cloud", "platform", "automation"]):
        return "technology_digital"
    return "general"


def extract_year_from_date(date_str: str) -> str:
    """Extract year from date string like 2024-06-15."""
    if not date_str:
        return "unknown"
    return date_str[:4]


def extract_quarter_from_date(date_str: str) -> str:
    """Map filing date to Indian financial year quarter."""
    if not date_str or len(date_str) < 7:
        return "unknown"
    month = int(date_str[5:7])
    year  = int(date_str[:4])
    # Indian FY: Q1 Apr-Jun, Q2 Jul-Sep, Q3 Oct-Dec, Q4 Jan-Mar
    if month in (4, 5, 6):   return f"Q1FY{str(year+1)[-2:]}"
    if month in (7, 8, 9):   return f"Q2FY{str(year+1)[-2:]}"
    if month in (10, 11, 12): return f"Q3FY{str(year+1)[-2:]}"
    return f"Q4FY{str(year)[-2:]}"


def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> List[str]:
    """
    Split text into overlapping chunks at sentence boundaries where possible.
    Sentence-aware splitting keeps context intact better than hard character splits.
    """
    # Split on sentence endings
    sentences = re.split(r'(?<=[.!?])\s+', text)
    chunks = []
    current_chunk = ""

    for sentence in sentences:
        # If adding this sentence exceeds chunk size, save and start new
        if len(current_chunk) + len(sentence) > chunk_size and current_chunk:
            chunks.append(current_chunk.strip())
            # Keep overlap from end of current chunk
            words = current_chunk.split()
            overlap_text = " ".join(words[-15:]) if len(words) > 15 else current_chunk
            current_chunk = overlap_text + " " + sentence
        else:
            current_chunk += " " + sentence if current_chunk else sentence

    if current_chunk.strip():
        chunks.append(current_chunk.strip())

    return [c for c in chunks if len(c.strip()) > 50]


def build_chunks_from_filing(filing: dict, parsed_data: dict) -> List[Dict]:
    """
    Build chunk objects with full metadata for one filing.
    Each chunk has: text + all metadata needed for filtering.
    """
    ticker      = filing["ticker"]
    company     = filing["company_name"]
    sector      = filing["sector"]
    ftype       = filing["filing_type"]
    date        = filing["date"]
    year        = extract_year_from_date(date)
    quarter     = extract_quarter_from_date(date)

    all_chunks = []
    chunk_id   = 0

    # Process page by page to preserve page number in metadata
    for page_data in parsed_data.get("page_texts", []):
        page_num  = page_data["page"]
        page_text = page_data["text"]

        if len(page_text.strip()) < 100:
            continue

        page_chunks = chunk_text(page_text)

        for chunk_text_content in page_chunks:
            section = detect_section(chunk_text_content)

            chunk = {
                # Content
                "text":         chunk_text_content,
                "char_count":   len(chunk_text_content),

                # Identity
                "chunk_id":     f"{ticker}_{ftype}_{date}_{chunk_id:04d}",
                "chunk_index":  chunk_id,

                # Provenance — this is what makes retrieval citable
                "ticker":       ticker,
                "company_name": company,
                "sector":       sector,
                "filing_type":  ftype,
                "date":         date,
                "year":         year,
                "quarter":      quarter,
                "page_number":  page_num,
                "section":      section,

                # Source reference shown in UI
                "citation": f"{company} | {ftype.replace('_', ' ').title()} | {quarter} | Page {page_num}"
            }
            all_chunks.append(chunk)
            chunk_id += 1

    return all_chunks


def chunk_all_filings() -> int:
    """Main function: chunk all parsed filings. Returns total chunk count."""
    CHUNKS_DIR.mkdir(parents=True, exist_ok=True)

    if not INDEX_PATH.exists():
        log.error("filings_index.json not found.")
        return 0

    with open(INDEX_PATH) as f:
        filings = json.load(f)

    total_chunks = 0

    for filing in filings:
        if not filing.get("parsed_path") or not Path(filing["parsed_path"]).exists():
            continue

        chunks_path = CHUNKS_DIR / f"{filing['ticker']}_{filing['filing_type']}_{filing['date'][:10]}.json"

        if chunks_path.exists():
            with open(chunks_path) as f:
                existing = json.load(f)
            log.info(f"{filing['ticker']} / {filing['filing_type']} already chunked ({len(existing)} chunks) — skipping")
            filing["chunks_path"] = str(chunks_path)
            total_chunks += len(existing)
            continue

        with open(filing["parsed_path"], encoding="utf-8") as f:
            parsed_data = json.load(f)

        log.info(f"Chunking {filing['ticker']} / {filing['filing_type']}...")
        chunks = build_chunks_from_filing(filing, parsed_data)

        with open(chunks_path, "w", encoding="utf-8") as f:
            json.dump(chunks, f, ensure_ascii=False, indent=2)

        filing["chunks_path"] = str(chunks_path)
        total_chunks += len(chunks)
        log.info(f"  {len(chunks)} chunks → {chunks_path.name}")

    with open(INDEX_PATH, "w") as f:
        json.dump(filings, f, indent=2, default=str)

    log.info(f"\nTotal chunks created: {total_chunks}")
    return total_chunks


if __name__ == "__main__":
    chunk_all_filings()
