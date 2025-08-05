#!/bin/bash

# Voice AI Helpdesk System Setup Script
echo "🚀 Setting up Voice AI Helpdesk System..."

# Check if Python 3.8+ is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed."
    echo "Please install Python 3.8 or higher and try again."
    exit 1
fi

# Check Python version
python_version=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
required_version="3.8"

if ! python3 -c "import sys; exit(0 if sys.version_info >= (3, 8) else 1)"; then
    echo "❌ Python 3.8+ is required. Found version: $python_version"
    exit 1
fi

echo "✅ Python version: $python_version"

# Create virtual environment if it doesn't exist
if [ ! -d ".venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv .venv
    echo "✅ Virtual environment created"
else
    echo "✅ Virtual environment already exists"
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source .venv/bin/activate

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "📦 Installing dependencies..."
pip install -r requirements.txt

# Create .env file from template if it doesn't exist
if [ ! -f ".env" ]; then
    echo "📄 Creating .env file from template..."
    cp .env.example .env
    echo "✅ .env file created. Please edit it with your API keys."
else
    echo "✅ .env file already exists"
fi

# Create logs directory
mkdir -p logs
echo "✅ Logs directory created"

# Check if API keys are set
echo "🔍 Checking environment setup..."
if grep -q "your_openai_api_key_here" .env 2>/dev/null; then
    echo "⚠️  OpenAI API key not set in .env file"
    echo "Please edit .env and add your OpenAI API key"
fi

if grep -q "your_elevenlabs_api_key_here" .env 2>/dev/null; then
    echo "⚠️  ElevenLabs API key not set in .env file"
    echo "Please edit .env and add your ElevenLabs API key"
fi

echo ""
echo "🎉 Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env file with your API keys:"
echo "   - Get OpenAI API key from: https://platform.openai.com/api-keys"
echo "   - Get ElevenLabs API key from: https://elevenlabs.io/app/settings/api-keys"
echo ""
echo "2. Run the application:"
echo "   python main.py"
echo ""
echo "3. Or run examples:"
echo "   python examples.py"
echo ""
echo "4. Or start the API server:"
echo "   python api_server.py"
echo ""
echo "📖 For more information, see README.md"
