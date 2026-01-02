"""
Document Loading Functions
Handle loading and basic processing of documents.
"""

from pathlib import Path
from typing import Any, List
import logging

# Document processing
from langchain_community.document_loaders import PyPDFLoader, TextLoader

logger = logging.getLogger(__name__)


def load_document(file_path: str) -> List[Any]:
    """
    Load a document from file path.

    Args:
        file_path: Path to the document file

    Returns:
        List of document objects

    Raises:
        FileNotFoundError: If file doesn't exist
        ValueError: If file format is not supported
    """
    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    logger.info(f"Loading document: {file_path}")

    try:
        # Choose appropriate loader based on file extension
        if file_path.suffix.lower() == '.pdf':
            loader = PyPDFLoader(str(file_path))
        elif file_path.suffix.lower() == '.txt':
            loader = TextLoader(str(file_path), encoding='utf-8')
        else:
            raise ValueError(f"Unsupported file format: {file_path.suffix}")

        documents = loader.load()
        logger.info(f"Successfully loaded document with {len(documents)} pages/sections")

        return documents

    except Exception as e:
        logger.error(f"Error loading document {file_path}: {e}")
        raise


def validate_file_format(file_path: str) -> bool:
    """
    Validate if file format is supported.

    Args:
        file_path: Path to check

    Returns:
        True if supported, False otherwise
    """
    supported_extensions = ['.pdf', '.txt']
    file_path = Path(file_path)

    return file_path.suffix.lower() in supported_extensions


def get_file_info(file_path: str) -> dict:
    """
    Get basic information about a file.

    Args:
        file_path: Path to file

    Returns:
        Dict with file information
    """
    file_path = Path(file_path)

    return {
        'path': str(file_path),
        'name': file_path.name,
        'extension': file_path.suffix,
        'size': file_path.stat().st_size if file_path.exists() else 0,
        'exists': file_path.exists()
    }
