"""
Upload routes - Handle document upload and indexing
"""

from flask import Blueprint, request, jsonify
import os
import tempfile
from werkzeug.utils import secure_filename
from pathlib import Path
import uuid
from services.rag_service import RAGService

upload_bp = Blueprint('upload', __name__)

# Initialize service
rag_service = RAGService()

# Configure upload settings
ALLOWED_EXTENSIONS = {'pdf', 'txt'}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
UPLOAD_FOLDER = Path(tempfile.gettempdir()) / 'rag_uploads'

# Create upload directory if it doesn't exist
UPLOAD_FOLDER.mkdir(exist_ok=True)


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@upload_bp.route('/upload', methods=['POST'])
def upload_document():
    """
    Upload and index a document
    """
    try:
        # Check if file is in request
        if 'file' not in request.files:
            return jsonify({"error": "No file provided"}), 400

        file = request.files['file']
        if file.filename == '':
            return jsonify({"error": "No file selected"}), 400

        # Validate file
        if not allowed_file(file.filename):
            return jsonify({
                "error": f"File type not allowed. Allowed types: {', '.join(ALLOWED_EXTENSIONS)}"
            }), 400

        # Check file size
        file.seek(0, os.SEEK_END)
        file_size = file.tell()
        file.seek(0)

        if file_size > MAX_FILE_SIZE:
            return jsonify({
                "error": f"File too large. Maximum size: {MAX_FILE_SIZE / (1024*1024)}MB"
            }), 400

        # Secure filename and save
        filename = secure_filename(file.filename)
        unique_filename = f"{uuid.uuid4()}_{filename}"
        file_path = UPLOAD_FOLDER / unique_filename

        file.save(str(file_path))

        # Prepare metadata
        metadata = {
            "original_filename": filename,
            "file_size": file_size,
            "upload_timestamp": str(uuid.uuid4())
        }

        # Index document
        result = rag_service.index_document(str(file_path), metadata)

        # Clean up temp file
        try:
            file_path.unlink()
        except:
            pass  # Ignore cleanup errors

        if result["success"]:
            return jsonify({
                "success": True,
                "message": result["message"],
                "chunks_indexed": result["chunks_indexed"],
                "filename": filename
            })
        else:
            return jsonify({
                "success": False,
                "error": result["message"]
            }), 500

    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Upload failed: {str(e)}"
        }), 500


@upload_bp.route('/upload/batch', methods=['POST'])
def upload_batch():
    """
    Upload and index multiple documents
    """
    try:
        if 'files' not in request.files:
            return jsonify({"error": "No files provided"}), 400

        files = request.files.getlist('files')
        if not files or all(f.filename == '' for f in files):
            return jsonify({"error": "No files selected"}), 400

        results = []
        total_chunks = 0

        for file in files:
            if file.filename == '':
                continue

            # Validate file
            if not allowed_file(file.filename):
                results.append({
                    "filename": file.filename,
                    "success": False,
                    "error": "File type not allowed"
                })
                continue

            # Check file size
            file.seek(0, os.SEEK_END)
            file_size = file.tell()
            file.seek(0)

            if file_size > MAX_FILE_SIZE:
                results.append({
                    "filename": file.filename,
                    "success": False,
                    "error": "File too large"
                })
                continue

            # Save and index
            filename = secure_filename(file.filename)
            unique_filename = f"{uuid.uuid4()}_{filename}"
            file_path = UPLOAD_FOLDER / unique_filename

            file.save(str(file_path))

            metadata = {
                "original_filename": filename,
                "file_size": file_size,
                "upload_timestamp": str(uuid.uuid4())
            }

            result = rag_service.index_document(str(file_path), metadata)

            # Clean up
            try:
                file_path.unlink()
            except:
                pass

            if result["success"]:
                total_chunks += result["chunks_indexed"]
                results.append({
                    "filename": filename,
                    "success": True,
                    "chunks_indexed": result["chunks_indexed"]
                })
            else:
                results.append({
                    "filename": filename,
                    "success": False,
                    "error": result["message"]
                })

        successful_uploads = sum(1 for r in results if r["success"])

        return jsonify({
            "success": True,
            "total_files": len(results),
            "successful_uploads": successful_uploads,
            "total_chunks_indexed": total_chunks,
            "results": results
        })

    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Batch upload failed: {str(e)}"
        }), 500
