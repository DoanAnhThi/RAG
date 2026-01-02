import sys
import os
from pathlib import Path

# Thêm thư mục gốc vào path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.indexer.indexer import DocumentIndexer

def main():
    # Initialize indexer with Pinecone (will use environment variables)
    indexer = DocumentIndexer()

    # Đường dẫn đến thư mục chứa file
    raw_dir = Path("data/raw")

    # Tìm tất cả file PDF và TXT
    files = []
    for ext in ['*.pdf', '*.txt']:
        files.extend([str(p) for p in raw_dir.glob(ext)])

    if not files:
        print("Không tìm thấy file nào trong data/raw")
        return

    print(f"Bắt đầu index {len(files)} files...")
    indexer.index_multiple_documents(files)

if __name__ == "__main__":
    main()