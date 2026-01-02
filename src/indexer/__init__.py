"""
Document Indexing Module for Qdrant Vector Database
Modular architecture with separate concerns.
"""

from .indexer import DocumentIndexer
from .functions.chunk import chunk_document
from .functions.embedding import generate_embeddings
from .functions.qdrant import create_qdrant_client, ensure_collection
from .functions.document import load_document

__all__ = [
    'DocumentIndexer',
    'chunk_document',
    'generate_embeddings',
    'create_qdrant_client',
    'ensure_collection',
    'load_document'
]
