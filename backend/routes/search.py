"""
Search routes - Handle vector similarity search
"""

from flask import Blueprint, request, jsonify
from services.rag_service import RAGService

search_bp = Blueprint('search', __name__)

# Initialize service
rag_service = RAGService()


@search_bp.route('/search', methods=['GET', 'POST'])
def search_documents():
    """
    Search for documents using vector similarity
    """
    if request.method == 'GET':
        query = request.args.get('q', '').strip()
        limit = int(request.args.get('limit', 5))
        threshold = float(request.args.get('threshold', 0.0))
    else:  # POST
        data = request.get_json()
        if not data or 'query' not in data:
            return jsonify({"error": "Query is required"}), 400

        query = data.get('query', '').strip()
        limit = data.get('limit', 5)
        threshold = data.get('threshold', 0.0)

    if not query:
        return jsonify({"error": "Query cannot be empty"}), 400

    try:
        result = rag_service.search_documents(
            query=query,
            limit=limit,
            score_threshold=threshold
        )

        if result["success"]:
            return jsonify({
                "success": True,
                "query": query,
                "results": result["results"],
                "count": result["count"]
            })
        else:
            return jsonify({
                "success": False,
                "error": result["error"],
                "results": [],
                "count": 0
            }), 500

    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e),
            "results": [],
            "count": 0
        }), 500


@search_bp.route('/index/info', methods=['GET'])
def get_index_info():
    """
    Get information about the vector index
    """
    try:
        result = rag_service.get_index_info()

        if result["success"]:
            return jsonify({
                "success": True,
                "index_info": result["info"]
            })
        else:
            return jsonify({
                "success": False,
                "error": result["error"]
            }), 500

    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500
