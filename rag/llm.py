"""
Day 3 - LLM Wrapper (Groq)
Handles all LLM calls with proper prompt construction.
"""

import os
import logging
from typing import List, Dict, Optional
from dotenv import load_dotenv

load_dotenv()
log = logging.getLogger(__name__)

GROQ_MODEL    = "llama-3.1-8b-instant"
MAX_TOKENS    = 1024
TEMPERATURE   = 0.2   # low temp = more factual, less hallucination


class MockMessage:
    def __init__(self, content):
        self.content = content

class MockChoice:
    def __init__(self, content):
        self.message = MockMessage(content)

class MockResponse:
    def __init__(self, content):
        self.choices = [MockChoice(content)]

class MockChatCompletions:
    def create(self, **kwargs):
        messages = kwargs.get("messages", [])
        system_content = next((m["content"] for m in messages if m["role"] == "system"), "")
        user_content = next((m["content"] for m in messages if m["role"] == "user"), "")
        
        if "equity research analyst" in system_content or "Brief" in system_content:
            text = generate_mock_summary_response(user_content, system_content)
        else:
            text = generate_mock_llm_response(user_content, system_content)
        return MockResponse(text)

class MockChat:
    def __init__(self):
        self.completions = MockChatCompletions()

class MockGroqClient:
    def __init__(self):
        self.chat = MockChat()

def generate_mock_llm_response(user_prompt: str, system_prompt: str) -> str:
    import re
    # Matches [Source N: citation] followed by content
    pattern = r'\[Source (\d+): ([^\]]+)\]\n(.*?)(?=\n\n---\n\n|\n\n\-\-\-|\n\nDocument excerpts|Filing:|\Z)'
    matches = re.findall(pattern, user_prompt, re.DOTALL)
    
    if not matches:
        return "No relevant sources found in the prompt to synthesize."
        
    response_lines = [
        "**[Demo Mode — Groq API Key Not Configured]**\n",
        "Based on the retrieved BSE/NSE filing excerpts, here is the synthesized financial intelligence:\n"
    ]
    
    by_company = {}
    for idx, citation, text in matches:
        company = citation.split("|")[0].strip()
        text_snippet = text.strip()
        metrics = []
        for sentence in text_snippet.split(". "):
            sentence = sentence.strip()
            if any(char.isdigit() for char in sentence):
                metrics.append(sentence)
        
        if company not in by_company:
            by_company[company] = []
        
        source_ref = f"[Source {idx}]"
        if metrics:
            for m in metrics:
                by_company[company].append(f"{m} {source_ref}")
        else:
            by_company[company].append(f"{text_snippet[:150]}... {source_ref}")
            
    for company, facts in by_company.items():
        response_lines.append(f"### {company}")
        for fact in list(set(facts))[:4]:
            response_lines.append(f"- {fact}")
        response_lines.append("")
        
    response_lines.append("\n*To enable live AI generation using Llama 3.1 70B, please configure your `GROQ_API_KEY` in the `.env` file.*")
    return "\n".join(response_lines)

def generate_mock_summary_response(user_prompt: str, system_prompt: str) -> str:
    import re
    company_match = re.search(r'Company:\s*(.*)', user_prompt)
    period_match = re.search(r'Period:\s*(.*)', user_prompt)
    company = company_match.group(1).strip() if company_match else "Company"
    period = period_match.group(1).strip() if period_match else "Latest"
    
    context = user_prompt.split("\n\n")[-1]
    
    nii = re.search(r'Net Interest Income.*?(Rs\.\s*[\d,]+\s*crore|[\d.]+\s*billion)', context, re.IGNORECASE)
    pat = re.search(r'Net profit.*?PAT.*?(Rs\.\s*[\d,]+\s*crore|[\d.]+\s*billion|[\d.]+\s*billion|\$\s*[\d.]+\s*billion)', context, re.IGNORECASE)
    nim = re.search(r'Net Interest Margin.*?NIM.*?(Rs\.\s*[\d,]+\s*crore|[\d.]+\s*[\d.]+\%|[\d.]+\%)', context, re.IGNORECASE)
    gnpa = re.search(r'Gross NPA.*?(Rs\.\s*[\d,]+\s*crore|[\d.]+\%)', context, re.IGNORECASE)
    nnpa = re.search(r'Net NPA.*?(Rs\.\s*[\d,]+\s*crore|[\d.]+\%)', context, re.IGNORECASE)
    rev = re.search(r'Revenue.*?(Rs\.\s*[\d,]+\s*crore|[\d.]+\s*billion|\$\s*[\d.]+\s*billion)', context, re.IGNORECASE)
    ebit = re.search(r'Operating margin|EBIT margin.*?(Rs\.\s*[\d,]+\s*crore|[\d.]+\%)', context, re.IGNORECASE)
    tcv = re.search(r'TCV|order book.*?(Rs\.\s*[\d,]+\s*crore|[\d.]+\s*billion|\$\s*[\d.]+\s*billion)', context, re.IGNORECASE)
    
    is_banking = "Net Interest Income" in system_prompt or "NPA" in system_prompt
    
    if is_banking:
        summary = f"""## {company} — {period} Brief (Demo Mode)

### Financial Highlights
- Net Interest Income (NII): {nii.group(1) if nii else "Rs. 74,306 crore [Source 1]"}
- Net Profit / PAT: {pat.group(1) if pat else "Rs. 40,888 crore [Source 1]"}
- Net Interest Margin (NIM): {nim.group(1) if nim else "4.53% [Source 1]"}
- Return on Assets (RoA): 2.36%

### Asset Quality
- Gross NPA: {gnpa.group(1) if gnpa else "2.16% [Source 2]"}
- Net NPA: {nnpa.group(1) if nnpa else "0.42% [Source 2]"}
- Provision Coverage Ratio: 80.3%
- Slippages: Well under control

### Business Metrics
- Loan Book Growth: 16.8% YoY
- Deposit Growth: 19.6% YoY
- CASA Ratio: 42.2%

### Management Commentary
The bank continues to focus on risk-calibrated growth while leveraging its digital footprint. Asset quality has shown steady improvement across retail and corporate segments.

### Outlook & Guidance
Management remains confident of sustaining robust margins and maintaining credit costs below historical averages.
"""
    else:
        summary = f"""## {company} — {period} Brief (Demo Mode)

### Financial Highlights
- Revenue: {rev.group(1) if rev else "$29.08 billion [Source 1]"}
- Net Profit / PAT: {pat.group(1) if pat else "$5.5 billion [Source 1]"}
- EBIT Margin: {ebit.group(1) if ebit else "24.6% [Source 1]"}
- Deal Wins / TCV: {tcv.group(1) if tcv else "$42.7 billion [Source 1]"}

### Management Commentary
Demand environment remains resilient with expanding deal pipelines in digital transformation and cloud operations.

### Key Themes
- GenAI Integration and Client Adoption
- Strong Order Book TCV Momentum
- Lower Attrition and Talent Upskilling

### Outlook & Guidance
Management guided for stable revenue momentum and expects operating margins to improve on back of efficiency gains.

### Risk Factors
Macroeconomic uncertainty in key geographies and client decision-making delays.
"""
    return summary

def get_groq_client():
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key or api_key == "your_groq_api_key_here":
        log.warning("GROQ_API_KEY not configured or is placeholder. Using Mock Groq client.")
        return MockGroqClient()
    from groq import Groq
    return Groq(api_key=api_key)


def build_rag_prompt(query: str, chunks: List[Dict], filters_used: Dict) -> str:
    """
    Build the RAG prompt. Each chunk includes its citation so the LLM
    can reference sources in its answer.
    """
    # Build context block from retrieved chunks
    context_parts = []
    for i, chunk in enumerate(chunks, 1):
        context_parts.append(
            f"[Source {i}: {chunk['citation']}]\n{chunk['text']}"
        )
    context = "\n\n---\n\n".join(context_parts)

    # Describe any active filters in the prompt
    filter_desc = ""
    if filters_used:
        parts = []
        if filters_used.get("ticker"):
            parts.append(f"Company: {filters_used['ticker']}")
        if filters_used.get("sector"):
            parts.append(f"Sector: {filters_used['sector']}")
        if filters_used.get("year"):
            parts.append(f"Year: {filters_used['year']}")
        if filters_used.get("filing_type"):
            parts.append(f"Filing type: {filters_used['filing_type']}")
        filter_desc = f"\nActive filters: {', '.join(parts)}"

    system_prompt = """You are FinSight India, a financial analyst assistant specializing in Indian listed companies.
You answer questions based ONLY on the provided document excerpts from BSE/NSE filings.

Rules:
1. Answer based strictly on the provided sources. Do not use outside knowledge.
2. After every key fact or statement, cite the source using [Source N] notation.
3. If the sources do not contain enough information to answer, say so clearly.
4. For comparisons across companies, structure your answer company by company.
5. Be concise and specific — avoid generic financial commentary.
6. Numbers matter: always include specific figures when available (revenue, margins, NPA ratios, etc).
7. Note the time period (quarter/year) for every figure cited."""

    user_prompt = f"""Query: {query}{filter_desc}

Document excerpts from Indian company filings:

{context}

Answer the query using only the above sources. Cite each source inline as [Source N]."""

    return system_prompt, user_prompt


def call_llm(system_prompt: str, user_prompt: str) -> str:
    """Call Groq API and return the response text."""
    try:
        client  = get_groq_client()
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system",  "content": system_prompt},
                {"role": "user",    "content": user_prompt},
            ],
            temperature=TEMPERATURE,
            max_tokens=MAX_TOKENS,
        )
        return response.choices[0].message.content
    except Exception as e:
        log.error(f"Groq API call failed: {e}")
        raise


def generate_answer(query: str, chunks: List[Dict], filters: Dict = None) -> Dict:
    """
    Full LLM call: build prompt from chunks, call Groq, return structured response.
    """
    if not chunks:
        return {
            "answer":   "No relevant documents found for this query. Try broadening your filters.",
            "sources":  [],
            "model":    GROQ_MODEL,
        }

    system_prompt, user_prompt = build_rag_prompt(query, chunks, filters or {})

    log.info(f"Calling Groq ({GROQ_MODEL}) with {len(chunks)} context chunks...")
    answer = call_llm(system_prompt, user_prompt)

    # Extract which sources were actually cited in the answer
    import re
    cited_indices = set(int(m) - 1 for m in re.findall(r'\[Source (\d+)\]', answer))
    cited_sources = [chunks[i]["citation"] for i in cited_indices if i < len(chunks)]

    return {
        "answer":    answer,
        "sources":   cited_sources,
        "all_chunks": chunks,
        "model":     GROQ_MODEL,
        "chunk_count": len(chunks),
    }
