import React, { useState, useRef } from 'react';
import { uploadDocument, uploadDocuments } from '../services/api';
import './UploadDocument.css';

const UploadDocument = () => {
  const [files, setFiles] = useState([]);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadResults, setUploadResults] = useState(null);
  const [dragActive, setDragActive] = useState(false);
  const fileInputRef = useRef(null);

  const handleFiles = (selectedFiles) => {
    const validFiles = Array.from(selectedFiles).filter(file => {
      const validTypes = ['application/pdf', 'text/plain'];
      const validExtensions = ['.pdf', '.txt'];
      const fileName = file.name.toLowerCase();

      return validTypes.includes(file.type) ||
             validExtensions.some(ext => fileName.endsWith(ext));
    });

    if (validFiles.length !== selectedFiles.length) {
      alert('Some files were skipped. Only PDF and TXT files are supported.');
    }

    setFiles(validFiles);
    setUploadResults(null);
  };

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);

    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      handleFiles(e.dataTransfer.files);
    }
  };

  const handleFileSelect = (e) => {
    if (e.target.files && e.target.files.length > 0) {
      handleFiles(e.target.files);
    }
  };

  const handleUpload = async () => {
    if (files.length === 0) return;

    setIsUploading(true);
    setUploadResults(null);

    try {
      let result;
      if (files.length === 1) {
        result = await uploadDocument(files[0]);
      } else {
        result = await uploadDocuments(files);
      }

      setUploadResults(result);
      if (result.success) {
        setFiles([]); // Clear files on success
      }
    } catch (error) {
      setUploadResults({
        success: false,
        error: error.message
      });
    } finally {
      setIsUploading(false);
    }
  };

  const removeFile = (index) => {
    setFiles(files.filter((_, i) => i !== index));
  };

  const formatFileSize = (bytes) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  return (
    <div className="upload-document">
      <div className="upload-header">
        <h2>Upload Documents</h2>
        <p>Upload PDF or TXT files to add them to your knowledge base</p>
      </div>

      <div className="upload-zone">
        <div
          className={`drop-zone ${dragActive ? 'active' : ''}`}
          onDragEnter={handleDrag}
          onDragLeave={handleDrag}
          onDragOver={handleDrag}
          onDrop={handleDrop}
          onClick={() => fileInputRef.current?.click()}
        >
          <div className="drop-zone-content">
            <div className="drop-icon">📄</div>
            <p>Drag & drop files here, or click to select</p>
            <small>Supported formats: PDF, TXT (Max 10MB each)</small>
          </div>
        </div>

        <input
          ref={fileInputRef}
          type="file"
          multiple
          accept=".pdf,.txt"
          onChange={handleFileSelect}
          style={{ display: 'none' }}
        />
      </div>

      {files.length > 0 && (
        <div className="file-list">
          <h3>Selected Files ({files.length})</h3>
          {files.map((file, index) => (
            <div key={index} className="file-item">
              <div className="file-info">
                <span className="file-name">{file.name}</span>
                <span className="file-size">{formatFileSize(file.size)}</span>
              </div>
              <button
                className="remove-file"
                onClick={() => removeFile(index)}
                disabled={isUploading}
              >
                ✕
              </button>
            </div>
          ))}

          <button
            className="upload-button"
            onClick={handleUpload}
            disabled={isUploading}
          >
            {isUploading ? 'Uploading...' : `Upload ${files.length} File${files.length > 1 ? 's' : ''}`}
          </button>
        </div>
      )}

      {uploadResults && (
        <div className={`upload-results ${uploadResults.success ? 'success' : 'error'}`}>
          <h3>{uploadResults.success ? 'Upload Successful' : 'Upload Failed'}</h3>

          {uploadResults.success ? (
            <div className="results-content">
              {uploadResults.results ? (
                // Batch upload results
                <div>
                  <p>Processed {uploadResults.total_files} files</p>
                  <p>Successful: {uploadResults.successful_uploads}</p>
                  <p>Total chunks indexed: {uploadResults.total_chunks_indexed}</p>

                  {uploadResults.results.map((result, index) => (
                    <div key={index} className={`result-item ${result.success ? 'success' : 'error'}`}>
                      <strong>{result.filename}</strong>
                      {result.success ? (
                        <span>: {result.chunks_indexed} chunks indexed</span>
                      ) : (
                        <span>: {result.error}</span>
                      )}
                    </div>
                  ))}
                </div>
              ) : (
                // Single upload result
                <div>
                  <p><strong>{uploadResults.filename}</strong></p>
                  <p>{uploadResults.message}</p>
                  <p>Chunks indexed: {uploadResults.chunks_indexed}</p>
                </div>
              )}
            </div>
          ) : (
            <p>{uploadResults.error}</p>
          )}
        </div>
      )}
    </div>
  );
};

export default UploadDocument;
