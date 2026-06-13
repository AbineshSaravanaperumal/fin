"""
Day 5 - Auto Summarizer
Generates a structured one-page brief for a company's latest filing.
Triggered on demand (or can be called after new filing is ingested).
"""

import json
import logging
from typing import Optional, Dict
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent.parent))
from rag.retriever import retrieve
from rag.llm       import get_groq_client, GROQ_MODEL

log = logging.getLogger(__name__)

SUMMARIES_DIR = Path("data/summaries")
SUMMARIES_DIR.mkdir(parents=True, exist_ok=True)


SUMMARY_PROMPT_IT = """You are a senior equity research analyst. Based on the filing excerpts below,
generate a structured company brief for an IT services company. Use this exact format:

## {company} — {period} Brief

### Financial Highlights
- Revenue: [figure and growth %]
- Net Profit / PAT: [figure and growth %]
- EBIT Margin: [%]
- Deal Wins / TCV: [if mentioned]

### Management Commentary
[2-3 sentences on what management said about business performance]

### Key Themes
- [Theme 1]
- [Theme 2]
- [Theme 3]

### Outlook & Guidance
[What management guided for the next quarter/year]

### Risk Factors
[1-2 key risks mentioned]

---
Be specific with numbers. If a figure is not in the sources, write "Not disclosed"."""


SUMMARY_PROMPT_BANKING = """You are a senior equity research analyst. Based on the filing excerpts below,
generate a structured company brief for a banking company. Use this exact format:

## {company} — {period} Brief

### Financial Highlights
- Net Interest Income (NII): [figure and growth %]
- Net Profit / PAT: [figure and growth %]
- Net Interest Margin (NIM): [%]
- Return on Assets (RoA): [%]

### Asset Quality
- Gross NPA: [%]
- Net NPA: [%]
- Provision Coverage Ratio: [%]
- Slippages: [if mentioned]

### Business Metrics
- Loan Book Growth: [%]
- Deposit Growth: [%]
- CASA Ratio: [%]

### Management Commentary
[2-3 sentences on credit quality, growth outlook]

### Outlook & Guidance
[Credit cost guidance, growth targets]

---
Be specific with numbers. If a figure is not in the sources, write "Not disclosed"."""


def generate_summary(
    ticker:      str,
    filing_type: str = "annual_report",
    year:        Optional[str] = None,
    sector:      Optional[str] = None,
) -> Dict:
    """Generate a structured summary for a company's filing."""

    # Load company info
    from config.companies import COMPANIES
    company_info = COMPANIES.get(ticker.upper(), {})
    company_name = company_info.get("name", ticker)
    sector = sector or company_info.get("sector", "IT")

    # Retrieve relevant chunks
    chunks = retrieve(
        query=f"financial performance revenue profit margin guidance outlook risk",
        top_k=12,
        ticker=ticker,
        filing_type=filing_type,
        year=year,
    )

    if not chunks:
        return {"error": f"No data found for {ticker} / {filing_type}"}

    # Build context
    context_parts = []
    for i, chunk in enumerate(chunks, 1):
        context_parts.append(f"[{chunk['citation']}]\n{chunk['text']}")
    context = "\n\n".join(context_parts)

    # Pick the right template
    period = year or chunks[0]["metadata"].get("quarter", "Latest")
    if sector == "Banking":
        system_prompt = SUMMARY_PROMPT_BANKING.format(company=company_name, period=period)
    else:
        system_prompt = SUMMARY_PROMPT_IT.format(company=company_name, period=period)

    user_prompt = f"Company: {company_name}\nFiling: {filing_type}\nPeriod: {period}\n\n{context}"

    client = get_groq_client()
    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user",   "content": user_prompt},
        ],
        temperature=0.1,
        max_tokens=1200,
    )

    summary_text = response.choices[0].message.content

    result = {
        "ticker":       ticker,
        "company_name": company_name,
        "sector":       sector,
        "filing_type":  filing_type,
        "period":       period,
        "summary":      summary_text,
        "sources_used": [c["citation"] for c in chunks],
    }

    # Cache the summary
    cache_path = SUMMARIES_DIR / f"{ticker}_{filing_type}_{period}.json"
    with open(cache_path, "w") as f:
        json.dump(result, f, indent=2)

    log.info(f"Summary generated for {ticker} — saved to {cache_path.name}")
    return result
