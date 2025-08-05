"""
Main application entry point for the Voice AI Helpdesk system.
"""
import asyncio
import sys
import os
from pathlib import Path
from loguru import logger
from src.config import load_config
from src.orchestrator import VoiceAIOrchestrator

def setup_logging():
    """Set up logging configuration."""
    logger.remove()  # Remove default handler
    logger.add(
        sys.stdout,
        level="INFO",
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>"
    )
    logger.add(
        "logs/voice_ai_helpdesk.log",
        rotation="10 MB",
        retention="7 days",
        level="DEBUG",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}"
    )

async def check_environment():
    """Check if required environment variables are set."""
    config = load_config()
    
    missing_keys = []
    if not config.openai.api_key:
        missing_keys.append("OPENAI_API_KEY")
    if not config.elevenlabs.api_key:
        missing_keys.append("ELEVENLABS_API_KEY")
    
    if missing_keys:
        logger.error(f"Missing required environment variables: {', '.join(missing_keys)}")
        logger.info("Please set these in your .env file or environment variables")
        return False
    
    return True

async def main():
    """Main application function."""
    # Set up logging
    setup_logging()
    
    # Create logs directory
    Path("logs").mkdir(exist_ok=True)
    
    logger.info("🚀 Starting Voice AI Helpdesk System")
    
    # Check environment
    if not await check_environment():
        sys.exit(1)
    
    try:
        # Initialize orchestrator
        orchestrator = VoiceAIOrchestrator()
        
        # Validate services
        if not await orchestrator.validate_services():
            logger.error("Service validation failed. Please check your API keys and configuration.")
            sys.exit(1)
        
        print("\n" + "="*60)
        print("🎙️  Voice AI Helpdesk System - Speech-to-Speech Mode")
        print("="*60)
        print("🔊 Starting automatic voice conversation...")
        print("🎤 The system will listen for your voice input continuously")
        print("🤖 AI responses will be played back automatically")
        print("📊 Real-time VAD (Voice Activity Detection) enabled")
        print("⌨️  Press Ctrl+C to stop the conversation")
        print("="*60)
        
        # Start the conversation session
        session_started = await orchestrator.start_conversation_session()
        if not session_started:
            logger.error("Failed to start conversation session")
            sys.exit(1)
        
        print("✅ Voice AI session started successfully!")
        print("🎤 You can start speaking now...")
        
        # Start continuous voice conversation
        # This will run indefinitely until interrupted
        await orchestrator.start_voice_conversation(duration_seconds=5)  # 5-second chunks
    
    except KeyboardInterrupt:
        print("\n🛑 Voice conversation stopped by user")
        logger.info("Application interrupted by user")
    except Exception as e:
        logger.error(f"Application error: {e}")
        print(f"❌ Error: {e}")
    finally:
        logger.info("🛑 Voice AI Helpdesk System stopped")

async def test_components(orchestrator: VoiceAIOrchestrator):
    """Test individual components."""
    print("\n🧪 Component Testing")
    print("1. Test ElevenLabs Agent Creation")
    print("2. Test Audio Devices")
    print("3. Test Text Communication")
    print("4. Back to main menu")
    
    choice = input("Select test (1-4): ").strip()
    
    if choice == "1":
        print("🔄 Testing ElevenLabs Agent Creation...")
        success = await orchestrator.start_conversation_session()
        if success:
            print("✅ Agent created and connected successfully")
            agents = await orchestrator.get_available_agents()
            print(f"📊 Available agents: {len(agents)}")
        else:
            print("❌ Agent creation failed")
    
    elif choice == "2":
        print("🎧 Audio Input Devices:")
        input_devices = orchestrator.audio_manager.get_input_devices()
        for device in input_devices:
            print(f"  - {device['name']} (Index: {device['index']})")
        
        print("\n🔊 Audio Output Devices:")
        output_devices = orchestrator.audio_manager.get_output_devices()
        for device in output_devices:
            print(f"  - {device['name']} (Index: {device['index']})")
    
    elif choice == "3":
        test_text = input("Enter test text: ").strip() or "Hello, this is a test message."
        print("🔄 Testing text communication with ElevenLabs agent...")
        
        if not orchestrator.conversation_active:
            success = await orchestrator.start_conversation_session()
            if not success:
                print("❌ Failed to start conversation session")
                return
        
        success = await orchestrator.process_text_input(test_text)
        if success:
            print("✅ Text message sent successfully")
            print("🔊 Check audio output for response")
        else:
            print("❌ Text communication test failed")

if __name__ == "__main__":
    asyncio.run(main())
