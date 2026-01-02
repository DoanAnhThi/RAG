# Azure Free Tier Deployment Guide

This guide explains how to deploy the RAG Document Assistant to Azure Free Tier services.

## Prerequisites

1. **Azure Account**: Free tier account at [azure.microsoft.com/free](https://azure.microsoft.com/free)
2. **Pinecone Account**: Free tier at [pinecone.io](https://pinecone.io)
3. **OpenAI Account**: API key from [platform.openai.com](https://platform.openai.com)
4. **Azure CLI**: Install from [docs.microsoft.com/cli](https://docs.microsoft.com/cli/azure/install-azure-cli)

## Architecture Overview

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

## Step 1: Pinecone Setup

1. Create account at [pinecone.io](https://pinecone.io)
2. Get your API key from the dashboard
3. Note your environment (usually `us-east-1` or `us-west-1`)

## Step 2: OpenAI API Key

1. Create account at [platform.openai.com](https://platform.openai.com)
2. Generate an API key
3. Fund your account with at least $5 (required for API usage)

## Step 3: Deploy Frontend to Azure Static Web Apps

### Option A: GitHub Integration (Recommended)

1. **Push code to GitHub**:
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin https://github.com/yourusername/rag-assistant.git
   git push -u origin main
   ```

2. **Create Azure Static Web App**:
   - Go to [Azure Portal](https://portal.azure.com)
   - Search for "Static Web Apps"
   - Click "Create"
   - Choose your GitHub repository
   - Build configuration:
     - Build preset: `React`
     - App location: `frontend`
     - Output location: `build`
     - API location: (leave empty)

3. **Environment Variables**:
   - In Azure portal, go to your Static Web App
   - Configuration → Environment variables
   - Add: `REACT_APP_API_URL=https://your-backend-url.azurecontainerapps.io/api`

### Option B: Manual Deployment

```bash
# Install Azure CLI extension
az extension add --name staticwebapp

# Login to Azure
az login

# Create resource group (if needed)
az group create --name rag-assistant-rg --location eastus

# Deploy frontend
az staticwebapp create \
  --name rag-frontend \
  --resource-group rag-assistant-rg \
  --source ./frontend \
  --location eastus \
  --branch main \
  --build-properties "appLocation=/,apiLocation=,outputLocation=build"
```

## Step 4: Deploy Backend to Azure Container Apps

### Create Container Registry (Optional)

```bash
# Create Azure Container Registry
az acr create --resource-group rag-assistant-rg --name ragregistry --sku Basic

# Build and push Docker image
az acr build --registry ragregistry --image rag-backend:v1 ./backend
```

### Deploy to Container Apps

```bash
# Install container apps extension
az extension add --name containerapp

# Create container app environment
az containerapp env create \
  --name rag-env \
  --resource-group rag-assistant-rg \
  --location eastus

# Deploy backend
az containerapp create \
  --name rag-backend \
  --resource-group rag-assistant-rg \
  --environment rag-env \
  --image ragregistry.azurecr.io/rag-backend:v1 \
  --target-port 5000 \
  --ingress external \
  --env-vars PINECONE_API_KEY='your-pinecone-key' \
             PINECONE_ENVIRONMENT='us-east-1' \
             PINECONE_INDEX_NAME='rag-docs' \
             OPENAI_API_KEY='your-openai-key' \
             FLASK_ENV='production' \
             CORS_ORIGINS='https://your-frontend.azurestaticapps.net' \
  --cpu 0.5 \
  --memory 1Gi \
  --min-replicas 1 \
  --max-replicas 10
```

## Step 5: Configure CORS

Update the CORS_ORIGINS environment variable in your backend deployment:

```bash
az containerapp update \
  --name rag-backend \
  --resource-group rag-assistant-rg \
  --set-env-vars CORS_ORIGINS='https://your-frontend.azurestaticapps.net'
```

## Step 6: Test Deployment

1. **Frontend**: Visit your Azure Static Web Apps URL
2. **Backend Health**: Check `https://your-backend.azurecontainerapps.io/api/health`
3. **Upload Documents**: Test document upload functionality
4. **Chat**: Test streaming chat with your documents

## Cost Estimation

**Free Tier Limits:**
- Azure Static Web Apps: 100GB bandwidth/month, 0.5GB storage
- Azure Container Apps: 180,000 vCPU-seconds/month, 360,000 GiB-seconds/month
- Pinecone: 1 index, 5M vectors, 100GB storage

**Potential Costs (if exceeding free tier):**
- OpenAI API: ~$0.002/1K tokens (GPT-3.5-turbo)
- Azure Container Apps: ~$0.04/hour for additional usage
- Pinecone: $0.10/GB/month for additional storage

## Troubleshooting

### Frontend Issues
- Check browser console for CORS errors
- Verify REACT_APP_API_URL is set correctly
- Check Azure Static Web Apps build logs

### Backend Issues
- Check container logs: `az containerapp logs show --name rag-backend --resource-group rag-assistant-rg`
- Verify environment variables are set
- Test API endpoints directly

### Common Errors
- **CORS errors**: Update CORS_ORIGINS in backend
- **Pinecone connection**: Check API key and environment
- **OpenAI errors**: Verify API key and billing
- **Container timeouts**: Increase timeout settings

## Scaling (Optional)

For higher usage, consider:

1. **Azure App Service** (paid): Better performance for steady traffic
2. **Azure Kubernetes Service**: For complex scaling requirements
3. **Azure Cognitive Search**: Alternative to Pinecone (50MB free)
4. **Azure OpenAI**: Instead of OpenAI API (different pricing)

## Security Best Practices

1. **Environment Variables**: Never commit secrets to code
2. **Network Security**: Use Azure Firewall for additional security
3. **API Keys**: Rotate regularly and use Azure Key Vault
4. **Monitoring**: Enable Azure Application Insights
5. **Backup**: Regular backups of vector data

## Next Steps

1. **Index Documents**: Upload your documents through the web interface
2. **Test Chat**: Ask questions about your documents
3. **Monitor Usage**: Track costs in Azure portal
4. **Scale as Needed**: Upgrade tiers based on usage patterns
