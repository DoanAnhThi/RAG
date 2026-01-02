#!/usr/bin/env python3
"""
System testing script for RAG Document Assistant
Tests core functionality: indexing, search, and API endpoints
"""

import os
import sys
import time
import requests
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

def test_pinecone_connection():
    """Test Pinecone connection"""
    print("🔗 Testing Pinecone connection...")

    try:
        from src.indexer.functions.pinecone_db import create_pinecone_client

        pc = create_pinecone_client()
        indexes = pc.list_indexes()
        print(f"✅ Pinecone connected. Available indexes: {[idx.name for idx in indexes]}")
        return True
    except Exception as e:
        print(f"❌ Pinecone connection failed: {e}")
        return False

def test_indexer():
    """Test document indexing"""
    print("\n📄 Testing document indexer...")

    try:
        from src.indexer.indexer import DocumentIndexer

        indexer = DocumentIndexer()
        print("✅ Indexer initialized successfully")
        return True
    except Exception as e:
        print(f"❌ Indexer initialization failed: {e}")
        return False

def test_retriever():
    """Test document retrieval"""
    print("\n🔍 Testing retriever...")

    try:
        from src.retriever.search import KnowledgeRetriever

        retriever = KnowledgeRetriever()
        print("✅ Retriever initialized successfully")
        return True
    except Exception as e:
        print(f"❌ Retriever initialization failed: {e}")
        return False

def test_backend_health(base_url="http://localhost:5000"):
    """Test backend API health"""
    print(f"\n🏥 Testing backend health at {base_url}...")

    try:
        response = requests.get(f"{base_url}/api/health", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Backend healthy: {data}")
            return True
        else:
            print(f"❌ Backend unhealthy: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Backend connection failed: {e}")
        return False

def test_backend_search(base_url="http://localhost:5000"):
    """Test backend search endpoint"""
    print(f"\n🔍 Testing backend search at {base_url}...")

    try:
        payload = {"query": "test query", "limit": 3}
        response = requests.post(f"{base_url}/api/search", json=payload, timeout=30)

        if response.status_code == 200:
            data = response.json()
            print(f"✅ Search successful: {len(data.get('results', []))} results")
            return True
        else:
            print(f"❌ Search failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ Search request failed: {e}")
        return False

def test_streaming_chat(base_url="http://localhost:5000"):
    """Test streaming chat endpoint"""
    print(f"\n💬 Testing streaming chat at {base_url}...")

    try:
        payload = {"query": "Hello, can you help me?"}
        response = requests.post(
            f"{base_url}/api/chat/stream",
            json=payload,
            timeout=30,
            stream=True
        )

        if response.status_code == 200:
            print("✅ Streaming chat endpoint accessible")
            # Note: Full streaming test would require EventSource client
            return True
        else:
            print(f"❌ Streaming chat failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Streaming chat request failed: {e}")
        return False

def test_document_processing():
    """Test document processing pipeline"""
    print("\n📝 Testing document processing...")

    try:
        from src.indexer.functions.document import load_document, validate_file_format
        from src.indexer.functions.chunk import chunk_document, extract_texts_from_chunks

        # Test with existing sample file
        sample_files = list(Path("data/raw").glob("*"))
        if sample_files:
            sample_file = sample_files[0]
            print(f"Testing with sample file: {sample_file}")

            if validate_file_format(str(sample_file)):
                documents = load_document(str(sample_file))
                chunks = chunk_document(documents)
                texts = extract_texts_from_chunks(chunks)

                print(f"✅ Document processing successful: {len(documents)} docs, {len(chunks)} chunks, {len(texts)} texts")
                return True
            else:
                print("❌ Sample file format not supported")
                return False
        else:
            print("⚠️  No sample files found in data/raw/")
            return True  # Not a failure, just no data
    except Exception as e:
        print(f"❌ Document processing failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🧪 RAG Document Assistant - System Tests")
    print("=" * 50)

    # Environment checks
    print("\n🔧 Environment Configuration:")
    pinecone_key = os.getenv("PINECONE_API_KEY")
    openai_key = os.getenv("OPENAI_API_KEY")

    print(f"Pinecone API Key: {'✅ Set' if pinecone_key else '❌ Missing'}")
    print(f"OpenAI API Key: {'✅ Set' if openai_key else '❌ Missing'}")

    if not pinecone_key:
        print("\n⚠️  Please set PINECONE_API_KEY environment variable")
    if not openai_key:
        print("⚠️  Please set OPENAI_API_KEY environment variable")

    # Component tests
    results = []

    results.append(("Pinecone Connection", test_pinecone_connection()))
    results.append(("Document Indexer", test_indexer()))
    results.append(("Document Retriever", test_retriever()))
    results.append(("Document Processing", test_document_processing()))

    # API tests (only if backend is likely running)
    backend_url = os.getenv("BACKEND_URL", "http://localhost:5000")

    if os.getenv("TEST_BACKEND", "false").lower() == "true":
        results.append(("Backend Health", test_backend_health(backend_url)))
        results.append(("Backend Search", test_backend_search(backend_url)))
        results.append(("Streaming Chat", test_streaming_chat(backend_url)))
    else:
        print(f"\n🚀 Backend API tests skipped. Run with TEST_BACKEND=true to test {backend_url}")

    # Summary
    print("\n" + "=" * 50)
    print("📊 Test Results Summary:")

    passed = 0
    total = len(results)

    for test_name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"  {status} {test_name}")
        if success:
            passed += 1

    print(f"\n🎯 Overall: {passed}/{total} tests passed")

    if passed == total:
        print("🎉 All tests passed! System is ready.")
        return 0
    else:
        print("⚠️  Some tests failed. Check configuration and try again.")
        return 1

if __name__ == "__main__":
    exit(main())
