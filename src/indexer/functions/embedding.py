"""
Embedding Functions
Handle text embedding generation using SentenceTransformers.
"""

from typing import List, Union
import logging

# Embeddings
from sentence_transformers import SentenceTransformer

logger = logging.getLogger(__name__)


def load_embedding_model(model_name: str = "all-MiniLM-L6-v2") -> SentenceTransformer:
    """
    Load and return a SentenceTransformer model.

    Args:
        model_name: Name of the embedding model to load

    Returns:
        Loaded SentenceTransformer model
    """
    logger.info(f"Loading embedding model: {model_name}")
    model = SentenceTransformer(model_name)
    logger.info(f"Model loaded successfully. Dimension: {model.get_sentence_embedding_dimension()}")
    return model


def generate_embeddings(texts: List[str], model: SentenceTransformer, show_progress: bool = True) -> List[List[float]]:
    """
    Generate embeddings for a list of texts.

    Args:
        texts: List of text strings to embed
        model: Pre-loaded SentenceTransformer model
        show_progress: Whether to show progress bar

    Returns:
        List of embedding vectors
    """
    if not texts:
        logger.warning("No texts to embed")
        return []

    logger.info(f"Generating embeddings for {len(texts)} texts")

    # Set show_progress_bar based on parameter
    embeddings = model.encode(texts, show_progress_bar=show_progress)
    embeddings_list = embeddings.tolist()

    logger.info(f"Generated {len(embeddings_list)} embeddings with dimension {len(embeddings_list[0]) if embeddings_list else 0}")
    return embeddings_list


def get_model_info(model: SentenceTransformer) -> dict:
    """
    Get information about a loaded embedding model.

    Args:
        model: SentenceTransformer model

    Returns:
        Dict with model information
    """
    return {
        'model_name': model.__class__.__name__,
        'dimension': model.get_sentence_embedding_dimension(),
        'max_seq_length': model.get_max_seq_length(),
        'device': str(model.device)
    }


def validate_embeddings(embeddings: List[List[float]], expected_dim: int = None) -> bool:
    """
    Validate embedding vectors.

    Args:
        embeddings: List of embedding vectors
        expected_dim: Expected dimension (optional)

    Returns:
        True if valid, False otherwise
    """
    if not embeddings:
        return False

    # Check all vectors have same dimension
    dims = [len(vec) for vec in embeddings]
    if len(set(dims)) != 1:
        logger.error(f"Inconsistent embedding dimensions: {dims}")
        return False

    # Check expected dimension if provided
    if expected_dim and dims[0] != expected_dim:
        logger.error(f"Embedding dimension {dims[0]} doesn't match expected {expected_dim}")
        return False

    return True
