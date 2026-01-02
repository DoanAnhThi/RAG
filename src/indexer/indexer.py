"""
Document Indexing Module for Qdrant Vector Database
Chỉ thực hiện việc indexing tài liệu vào Qdrant, không bao gồm retrieval/search.
Modular architecture with separate concerns.
"""

from typing import List, Dict, Any, Optional
import logging

# Import từ các modules riêng biệt
from .functions.document import load_document, validate_file_format
from .functions.chunk import chunk_document, extract_texts_from_chunks
from .functions.embedding import load_embedding_model, generate_embeddings
from .functions.pinecone_db import (
    create_pinecone_client,
    ensure_index,
    prepare_vectors_for_indexing,
    index_vectors_to_pinecone,
    get_index_info
)

# Configuration
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DocumentIndexer:
    """
    Class chỉ thực hiện indexing tài liệu vào Qdrant vector database.
    Sử dụng modular architecture với các functions tách riêng.
    """

    def __init__(
        self,
        pinecone_api_key: str = None,
        pinecone_environment: str = "us-east-1",
        index_name: str = "rag-docs",
        embedding_model: str = "all-MiniLM-L6-v2",
        chunk_size: int = 1000,
        chunk_overlap: int = 200
    ):
        """
        Khởi tạo indexer.

        Args:
            pinecone_api_key: Pinecone API key
            pinecone_environment: Pinecone environment
            index_name: Tên index trong Pinecone
            embedding_model: Model embedding
            chunk_size: Kích thước chunk text
            chunk_overlap: Overlap giữa các chunk
        """
        self.pinecone_api_key = pinecone_api_key
        self.pinecone_environment = pinecone_environment
        self.index_name = index_name
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

        # Khởi tạo các components
        self.pinecone_client = create_pinecone_client(pinecone_api_key, pinecone_environment)
        self.embedding_model = load_embedding_model(embedding_model)

        # Tạo index nếu chưa tồn tại
        self._ensure_index_exists()

    def _ensure_index_exists(self):
        """Tạo index trong Pinecone nếu chưa có."""
        # Lấy embedding dimension từ model
        sample_text = "test document for dimension"
        sample_embedding = generate_embeddings([sample_text], self.embedding_model, show_progress=False)
        vector_dim = len(sample_embedding[0]) if sample_embedding else 384  # fallback

        self.pinecone_index = ensure_index(self.pinecone_client, self.index_name, vector_dim)

    def index_document(self, file_path: str, metadata: Optional[Dict[str, Any]] = None, batch_size: int = 20) -> int:
        """
        Index một tài liệu duy nhất vào Pinecone.

        Args:
            file_path: Đường dẫn đến file
            metadata: Metadata bổ sung
            batch_size: Kích thước batch để xử lý (giảm memory usage)

        Returns:
            Số lượng chunks đã index
        """
        # Validate file format
        if not validate_file_format(file_path):
            raise ValueError(f"Unsupported file format: {file_path}")

        # Load document
        documents = load_document(file_path)

        # Chunk document
        chunks = chunk_document(documents, self.chunk_size, self.chunk_overlap)

        # Extract texts
        texts = extract_texts_from_chunks(chunks)

        # Process in batches to reduce memory usage
        total_indexed = 0
        for i in range(0, len(texts), batch_size):
            batch_texts = texts[i:i+batch_size]
            batch_chunks = chunks[i:i+batch_size]

            # Generate embeddings for batch
            batch_embeddings = generate_embeddings(batch_texts, self.embedding_model)

            # Prepare vectors for indexing
            vectors = prepare_vectors_for_indexing(batch_texts, batch_embeddings, batch_chunks, metadata)

            # Index batch to Pinecone
            batch_count = index_vectors_to_pinecone(self.pinecone_index, vectors)
            total_indexed += batch_count

        return total_indexed

    def index_multiple_documents(self, file_paths: List[str], metadata: Optional[Dict[str, Any]] = None) -> int:
        """
        Index nhiều tài liệu cùng lúc.

        Args:
            file_paths: List đường dẫn các file
            metadata: Metadata chung cho tất cả

        Returns:
            Tổng số chunks đã index
        """
        total_chunks = 0

        for file_path in file_paths:
            try:
                chunks_count = self.index_document(file_path, metadata)
                total_chunks += chunks_count
                logger.info(f"Hoàn thành index {file_path}: {chunks_count} chunks")
            except Exception as e:
                logger.error(f"Lỗi khi index {file_path}: {e}")
                continue

        logger.info(f"Tổng số chunks đã index: {total_chunks}")
        return total_chunks

    def get_index_info(self) -> Optional[Dict[str, Any]]:
        """
        Get information about the index.

        Returns:
            Dict with index info or None if error
        """
        return get_index_info(self.pinecone_client, self.index_name)


def main():
    """Ví dụ sử dụng command line."""
    import argparse

    parser = argparse.ArgumentParser(description="Index tài liệu vào Pinecone")
    parser.add_argument("--pinecone-api-key", help="Pinecone API key")
    parser.add_argument("--pinecone-env", default="us-east-1",
                       help="Pinecone environment")
    parser.add_argument("--index", default="rag-docs",
                       help="Tên index Pinecone")
    parser.add_argument("--file", help="File cần index")
    parser.add_argument("--model", default="all-MiniLM-L6-v2",
                       help="Embedding model")
    parser.add_argument("--chunk-size", type=int, default=1000,
                       help="Kích thước chunk")
    parser.add_argument("--chunk-overlap", type=int, default=200,
                       help="Overlap giữa chunks")
    parser.add_argument("--batch-size", type=int, default=20,
                       help="Batch size for processing")

    args = parser.parse_args()

    # Khởi tạo indexer
    indexer = DocumentIndexer(
        pinecone_api_key=args.pinecone_api_key,
        pinecone_environment=args.pinecone_env,
        index_name=args.index,
        embedding_model=args.model,
        chunk_size=args.chunk_size,
        chunk_overlap=args.chunk_overlap
    )

    try:
        if args.file:
            count = indexer.index_document(args.file)
            print(f"✅ Đã index {count} chunks từ file: {args.file}")
        else:
            print("Vui lòng chỉ định --file để index")

    except Exception as e:
        logger.error(f"Indexing thất bại: {e}")
        return 1

    return 0


if __name__ == "__main__":
    exit(main())
