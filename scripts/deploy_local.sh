#!/bin/bash

# Local deployment script for RAG Document Assistant
# This script sets up the entire system for local development

set -e

echo "🚀 RAG Document Assistant - Local Deployment"
echo "============================================="

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if Docker Compose is available
if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    echo "❌ Docker Compose is not available. Please install Docker Compose."
    exit 1
fi

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p data/raw data/processed logs

# Copy environment files if they don't exist
if [ ! -f ".env.backend" ]; then
    echo "📋 Copying backend environment template..."
    cp env.example.backend .env.backend
    echo "⚠️  Please edit .env.backend with your API keys before running!"
fi

if [ ! -f "frontend/.env" ]; then
    echo "📋 Copying frontend environment template..."
    cp env.example.frontend frontend/.env
    echo "✅ Frontend environment configured for local development"
fi

# Check environment variables
echo "🔧 Checking environment configuration..."
if ! grep -q "your_pinecone_api_key_here" .env.backend 2>/dev/null; then
    echo "✅ Pinecone API key appears to be configured"
else
    echo "⚠️  Please set your PINECONE_API_KEY in .env.backend"
fi

if ! grep -q "your_openai_api_key_here" .env.backend 2>/dev/null; then
    echo "✅ OpenAI API key appears to be configured"
else
    echo "⚠️  Please set your OPENAI_API_KEY in .env.backend"
fi

# Build and start services
echo "🐳 Building and starting Docker services..."
if command -v docker-compose &> /dev/null; then
    docker-compose down 2>/dev/null || true
    docker-compose up --build -d
else
    docker compose down 2>/dev/null || true
    docker compose up --build -d
fi

# Wait for services to start
echo "⏳ Waiting for services to start..."
sleep 10

# Check if services are running
echo "🔍 Checking service status..."
if command -v docker-compose &> /dev/null; then
    docker-compose ps
else
    docker compose ps
fi

# Test backend health
echo "🏥 Testing backend health..."
max_attempts=10
attempt=1

while [ $attempt -le $max_attempts ]; do
    if curl -f http://localhost:5000/api/health &>/dev/null; then
        echo "✅ Backend is healthy!"
        break
    else
        echo "⏳ Attempt $attempt/$max_attempts: Backend not ready yet..."
        sleep 5
        attempt=$((attempt + 1))
    fi
done

if [ $attempt -gt $max_attempts ]; then
    echo "❌ Backend failed to start properly"
    echo "📋 Check logs with: docker-compose logs backend"
    exit 1
fi

# Test frontend
echo "🌐 Testing frontend..."
if curl -f http://localhost:3000 &>/dev/null; then
    echo "✅ Frontend is accessible!"
else
    echo "⚠️  Frontend may still be building. Check status with: docker-compose logs frontend"
fi

echo ""
echo "🎉 Deployment completed successfully!"
echo ""
echo "📱 Access your application:"
echo "   Frontend: http://localhost:3000"
echo "   Backend API: http://localhost:5000"
echo "   API Health: http://localhost:5000/api/health"
echo ""
echo "🛠️  Useful commands:"
echo "   View logs: docker-compose logs -f"
echo "   Stop services: docker-compose down"
echo "   Restart: docker-compose restart"
echo ""
echo "📚 Next steps:"
echo "   1. Open http://localhost:3000 in your browser"
echo "   2. Upload some documents in the Upload tab"
echo "   3. Start chatting with your documents!"
echo ""
echo "📖 For production deployment, see AZURE_DEPLOYMENT.md"
