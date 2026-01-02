#!/usr/bin/env python3
"""
Script để xem dữ liệu trong Qdrant collection qua logs
"""

from qdrant_client import QdrantClient
from qdrant_client.models import ScrollRequest
import json

def view_qdrant_data():
    """Xem dữ liệu trong Qdrant collection"""

    # Kết nối tới Qdrant
    client = QdrantClient("http://localhost:6333")

    # Lấy danh sách collections
    collections = client.get_collections()
    print("Available collections:")
    for collection in collections.collections:
        print(f"  - {collection.name}")

    # Chọn collection để xem
    collection_name = "internal_qa"

    if collection_name not in [c.name for c in collections.collections]:
        print(f"Collection '{collection_name}' not found!")
        return

    # Lấy thông tin collection
    collection_info = client.get_collection(collection_name)
    print(f"\nCollection: {collection_name}")
    print(f"Points count: {collection_info.points_count}")
    print(f"Vector size: {collection_info.config.params.vectors.size}")

    # Scroll qua một số points để xem
    print(f"\nFirst 5 points in collection '{collection_name}':")
    print("-" * 50)

    scroll_result = client.scroll(
        collection_name=collection_name,
        scroll_filter=None,
        limit=5,
        with_payload=True,
        with_vectors=True
    )

    for i, point in enumerate(scroll_result[0], 1):
        print(f"\nPoint {i}:")
        print(f"  ID: {point.id}")
        print(f"  Payload keys: {list(point.payload.keys()) if point.payload else 'None'}")
        if point.payload:
            # Hiển thị một phần payload (text đầu tiên)
            text_content = point.payload.get('text', '')[:100] + "..." if len(point.payload.get('text', '')) > 100 else point.payload.get('text', '')
            print(f"  Text preview: {text_content}")
        print(f"  Vector dimension: {len(point.vector) if point.vector else 0}")
        if point.vector:
            # Hiển thị một phần vector (5 phần tử đầu)
            print(f"  Vector preview: [{', '.join([f'{x:.4f}' for x in point.vector[:5]])}...]")

if __name__ == "__main__":
    view_qdrant_data()
