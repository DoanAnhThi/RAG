"""
Search Logic
Core retrieval functionality using Qdrant and SentenceTransformers.
"""

import logging
from typing import List, Dict, Any, Optional

from src.indexer.functions.embedding import load_embedding_model
from src.indexer.functions.pinecone_db import create_pinecone_client, search_pinecone

# Configure logging
logger = logging.getLogger(__name__)

class KnowledgeRetriever:
    """
    Class handles retrieval of documents from Qdrant based on semantic similarity.
    """

    def __init__(
        self,
        pinecone_api_key: str = None,
        pinecone_environment: str = "us-east-1",
        index_name: str = "rag-docs",
        embedding_model: str = "all-MiniLM-L6-v2"
    ):
        """
        Initialize the retriever.

        Args:
            pinecone_api_key: Pinecone API key
            pinecone_environment: Pinecone environment
            index_name: Name of the index to search in
            embedding_model: Name of the embedding model (must match the one used for indexing)
        """
        self.index_name = index_name

        # Initialize components
        self.pinecone_client = create_pinecone_client(pinecone_api_key, pinecone_environment)
        self.pinecone_index = self.pinecone_client.Index(index_name)
        self.model = load_embedding_model(embedding_model)

    def search(
        self, 
        query: str, 
        limit: int = 5, 
        score_threshold: float = 0.0,
        filter_metadata: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Search for relevant documents.

        Args:
            query: The user's question or search text
            limit: Maximum number of results to return
            score_threshold: Minimum similarity score to include a result
            filter_metadata: Optional dictionary to filter results (e.g., {'source': 'file.pdf'})

        Returns:
            List of search results, where each result is a dict with text, score, and metadata.
        """
        logger.info(f"Searching for: '{query}' (limit={limit})")

        # 1. Convert query to vector
        query_vector = self.model.encode(query).tolist()

        # 2. Perform search in Pinecone
        try:
            results = search_pinecone(
                index=self.pinecone_index,
                query_vector=query_vector,
                top_k=limit,
                filter_dict=filter_metadata
            )

            # Filter by score threshold if specified
            if score_threshold > 0.0:
                results = [r for r in results if r["score"] >= score_threshold]

        except Exception as e:
            logger.error(f"Search failed: {e}")
            return []

        logger.info(f"Found {len(results)} results")
        return results

