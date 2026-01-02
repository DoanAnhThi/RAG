"""
Chat routes - Handle streaming RAG conversations
"""

from flask import Blueprint, request, Response, stream_with_context, jsonify
import json
import time
from services.rag_service import RAGService
from services.llm_service import LLMService

chat_bp = Blueprint('chat', __name__)

# Initialize services
rag_service = RAGService()
llm_service = LLMService()


@chat_bp.route('/chat/stream', methods=['POST'])
def chat_stream():
    """
    Streaming chat endpoint with RAG
    Returns Server-Sent Events (SSE) stream
    """
    data = request.get_json()
    if not data or 'query' not in data:
        return jsonify({"error": "Query is required"}), 400

    query = data['query'].strip()
    if not query:
        return jsonify({"error": "Query cannot be empty"}), 400

    def generate():
        """Generator function for SSE streaming"""
        try:
            # Step 1: Retrieve context from Pinecone
            yield f"data: {json.dumps({'type': 'retrieving', 'message': 'Searching for relevant documents...'})}\n\n"

            context = rag_service.get_context_for_query(query, max_chunks=5)

            if not context:
                yield f"data: {json.dumps({'type': 'error', 'message': 'No relevant documents found'})}\n\n"
                yield "data: [DONE]\n\n"
                return

            yield f"data: {json.dumps({'type': 'generating', 'message': 'Generating response...'})}\n\n"

            # Step 2: Stream response from OpenAI
            response_text = ""

            for chunk in llm_service.stream_rag_response(
                query=query,
                context=context,
                max_tokens=1000,
                temperature=0.7
            ):
                response_text += chunk
                yield f"data: {json.dumps({'type': 'chunk', 'text': chunk})}\n\n"

            # Step 3: Send completion signal
            yield f"data: {json.dumps({'type': 'complete', 'full_text': response_text})}\n\n"
            yield "data: [DONE]\n\n"

        except Exception as e:
            yield f"data: {json.dumps({'type': 'error', 'message': str(e)})}\n\n"
            yield "data: [DONE]\n\n"

    return Response(
        stream_with_context(generate()),
        mimetype='text/event-stream',
        headers={
            'Cache-Control': 'no-cache',
            'Connection': 'keep-alive',
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Headers': 'Content-Type',
            'Access-Control-Allow-Methods': 'POST, OPTIONS'
        }
    )


@chat_bp.route('/chat', methods=['POST'])
def chat_non_streaming():
    """
    Non-streaming chat endpoint for compatibility
    """
    data = request.get_json()
    if not data or 'query' not in data:
        return jsonify({"error": "Query is required"}), 400

    query = data['query'].strip()
    if not query:
        return jsonify({"error": "Query cannot be empty"}), 400

    try:
        # Get context
        context = rag_service.get_context_for_query(query, max_chunks=5)

        if not context:
            return jsonify({
                "success": False,
                "error": "No relevant documents found",
                "response": ""
            })

        # Generate response
        response = llm_service.generate_rag_response(
            query=query,
            context=context,
            max_tokens=1000,
            temperature=0.7
        )

        return jsonify({
            "success": True,
            "response": response,
            "context_length": len(context)
        })

    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e),
            "response": ""
        }), 500
