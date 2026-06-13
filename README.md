# FinSight India — Cross-Sector Financial Intelligence Engine

> Natural language querying across Indian listed company filings (BSE/NSE) using a RAG pipeline on top of a production-grade ETL system.

**Sectors covered:** IT (Infosys, TCS, Wipro, HCL Tech) + Banking (HDFC Bank, ICICI Bank, SBI, Kotak Bank)

---

## What it does

Ask natural language questions across hundreds of financial filings and get cited answers in seconds:

- *"Compare HDFC Bank and ICICI Bank NIM trends over the last year"*
- *"What did Infosys say about AI and digital transformation?"*
- *"Which IT companies mentioned margin pressure in recent filings?"*
- *"What is SBI's gross NPA ratio?"*

---

## Architecture

```
BSE/NSE Portals → Python Scraper → PDF Downloader
                                         ↓
                              PyMuPDF Parser → LangChain Chunker
                                         ↓
                              Sentence Transformers → ChromaDB
                                         ↓
                         RAG Retriever (metadata-filtered)
                                         ↓
                              Groq LLM (llama-3.1-70b)
                                         ↓
                         FastAPI Backend ← React Frontend
```

---

## Tech Stack

| Layer | Tech |
|-------|------|
| Scraping | Python, requests, BeautifulSoup |
| PDF Parsing | PyMuPDF (fitz) |
| Chunking | LangChain RecursiveTextSplitter |
| Embeddings | Sentence Transformers (all-MiniLM-L6-v2) |
| Vector DB | ChromaDB (persistent, local) |
| LLM | Groq API (llama-3.1-70b-versatile) |
| Backend | FastAPI + Pydantic |
| Frontend | React + Vite + Tailwind CSS |

---

## Setup

### 1. Clone and install

```bash
git clone https://github.com/yourusername/finsight-india
cd finsight-india
pip install -r requirements.txt
cp .env.example .env
# Add your GROQ_API_KEY to .env (free at console.groq.com)
```

### 2. Run Day by Day

```bash
# Day 1: Scrape BSE + download PDFs
python run_day1.py

# Day 2: Parse PDFs → Chunk → Embed into ChromaDB
python run_day2.py

# Day 3: Start FastAPI backend
python run_day3.py
# Visit http://localhost:8000/docs

# Day 4: Start React frontend
cd frontend
npm install
npm run dev
# Visit http://localhost:5173

# Day 5: Health check
python run_day5.py
```

---

## API Reference

| Endpoint | Method | Description |
|----------|--------|-------------|
| `POST /api/query` | POST | Natural language query with optional filters |
| `POST /api/summary` | POST | Generate structured company brief |
| `GET /api/filters` | GET | Available filter values for UI |
| `GET /api/health` | GET | System health + vector count |

### Example query request

```json
POST /api/query
{
  "question": "What is HDFC Bank's NIM and how has it changed?",
  "sector": "Banking",
  "ticker": "HDFCBANK",
  "year": "2024",
  "top_k": 8
}
```

---

## Why this is different from ChatGPT

| Problem | ChatGPT | FinSight India |
|---------|---------|----------------|
| 32 documents simultaneously | ✗ Context window overflow | ✓ Vector DB retrieval |
| Cross-quarter comparison | ✗ No memory | ✓ Metadata-filtered search |
| Automated on new filing | ✗ Manual | ✓ Pipeline triggers |
| Source citations | ✗ Hallucinated | ✓ Exact filing + page |
| Indian market filings | ✗ Limited | ✓ BSE/NSE native |

---

## Project Stats

- **8 companies** across 2 sectors
- **3 filing types** per company (annual report, quarterly result, investor presentation)
- **~500-token chunks** with rich metadata (ticker, sector, quarter, page, section)
- **Sub-3s query** response time on Groq free tier

---

## Built by

Abinesh — B.Tech AI & Data Science, Sri Eshwar College of Engineering (2024–2028)
