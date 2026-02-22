#!/bin/bash
# Setup script for chatbot deployment

set -e

echo "🚀 Chatbot API - Setup Script"
echo "=============================="

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.11+"
    exit 1
fi

echo "✅ Python found: $(python3 --version)"

# Check if pip is installed
if ! command -v pip &> /dev/null; then
    echo "❌ pip is not installed. Please install pip"
    exit 1
fi

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "⚠️  .env file not found. Creating from .env.example..."
    cp .env.example .env
    echo "📝 Please edit .env with your configuration:"
    echo "   - DATABASE_URL"
    echo "   - SECRET_KEY"
    echo "   - OPENAI_API_KEY"
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "📚 Next steps:"
echo "1. Edit .env with your configuration"
echo "2. Run: python main.py"
echo "3. Visit: http://localhost:8000/docs"
echo ""
echo "Deploy using:"
echo "  - Docker: docker-compose up -d"
echo "  - Heroku: git push heroku main"
echo "  - Cloud Run: gcloud run deploy..."
