#!/bin/bash

# Deploy script for RAG application with Qdrant

set -e

echo "🚀 Deploying RAG Application with Qdrant..."

# Build and start services
echo "📦 Building and starting services..."
docker-compose up --build -d

# Wait for Qdrant to be ready
echo "⏳ Waiting for Qdrant to be ready..."
sleep 10

# Check if services are running
echo "🔍 Checking service status..."
docker-compose ps

echo "✅ Deployment completed!"
echo ""
echo "🌐 Services:"
echo "  - Qdrant Dashboard: http://localhost:6333"
echo "  - Application logs: docker-compose logs -f rag_app"
echo ""
echo "🛑 To stop: docker-compose down"
echo "🧹 To cleanup: docker-compose down -v"
