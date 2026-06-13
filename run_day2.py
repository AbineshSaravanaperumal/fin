"""
Day 2 Runner — Parse PDFs → Chunk text → Embed into ChromaDB
Run: python run_day2.py
"""
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent))

from processing.parser   import parse_all_filings
from processing.chunker  import chunk_all_filings
from processing.embedder import embed_all_chunks, get_db_stats

if __name__ == "__main__":
    print("\n" + "="*60)
    print("  FinSight India — Day 2: Parse + Chunk + Embed")
    print("="*60 + "\n")

    print("STEP 1: Parsing PDFs...\n")
    parse_all_filings()

    print("\nSTEP 2: Chunking text...\n")
    total_chunks = chunk_all_filings()
    print(f"\n[OK] {total_chunks} chunks created")

    print("\nSTEP 3: Embedding into ChromaDB...\n")
    embed_all_chunks()

    stats = get_db_stats()
    print("\n== ChromaDB Stats ==")
    for sector, count in stats.get("by_sector", {}).items():
        print(f"  {sector}: {count} vectors")
    print(f"  Total: {stats.get('total_chunks', 0)} vectors")

    print("\n[OK] Day 2 complete.")
    print("  Vector DB ready at data/chromadb/")
    print("\nNext: python run_day3.py")
