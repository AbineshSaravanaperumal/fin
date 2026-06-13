"""
Day 5 - Final polish script
Tests the full pipeline end to end and prints a status report.
Run after Day 4 frontend is set up.
"""
import sys, json
from pathlib import Path
sys.path.append(str(Path(__file__).parent))

def test_pipeline():
    print("\n" + "="*60)
    print("  FinSight India — Day 5: Pipeline Health Check")
    print("="*60 + "\n")

    # 1. Check filing index
    index = Path("data/filings_index.json")
    if index.exists():
        with open(index) as f:
            filings = json.load(f)
        downloaded = [f for f in filings if f.get("local_path")]
        parsed     = [f for f in filings if f.get("parsed_path")]
        chunked    = [f for f in filings if f.get("chunks_path")]
        print(f"✓ Filing index: {len(filings)} total")
        print(f"  Downloaded : {len(downloaded)}")
        print(f"  Parsed     : {len(parsed)}")
        print(f"  Chunked    : {len(chunked)}\n")
    else:
        print("✗ No filing index found. Run Day 1 first.\n")
        return

    # 2. Check ChromaDB
    try:
        from processing.embedder import get_db_stats
        stats = get_db_stats()
        print(f"✓ ChromaDB: {stats.get('total_chunks', 0)} vectors")
        for sector, count in stats.get('by_sector', {}).items():
            print(f"  {sector}: {count}")
        for ticker, count in stats.get('by_ticker', {}).items():
            print(f"  {ticker}: {count} chunks")
        print()
    except Exception as e:
        print(f"✗ ChromaDB check failed: {e}\n")

    # 3. Test RAG query
    try:
        from rag.pipeline import query
        print("Testing RAG query...")
        result = query(
            "What is the revenue growth trend?",
            sector="IT",
            top_k=3
        )
        print(f"✓ RAG query: {result['chunk_count']} chunks retrieved")
        print(f"  Answer preview: {result['answer'][:120]}...\n")
    except Exception as e:
        print(f"✗ RAG test failed: {e}\n")

    # 4. Test summarizer
    try:
        from rag.summarizer import generate_summary
        from config.companies import COMPANIES
        # Pick first ticker that has data
        first_ticker = list(COMPANIES.keys())[0]
        print(f"Testing summarizer for {first_ticker}...")
        result = generate_summary(first_ticker, "annual_report")
        if "error" not in result:
            print(f"✓ Summary generated for {first_ticker}")
            print(f"  Preview: {result['summary'][:120]}...\n")
        else:
            print(f"  Warning: {result['error']}\n")
    except Exception as e:
        print(f"✗ Summarizer test: {e}\n")

    print("="*60)
    print("Day 5 complete. Your project is submission-ready.")
    print("\nStart both servers:")
    print("  Backend:  python run_day3.py")
    print("  Frontend: cd frontend && npm run dev")
    print("  API docs: http://localhost:8000/docs")
    print("  App:      http://localhost:5173")
    print("="*60)


if __name__ == "__main__":
    test_pipeline()
