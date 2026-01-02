"""
RAG Service - Orchestrates retrieval and generation
"""

import os
import sys
from pathlib import Path
from typing import List, Dict, Any, Optional

# Add project root to path to import existing modules
project_root = Path(__file__).parent.parent.parent
sys.path.append(str(project_root))

from src.indexer.indexer import DocumentIndexer
from src.retriever.search import KnowledgeRetriever


class RAGService:
    """Service for RAG (Retrieval-Augmented Generation) operations"""

    def __init__(self):
        # Initialize components with environment variables
        self.indexer = DocumentIndexer(
            pinecone_api_key=os.getenv("PINECONE_API_KEY"),
            pinecone_environment=os.getenv("PINECONE_ENVIRONMENT", "us-east-1"),
            index_name=os.getenv("PINECONE_INDEX_NAME", "rag-docs")
        )

        self.retriever = KnowledgeRetriever(
            pinecone_api_key=os.getenv("PINECONE_API_KEY"),
            pinecone_environment=os.getenv("PINECONE_ENVIRONMENT", "us-east-1"),
            index_name=os.getenv("PINECONE_INDEX_NAME", "rag-docs")
        )

    def index_document(self, file_path: str, metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Index a document and return status

        Args:
            file_path: Path to the document file
            metadata: Additional metadata

        Returns:
            Dict with indexing results
        """
        try:
            chunk_count = self.indexer.index_document(file_path, metadata)
            return {
                "success": True,
                "chunks_indexed": chunk_count,
                "message": f"Successfully indexed {chunk_count} chunks"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to index document"
            }

    def search_documents(self, query: str, limit: int = 5, score_threshold: float = 0.0) -> Dict[str, Any]:
        """
        Search for relevant documents

        Args:
            query: Search query
            limit: Maximum results to return
            score_threshold: Minimum similarity score

        Returns:
            Dict with search results
        """
        try:
            results = self.retriever.search(
                query=query,
                limit=limit,
                score_threshold=score_threshold
            )

            return {
                "success": True,
                "results": results,
                "count": len(results)
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "results": [],
                "count": 0
            }

    def get_context_for_query(self, query: str, max_chunks: int = 5) -> str:
        """
        Get relevant context documents for a query

        Args:
            query: User query
            max_chunks: Maximum number of document chunks to retrieve

        Returns:
            Concatenated context text
        """
        search_result = self.search_documents(query, limit=max_chunks)

        if not search_result["success"]:
            return ""

        # Extract and combine text from results
        context_parts = []
        for result in search_result["results"]:
            text = result.get("text", "").strip()
            if text:
                context_parts.append(text)

        return "\n\n".join(context_parts)

    def get_index_info(self) -> Dict[str, Any]:
        """
        Get information about the vector index

        Returns:
            Dict with index information
        """
        try:
            info = self.indexer.get_index_info()
            return {
                "success": True,
                "info": info
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "info": None
            }
