"""
Pinecone Database Operations
Handle all interactions with Pinecone vector database.
"""

import uuid
from typing import List, Dict, Any, Optional
import logging
import os

# Pinecone
from pinecone import Pinecone, ServerlessSpec

logger = logging.getLogger(__name__)


def create_pinecone_client(api_key: str = None, environment: str = "us-east-1") -> Pinecone:
    """
    Create and return a Pinecone client.

    Args:
        api_key: Pinecone API key
        environment: Pinecone environment

    Returns:
        Configured Pinecone client
    """
    api_key = api_key or os.getenv("PINECONE_API_KEY")
    if not api_key:
        raise ValueError("PINECONE_API_KEY environment variable required")

    logger.info(f"Connecting to Pinecone in environment: {environment}")
    pc = Pinecone(api_key=api_key)

    # Test connection
    try:
        pc.list_indexes()
        logger.info("Pinecone connection successful")
    except Exception as e:
        logger.error(f"Failed to connect to Pinecone: {e}")
        raise

    return pc


def ensure_index(pc: Pinecone, index_name: str, vector_dim: int, metric: str = "cosine") -> Any:
    """
    Ensure index exists, create if it doesn't.

    Args:
        pc: Pinecone client
        index_name: Name of the index
        vector_dim: Dimension of vectors
        metric: Similarity metric

    Returns:
        Index object
    """
    try:
        existing_indexes = pc.list_indexes().names()

        if index_name not in existing_indexes:
            logger.info(f"Creating Pinecone index: {index_name} with dimension {vector_dim}")

            pc.create_index(
                name=index_name,
                dimension=vector_dim,
                metric=metric,
                spec=ServerlessSpec(cloud='aws', region='us-east-1')
            )
            logger.info(f"Index {index_name} created successfully")
        else:
            logger.info(f"Index {index_name} already exists")

        return pc.Index(index_name)

    except Exception as e:
        logger.error(f"Error creating/checking index: {e}")
        raise


def prepare_vectors_for_indexing(
    texts: List[str],
    embeddings: List[List[float]],
    chunks: List[Any],
    metadata: Optional[Dict[str, Any]] = None
) -> List[tuple]:
    """
    Prepare vectors for indexing into Pinecone.

    Args:
        texts: List of text content
        embeddings: List of embedding vectors
        chunks: List of original document chunks (for metadata)
        metadata: Additional metadata to add

    Returns:
        List of tuples (id, vector, metadata) ready for indexing
    """
    if len(texts) != len(embeddings):
        raise ValueError(f"Mismatch: {len(texts)} texts but {len(embeddings)} embeddings")

    vectors = []

    for i, (text, embedding) in enumerate(zip(texts, embeddings)):
        # Generate unique ID
        vector_id = f"vec_{uuid.uuid4()}"

        # Prepare metadata
        vector_metadata = {
            "text": text,
            "chunk_id": i,
        }

        # Add metadata from original chunk if available
        if i < len(chunks) and hasattr(chunks[i], 'metadata'):
            chunk_meta = chunks[i].metadata
            if 'source' in chunk_meta:
                vector_metadata['source'] = chunk_meta['source']
            if 'page' in chunk_meta:
                # Convert 0-based page index to 1-based page number for human readability
                try:
                    vector_metadata['page'] = int(chunk_meta['page']) + 1
                except (ValueError, TypeError):
                    vector_metadata['page'] = chunk_meta['page']

        # Add custom metadata
        if metadata:
            vector_metadata.update(metadata)

        vectors.append((vector_id, embedding, vector_metadata))

    logger.info(f"Prepared {len(vectors)} vectors for indexing")
    return vectors


def index_vectors_to_pinecone(index, vectors: List[tuple]) -> int:
    """
    Index vectors into Pinecone index.

    Args:
        index: Pinecone index object
        vectors: List of tuples (id, vector, metadata) to index

    Returns:
        Number of vectors indexed
    """
    if not vectors:
        logger.warning("No vectors to index")
        return 0

    logger.info(f"Indexing {len(vectors)} vectors into Pinecone index")

    try:
        index.upsert(vectors=vectors)
        logger.info(f"Successfully indexed {len(vectors)} vectors")
        return len(vectors)

    except Exception as e:
        logger.error(f"Error indexing vectors: {e}")
        raise


def search_pinecone(index, query_vector: List[float], top_k: int = 5, filter_dict: Optional[Dict] = None) -> List[Dict[str, Any]]:
    """
    Search Pinecone index.

    Args:
        index: Pinecone index object
        query_vector: Query embedding vector
        top_k: Number of results to return
        filter_dict: Optional metadata filters

    Returns:
        List of search results with text, score, and metadata
    """
    try:
        search_results = index.query(
            vector=query_vector,
            top_k=top_k,
            include_metadata=True,
            filter=filter_dict
        )

        results = []
        for match in search_results.matches:
            result = {
                "text": match.metadata.get("text", ""),
                "score": match.score,
                "metadata": {k: v for k, v in match.metadata.items() if k != "text"}
            }
            results.append(result)

        logger.info(f"Found {len(results)} results from Pinecone search")
        return results

    except Exception as e:
        logger.error(f"Error searching Pinecone: {e}")
        raise


def get_index_info(pc: Pinecone, index_name: str) -> Optional[Dict[str, Any]]:
    """
    Get information about an index.

    Args:
        pc: Pinecone client
        index_name: Name of index

    Returns:
        Dict with index info or None if error
    """
    try:
        indexes = pc.list_indexes()
        index_info = next((idx for idx in indexes if idx.name == index_name), None)

        if index_info:
            return {
                "name": index_info.name,
                "dimension": index_info.dimension,
                "metric": index_info.metric,
                "status": index_info.status
            }
        return None

    except Exception as e:
        logger.error(f"Error getting index info: {e}")
        return None


def delete_index(pc: Pinecone, index_name: str) -> bool:
    """
    Delete an index.

    Args:
        pc: Pinecone client
        index_name: Name of index to delete

    Returns:
        True if successful, False otherwise
    """
    try:
        pc.delete_index(index_name)
        logger.info(f"Index '{index_name}' deleted successfully")
        return True
    except Exception as e:
        logger.error(f"Error deleting index '{index_name}': {e}")
        return False


# Alias functions for backward compatibility
def create_qdrant_client(url: str = None) -> Pinecone:
    """Alias for create_pinecone_client"""
    return create_pinecone_client()

def ensure_collection(pc: Pinecone, collection_name: str, vector_dim: int):
    """Alias for ensure_index"""
    return ensure_index(pc, collection_name, vector_dim)

def prepare_points_for_indexing(*args, **kwargs):
    """Alias for prepare_vectors_for_indexing"""
    return prepare_vectors_for_indexing(*args, **kwargs)

def index_points_to_qdrant(index, points: List[tuple]):
    """Alias for index_vectors_to_pinecone"""
    return index_vectors_to_pinecone(index, points)

def get_collection_info(pc: Pinecone, collection_name: str):
    """Alias for get_index_info"""
    return get_index_info(pc, collection_name)

def delete_collection(pc: Pinecone, collection_name: str):
    """Alias for delete_index"""
    return delete_index(pc, collection_name)
