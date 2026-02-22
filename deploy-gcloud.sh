#!/bin/bash
# Google Cloud Run Deployment Script

set -e

echo "🚀 Deploying Chatbot to Google Cloud Run"
echo "=========================================="

# Check if gcloud is installed
if ! command -v gcloud &> /dev/null; then
    echo "❌ Google Cloud SDK not found!"
    echo "📥 Install from: https://cloud.google.com/sdk/docs/install"
    exit 1
fi

# Get project ID
echo ""
echo "📋 Google Cloud Projects:"
gcloud projects list --format="table(projectId)"

read -p "Enter your GCP Project ID: " PROJECT_ID

# Set project
gcloud config set project $PROJECT_ID

# Authenticate if needed
echo ""
echo "🔐 Authenticating with Google Cloud..."
gcloud auth login

# Enable required APIs
echo ""
echo "🔧 Enabling Cloud Run API..."
gcloud services enable run.googleapis.com
gcloud services enable containerregistry.googleapis.com

# Set configuration variables
read -p "Enter a name for your service (e.g. chatbot-api): " SERVICE_NAME
read -p "Enter deployment region (e.g. us-central1): " REGION

echo ""
echo "🐳 Building and pushing Docker image..."

# Build and push to Container Registry
gcloud builds submit --tag gcr.io/$PROJECT_ID/$SERVICE_NAME

echo ""
echo "🚀 Deploying to Cloud Run..."

gcloud run deploy $SERVICE_NAME \
    --image gcr.io/$PROJECT_ID/$SERVICE_NAME \
    --platform managed \
    --region $REGION \
    --allow-unauthenticated \
    --set-env-vars \
        APP_ENV=production,\
        SECRET_KEY=$(openssl rand -hex 32),\
        OPENAI_API_KEY=$OPENAI_API_KEY,\
        DATABASE_URL=sqlite:///./chatbot.db,\
        ACCESS_TOKEN_EXPIRE_MINUTES=30,\
        LLM_PROVIDER=openai

echo ""
echo "✅ Deployment complete!"
echo ""
echo "Get your service URL:"
gcloud run services describe $SERVICE_NAME --platform managed --region $REGION --format='value(status.url)'
