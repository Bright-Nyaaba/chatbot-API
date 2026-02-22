# Windows Setup Script for Chatbot Deployment

Write-Host "🚀 Chatbot API - Setup Script (Windows)" -ForegroundColor Cyan
Write-Host "=======================================" -ForegroundColor Cyan
Write-Host ""

# Check Python
try {
    $pythonVersion = python --version
    Write-Host "✅ Python found: $pythonVersion" -ForegroundColor Green
}
catch {
    Write-Host "❌ Python is not installed. Please install Python 3.11+" -ForegroundColor Red
    exit 1
}

# Create virtual environment
if (!(Test-Path "venv")) {
    Write-Host "📦 Creating virtual environment..." -ForegroundColor Yellow
    python -m venv venv
}

Write-Host "🔧 Activating virtual environment..." -ForegroundColor Yellow
& "venv\Scripts\Activate.ps1"

# Install dependencies
Write-Host "📥 Installing dependencies..." -ForegroundColor Yellow
python -m pip install --upgrade pip
pip install -r requirements.txt

# Check .env file
if (!(Test-Path ".env")) {
    Write-Host "⚠️  .env file not found. Creating from .env.example..." -ForegroundColor Yellow
    Copy-Item ".env.example" -Destination ".env"
    Write-Host "📝 Please edit .env with your configuration:" -ForegroundColor Cyan
    Write-Host "   - DATABASE_URL" -ForegroundColor Cyan
    Write-Host "   - SECRET_KEY" -ForegroundColor Cyan
    Write-Host "   - OPENAI_API_KEY" -ForegroundColor Cyan
}

Write-Host ""
Write-Host "✅ Setup complete!" -ForegroundColor Green
Write-Host ""
Write-Host "📚 Next steps:" -ForegroundColor Cyan
Write-Host "1. Edit .env with your configuration"
Write-Host "2. Run: python main.py"
Write-Host "3. Visit: http://localhost:8000/docs"
Write-Host ""
Write-Host "Deploy using:" -ForegroundColor Cyan
Write-Host "  - Docker: docker-compose up -d"
Write-Host "  - Heroku: git push heroku main"
Write-Host "  - Cloud Run: gcloud run deploy..."
