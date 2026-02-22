# Google Cloud Run Deployment Script (Windows PowerShell)

Write-Host "🚀 Deploying Chatbot to Google Cloud Run" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan

# Check if gcloud is installed
try {
    $null = gcloud --version 2>$null
    Write-Host "✅ Google Cloud SDK found" -ForegroundColor Green
}
catch {
    Write-Host "❌ Google Cloud SDK not found!" -ForegroundColor Red
    Write-Host "📥 Install from: https://cloud.google.com/sdk/docs/install" -ForegroundColor Yellow
    exit 1
}

# Get project ID
Write-Host ""
Write-Host "📋 Google Cloud Projects:" -ForegroundColor Cyan
gcloud projects list --format="table(projectId)"

$projectId = Read-Host "Enter your GCP Project ID"

# Set project
gcloud config set project $projectId

# Authenticate
Write-Host ""
Write-Host "🔐 Authenticating with Google Cloud..." -ForegroundColor Yellow
gcloud auth login

# Enable APIs
Write-Host ""
Write-Host "🔧 Enabling required APIs..." -ForegroundColor Yellow
gcloud services enable run.googleapis.com
gcloud services enable containerregistry.googleapis.com

# Get deployment parameters
$serviceName = Read-Host "Enter service name (e.g. chatbot-api)"
$region = Read-Host "Enter region (e.g. us-central1)"

# Build and push Docker image
Write-Host ""
Write-Host "🐳 Building and pushing Docker image..." -ForegroundColor Yellow
gcloud builds submit --tag "gcr.io/$projectId/$serviceName"

# Deploy to Cloud Run
Write-Host ""
Write-Host "🚀 Deploying to Cloud Run..." -ForegroundColor Yellow

$secretKey = -join ((48..57) + (97..102) | Get-Random -Count 64 | ForEach-Object {[char]$_})

gcloud run deploy $serviceName `
    --image "gcr.io/$projectId/$serviceName" `
    --platform managed `
    --region $region `
    --allow-unauthenticated `
    --set-env-vars `
        "APP_ENV=production,SECRET_KEY=$secretKey,OPENAI_API_KEY=sk-your-key,DATABASE_URL=sqlite:///./chatbot.db,ACCESS_TOKEN_EXPIRE_MINUTES=30,LLM_PROVIDER=openai"

Write-Host ""
Write-Host "✅ Deployment complete!" -ForegroundColor Green
Write-Host ""
Write-Host "📍 Get your service URL:" -ForegroundColor Cyan
gcloud run services describe $serviceName --platform managed --region $region --format='value(status.url)'
