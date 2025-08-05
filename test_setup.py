"""
Test script to validate the Voice AI Helpdesk System setup.
Run this script to ensure all components are properly configured.
"""
import asyncio
import sys
import os
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent / 'src'))

try:
    from src.config import load_config
    from src.conversational_agent import ElevenLabsAgent
    from src.audio_manager import AudioManager
    from src.orchestrator import VoiceAIOrchestrator
    print("✅ All imports successful")
except ImportError as e:
    print(f"❌ Import error: {e}")
    sys.exit(1)

async def test_configuration():
    """Test configuration loading."""
    print("\n🔧 Testing configuration...")
    try:
        config = load_config()
        print(f"✅ Configuration loaded")
        
        # Check if API keys are set (not the default placeholder values)
        if config.openai.api_key and config.openai.api_key != "":
            if config.openai.api_key == "your_openai_api_key_here":
                print("⚠️  OpenAI API key is still set to placeholder value")
            elif config.openai.api_key.startswith("sk-"):
                print("✅ OpenAI API key is configured")
            else:
                print("⚠️  OpenAI API key format may be incorrect (should start with 'sk-')")
        else:
            print("❌ OpenAI API key is not set")
        
        if config.elevenlabs.api_key and config.elevenlabs.api_key != "":
            if config.elevenlabs.api_key == "your_elevenlabs_api_key_here":
                print("⚠️  ElevenLabs API key is still set to placeholder value")
            elif config.elevenlabs.api_key.startswith("sk_"):
                print("✅ ElevenLabs API key is configured")
            else:
                print("⚠️  ElevenLabs API key format may be incorrect (should start with 'sk_')")
        else:
            print("❌ ElevenLabs API key is not set")
        
        return config
    except Exception as e:
        print(f"❌ Configuration error: {e}")
        return None

async def test_component_initialization(config):
    """Test individual component initialization."""
    print("\n🧩 Testing component initialization...")
    
    try:
        # Test ElevenLabs Agent
        agent = ElevenLabsAgent(config)
        print("✅ ElevenLabs Conversational Agent initialized")
        print(f"📊 VAD threshold: {agent.vad_threshold}")
        print(f"🎤 VAD support: {'✅ Enabled' if hasattr(agent, 'current_vad_score') else '❌ Disabled'}")
    except Exception as e:
        print(f"❌ Agent initialization error: {e}")
    
    try:
        # Test Audio Manager
        audio = AudioManager(config.audio)
        print("✅ Audio manager initialized")
        
        # Test device detection
        input_devices = audio.get_input_devices()
        output_devices = audio.get_output_devices()
        print(f"✅ Found {len(input_devices)} input devices, {len(output_devices)} output devices")
    except Exception as e:
        print(f"❌ Audio manager error: {e}")

async def test_orchestrator(config):
    """Test orchestrator initialization."""
    print("\n🎼 Testing orchestrator...")
    
    try:
        orchestrator = VoiceAIOrchestrator(config)
        print("✅ Orchestrator initialized")
        
        # Only test API connections if API keys are properly set
        if (config.openai.api_key != "your_openai_api_key_here" and 
            config.elevenlabs.api_key != "your_elevenlabs_api_key_here" and
            config.openai.api_key.startswith("sk-") and
            config.elevenlabs.api_key.startswith("sk_")):
            print("🔍 Testing API connections...")
            is_valid = await orchestrator.validate_services()
            if is_valid:
                print("✅ All services validated successfully")
            else:
                print("❌ Some services failed validation")
        else:
            print("⚠️  Skipping API validation (API keys not properly configured)")
        
        return orchestrator
    except Exception as e:
        print(f"❌ Orchestrator error: {e}")
        return None

def test_file_structure():
    """Test that all required files exist."""
    print("\n📁 Testing file structure...")
    
    required_files = [
        "main.py",
        "examples.py", 
        "api_server.py",
        "requirements.txt",
        ".env",
        ".env.example",
        "README.md",
        "src/__init__.py",
        "src/config.py",
        "src/orchestrator.py",
        "src/conversational_agent.py",
        "src/audio_manager.py",
        ".vscode/tasks.json",
        ".github/copilot-instructions.md"
    ]
    
    missing_files = []
    for file_path in required_files:
        if not Path(file_path).exists():
            missing_files.append(file_path)
        else:
            print(f"✅ {file_path}")
    
    if missing_files:
        print(f"❌ Missing files: {missing_files}")
    else:
        print("✅ All required files present")

async def main():
    """Run all tests."""
    print("🧪 Voice AI Helpdesk System - Setup Validation")
    print("=" * 50)
    
    # Test file structure
    test_file_structure()
    
    # Test configuration
    config = await test_configuration()
    if not config:
        print("\n❌ Configuration test failed. Cannot proceed with other tests.")
        return
    
    # Test components
    await test_component_initialization(config)
    
    # Test orchestrator
    orchestrator = await test_orchestrator(config)
    
    print("\n" + "=" * 50)
    print("🎉 Setup validation complete!")
    print("\nNext steps:")
    print("1. If you see API key warnings, edit .env file with your actual API keys")
    print("2. Run 'python main.py' to start the interactive helpdesk")
    print("3. Run 'python vad_monitor.py' to test VAD (Voice Activity Detection)")
    print("4. Run 'python examples.py' to try examples")
    print("5. Run 'python api_server.py' to start the web API")

if __name__ == "__main__":
    asyncio.run(main())
