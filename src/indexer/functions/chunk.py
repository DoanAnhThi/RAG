"""
Text Chunking Functions
Handle splitting documents into manageable chunks.
"""

from typing import List, Any
import logging

# Text splitting
from langchain_text_splitters import RecursiveCharacterTextSplitter

logger = logging.getLogger(__name__)


def create_text_splitter(chunk_size: int = 1000, chunk_overlap: int = 200) -> RecursiveCharacterTextSplitter:
    """
    Create a configured text splitter.

    Args:
        chunk_size: Maximum size of each chunk
        chunk_overlap: Number of characters to overlap between chunks

    Returns:
        Configured RecursiveCharacterTextSplitter
    """
    return RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
        separators=["\n\n", "\n", " ", ""]
    )


def chunk_document(documents: List[Any], chunk_size: int = 1000, chunk_overlap: int = 200) -> List[Any]:
    """
    Split documents into chunks.

    Args:
        documents: List of document objects
        chunk_size: Maximum size of each chunk
        chunk_overlap: Number of characters to overlap

    Returns:
        List of document chunks
    """
    if not documents:
        logger.warning("No documents to chunk")
        return []

    logger.info(f"Chunking {len(documents)} documents with size={chunk_size}, overlap={chunk_overlap}")

    text_splitter = create_text_splitter(chunk_size, chunk_overlap)
    chunks = text_splitter.split_documents(documents)

    logger.info(f"Created {len(chunks)} chunks from {len(documents)} documents")
    return chunks


def extract_texts_from_chunks(chunks: List[Any]) -> List[str]:
    """
    Extract text content from document chunks.

    Args:
        chunks: List of document chunks

    Returns:
        List of text strings
    """
    return [chunk.page_content for chunk in chunks]


def calculate_chunk_stats(chunks: List[Any]) -> dict:
    """
    Calculate statistics about chunks.

    Args:
        chunks: List of document chunks

    Returns:
        Dict with chunk statistics
    """
    if not chunks:
        return {'total_chunks': 0, 'avg_length': 0, 'max_length': 0, 'min_length': 0}

    texts = extract_texts_from_chunks(chunks)
    lengths = [len(text) for text in texts]

    return {
        'total_chunks': len(chunks),
        'avg_length': sum(lengths) / len(lengths),
        'max_length': max(lengths),
        'min_length': min(lengths),
        'total_characters': sum(lengths)
    }
