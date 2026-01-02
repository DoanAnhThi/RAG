#!/usr/bin/env python3
"""
Script to demonstrate the search functionality.
Usage: python -m scripts.search_demo "your query here"
"""

import argparse
import sys
import os
import time

# Add project root to python path to allow imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.retriever.search import KnowledgeRetriever

def main():
    parser = argparse.ArgumentParser(description="Search for documents in the Knowledge Base")
    parser.add_argument("query", help="The search query text")
    parser.add_argument("--limit", type=int, default=3, help="Number of results to return")
    parser.add_argument("--threshold", type=float, default=0.2, help="Minimum similarity score")
    
    args = parser.parse_args()

    print(f"\n🔍 Searching for: {args.query}")
    print("-" * 50)

    try:
        start_time = time.time()
        retriever = KnowledgeRetriever()  # Will use environment variables
        results = retriever.search(
            query=args.query,
            limit=args.limit,
            score_threshold=args.threshold
        )
        end_time = time.time()
        elapsed_time = (end_time - start_time) * 1000  # Convert to milliseconds

        if not results:
            print(f"❌ No relevant results found. (Time: {elapsed_time:.2f}ms)")
            return

        print(f"✅ Found {len(results)} results in {elapsed_time:.2f}ms")

        for i, res in enumerate(results, 1):
            print(f"\n📄 Result #{i} (Score: {res['score']:.4f})")
            print(f"Source: {res['metadata'].get('source', 'Unknown')} | Page: {res['metadata'].get('page', 'Unknown')}")
            print(f"Content: {res['text'][:300]}...") # Show first 300 chars
            print("-" * 30)

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()

