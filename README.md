# RAG Document Assistant with Streaming

Hệ thống AI trợ lý tài liệu sử dụng RAG (Retrieval-Augmented Generation) với streaming responses, phù hợp cho Azure Free Tier.

## ✨ Tính năng

- 🤖 **Chat với tài liệu**: Hỏi đáp bằng ngôn ngữ tự nhiên về nội dung tài liệu
- 📄 **Upload tài liệu**: Hỗ trợ PDF và TXT files
- ⚡ **Streaming responses**: Trả lời real-time với hiệu ứng typing
- ☁️ **Cloud-native**: Triển khai trên Azure Free Tier
- 🔍 **Vector search**: Tìm kiếm ngữ nghĩa với Pinecone
- 🎨 **Modern UI**: Giao diện React với responsive design

## 🏗️ Kiến trúc hệ thống

```
┌─────────────────┐    ┌─────────────────┐
│   React Frontend│    │  Flask Backend  │
│ Azure Static Web│    │Azure Container  │
│      Apps       │◄──►│     Apps        │
│                 │    │                 │
└─────────────────┘    └─────────────────┘
         │                       │
         └───────────────────────┼──────────────────────┐
                                 ▼                       ▼
                    ┌─────────────────┐    ┌─────────────────┐
                    │    Pinecone     │    │    OpenAI API   │
                    │  Vector DB      │    │   GPT Models    │
                    │   (Free Tier)   │    │                 │
                    └─────────────────┘    └─────────────────┘
```

## 📁 Cấu trúc dự án

```
RAG-agent/
├── backend/                    # Flask API backend
│   ├── app.py                 # Main Flask application
│   ├── routes/                # API endpoints
│   ├── services/              # Business logic
│   ├── requirements.txt       # Python dependencies
│   └── Dockerfile            # Container config
├── frontend/                  # React frontend
│   ├── src/
│   │   ├── components/       # React components
│   │   ├── services/         # API client
│   │   └── App.jsx          # Main app
│   ├── package.json
│   └── Dockerfile           # Frontend container
├── src/                      # Shared core logic
│   ├── indexer/             # Document indexing
│   └── retriever/           # Vector search
├── scripts/                  # Utility scripts
├── data/                     # Document storage
├── docker-compose.yml        # Local development
├── env.example.backend       # Backend env template
├── env.example.frontend      # Frontend env template
└── AZURE_DEPLOYMENT.md       # Azure deployment guide
```

## 🚀 Quick Start

### 1. Local Development

```bash
# Clone repository
git clone <repository-url>
cd rag-agent

# Copy environment files
cp env.example.backend .env.backend
cp env.example.frontend frontend/.env

# Edit environment variables with your API keys
# Pinecone: https://pinecone.io
# OpenAI: https://platform.openai.com

# Start with Docker Compose
docker-compose up --build

# Frontend: http://localhost:3000
# Backend API: http://localhost:5000
```

### 2. Azure Free Tier Deployment

Xem hướng dẫn chi tiết trong [`AZURE_DEPLOYMENT.md`](AZURE_DEPLOYMENT.md)

## 🔧 Cấu hình Environment

### Backend (.env.backend)
```env
PINECONE_API_KEY=your_pinecone_key
PINECONE_ENVIRONMENT=us-east-1
PINECONE_INDEX_NAME=rag-docs
OPENAI_API_KEY=your_openai_key
FLASK_ENV=development
CORS_ORIGINS=http://localhost:3000
```

### Frontend (frontend/.env)
```env
REACT_APP_API_URL=http://localhost:5000/api
```

## 📡 API Endpoints

### Chat & Streaming
- `POST /api/chat/stream` - Streaming RAG responses (Server-Sent Events)
- `POST /api/chat` - Non-streaming chat (compatibility)

### Document Management
- `POST /api/upload` - Upload single document
- `POST /api/upload/batch` - Upload multiple documents

### Search & Info
- `GET /api/search` - Vector similarity search
- `GET /api/index/info` - Index statistics
- `GET /api/health` - Health check

## 💻 Sử dụng

### 1. Upload Documents
- Chọn tab "Upload Documents"
- Drag & drop hoặc click để chọn files
- Hỗ trợ PDF và TXT (max 10MB/file)

### 2. Chat với Documents
- Chọn tab "Chat"
- Hỏi bằng ngôn ngữ tự nhiên
- Nhận streaming responses với hiệu ứng typing

### 3. Ví dụ queries
```
"Tóm tắt nội dung chính của tài liệu"
"Ý nghĩa của khái niệm X trong văn bản"
"So sánh A và B theo tài liệu"
```

## 🛠️ Development

### Backend Development
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
flask run
```

### Frontend Development
```bash
cd frontend
npm install
npm start
```

### Testing Scripts
```bash
# Index documents
python -m scripts.indexing

# Test search
python -m scripts.search_demo "your query"
```

## 🎯 Performance Optimization

### Memory Optimization
- Batch processing cho large documents
- Smaller embedding models: `paraphrase-MiniLM-L3-v2`
- Chunk size: 1000 characters, overlap: 200

### Cost Optimization
- **Pinecone**: Free tier (5M vectors, 1 index)
- **Azure**: Free tier cho Static Web Apps & Container Apps
- **OpenAI**: ~$0.002/1K tokens (GPT-3.5-turbo)

## 🔍 Troubleshooting

### Frontend Issues
```bash
# Check React app
cd frontend && npm start

# Check environment variables
cat frontend/.env
```

### Backend Issues
```bash
# Check Flask app
cd backend && python app.py

# Check API health
curl http://localhost:5000/api/health
```

### Common Errors
- **CORS errors**: Check CORS_ORIGINS in backend
- **Pinecone connection**: Verify API key và environment
- **OpenAI errors**: Check API key và billing
- **File upload**: Check file size limits (10MB)

## 📊 Monitoring

### Local Monitoring
- Backend logs: `docker-compose logs backend`
- Frontend console: Browser DevTools
- API testing: Postman hoặc curl

### Production Monitoring
- Azure Application Insights
- Container Apps logs
- Pinecone dashboard

## 🔒 Security

- API keys stored as environment variables
- CORS protection
- Input validation
- File type restrictions
- Azure security features

## 🚀 Scaling

Khi cần scale up:
1. **Azure App Service** (paid tier)
2. **Azure Kubernetes Service**
3. **Azure Cognitive Search** (alternative vector DB)
4. **Azure OpenAI** (managed OpenAI)

## 📝 License

MIT License - see LICENSE file for details.

## 🤝 Contributing

1. Fork repository
2. Create feature branch
3. Commit changes
4. Push to branch
5. Create Pull Request

## 📞 Support

- Issues: GitHub Issues
- Documentation: [`AZURE_DEPLOYMENT.md`](AZURE_DEPLOYMENT.md)
- Email: your-email@example.com
