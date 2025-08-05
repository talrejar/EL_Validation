"""
Interactive menu application for the Voice AI Helpdesk system.
This provides a menu-driven interface for testing and configuration.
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
    """Main application function with interactive menu."""
    # Set up logging
    setup_logging()
    
    # Create logs directory
    Path("logs").mkdir(exist_ok=True)
    
    logger.info("🚀 Starting Voice AI Helpdesk System - Interactive Menu")
    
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
        
        # Display menu
        while True:
            print("\n" + "="*50)
            print("🎙️  Voice AI Helpdesk System - Interactive Menu")
            print("="*50)
            print("1. Start voice conversation")
            print("2. Process text input")
            print("3. Test individual components")
            print("4. View available agents")
            print("5. End conversation session")
            print("6. Exit")
            print("="*50)
            
            choice = input("Select an option (1-6): ").strip()
            
            if choice == "1":
                duration = input("Recording duration per input (default 5 seconds): ").strip()
                try:
                    duration = int(duration) if duration else 5
                except ValueError:
                    duration = 5
                
                print(f"🎤 Starting voice conversation with {duration}s recording chunks...")
                print("⌨️  Press Ctrl+C to stop the conversation")
                await orchestrator.start_voice_conversation(duration)
            
            elif choice == "2":
                text_input = input("Enter your text: ").strip()
                if text_input:
                    print("🔄 Processing...")
                    
                    # Start conversation session if not active
                    if not orchestrator.conversation_active:
                        session_started = await orchestrator.start_conversation_session()
                        if not session_started:
                            print("❌ Failed to start conversation session")
                            continue
                    
                    # Process the text
                    success = await orchestrator.process_text_input(text_input)
                    if success:
                        print("✅ Message sent to AI agent")
                        print("🔊 Listen for the response...")
                        # Give some time for the response to be processed
                        await asyncio.sleep(3)
                    else:
                        print("❌ Failed to process your input")
            
            elif choice == "3":
                await test_components(orchestrator)
            
            elif choice == "4":
                # Show available agents
                agents = await orchestrator.get_available_agents()
                if agents:
                    print("\n📝 Available Agents:")
                    for i, agent in enumerate(agents, 1):
                        print(f"{i}. {agent.get('name', 'Unnamed')} (ID: {agent.get('agent_id', 'Unknown')})")
                else:
                    print("📝 No agents available")
            
            elif choice == "5":
                # Stop current conversation session
                await orchestrator.stop_conversation()
                print("🗑️  Conversation session ended")
            
            elif choice == "6":
                print("👋 Goodbye!")
                break
            
            else:
                print("❌ Invalid option. Please try again.")
    
    except KeyboardInterrupt:
        logger.info("Application interrupted by user")
        print("\n🛑 Returning to main menu...")
    except Exception as e:
        logger.error(f"Application error: {e}")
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
