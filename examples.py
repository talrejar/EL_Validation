"""
Example usage scripts for the Voice AI Helpdesk System.
"""
import asyncio
import os
from src.orchestrator import VoiceAIOrchestrator

async def basic_text_example():
    """Basic example using text input."""
    print("🔄 Basic Text Example")
    
    # Initialize orchestrator
    orchestrator = VoiceAIOrchestrator()
    
    # Validate services
    if not await orchestrator.validate_services():
        print("❌ Service validation failed")
        return
    
    # Process text input
    text_input = "Hello, I'm having trouble with my account login. Can you help me?"
    print(f"📝 Input: {text_input}")
    
    # Get intent analysis
    intent = await orchestrator.analyze_request_intent(text_input)
    print(f"🎯 Intent: {intent}")
    
    # Process and get audio response
    audio_path = await orchestrator.process_text_input(text_input)
    if audio_path:
        print(f"🔊 Audio response generated: {audio_path}")
        # Play the audio
        await orchestrator.audio_manager.play_audio_from_file(audio_path)
        # Clean up
        os.unlink(audio_path)
    else:
        print("❌ Failed to process input")

async def streaming_example():
    """Example of streaming responses."""
    print("🔄 Streaming Response Example")
    
    orchestrator = VoiceAIOrchestrator()
    
    if not await orchestrator.validate_services():
        print("❌ Service validation failed")
        return
    
    text_input = "Can you explain the process for resetting my password?"
    print(f"📝 Input: {text_input}")
    print("🔊 Streaming audio response...")
    
    # Get streaming audio response
    audio_chunks = []
    async for chunk in orchestrator.get_streaming_response(text_input):
        audio_chunks.append(chunk)
        print(".", end="", flush=True)  # Show progress
    
    if audio_chunks:
        # Combine chunks and play
        full_audio = b''.join(audio_chunks)
        await orchestrator.audio_manager.play_audio_from_bytes(full_audio)
        print("\n✅ Streaming complete")
    else:
        print("\n❌ No audio generated")

async def voice_recording_example():
    """Example of voice recording and processing."""
    print("🔄 Voice Recording Example")
    
    orchestrator = VoiceAIOrchestrator()
    
    if not await orchestrator.validate_services():
        print("❌ Service validation failed")
        return
    
    print("🎙️ Press Enter to start recording for 5 seconds...")
    input()
    
    # Record audio to temporary file
    import tempfile
    with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_file:
        input_path = temp_file.name
    
    print("🔴 Recording...")
    success = await orchestrator.audio_manager.record_audio_to_file(input_path, 5)
    
    if success:
        print("🔄 Processing voice input...")
        response_audio = await orchestrator.process_voice_input(input_path)
        
        if response_audio:
            print("🔊 Playing response...")
            await orchestrator.audio_manager.play_audio_from_file(response_audio)
            os.unlink(response_audio)
        else:
            print("❌ Failed to process voice input")
        
        # Clean up
        os.unlink(input_path)
    else:
        print("❌ Failed to record audio")

async def conversation_context_example():
    """Example showing conversation context."""
    print("🔄 Conversation Context Example")
    
    orchestrator = VoiceAIOrchestrator()
    
    if not await orchestrator.validate_services():
        print("❌ Service validation failed")
        return
    
    # First message
    print("📝 First message: Hello, I need help with billing")
    audio1 = await orchestrator.process_text_input("Hello, I need help with billing")
    if audio1:
        await orchestrator.audio_manager.play_audio_from_file(audio1)
        os.unlink(audio1)
    
    # Follow-up message (should maintain context)
    print("📝 Follow-up: What are the different payment methods available?")
    audio2 = await orchestrator.process_text_input("What are the different payment methods available?")
    if audio2:
        await orchestrator.audio_manager.play_audio_from_file(audio2)
        os.unlink(audio2)
    
    # Show conversation history
    history = orchestrator.llm_service.get_conversation_history()
    print(f"💭 Conversation history has {len(history)} messages")

async def device_info_example():
    """Example showing audio device information."""
    print("🔄 Audio Device Information")
    
    orchestrator = VoiceAIOrchestrator()
    
    print("🎧 Input Devices:")
    input_devices = orchestrator.audio_manager.get_input_devices()
    for i, device in enumerate(input_devices, 1):
        print(f"  {i}. {device['name']} (Index: {device['index']})")
    
    print("\n🔊 Output Devices:")
    output_devices = orchestrator.audio_manager.get_output_devices()
    for i, device in enumerate(output_devices, 1):
        print(f"  {i}. {device['name']} (Index: {device['index']})")

async def main():
    """Run all examples."""
    examples = [
        ("1", "Basic Text Processing", basic_text_example),
        ("2", "Streaming Response", streaming_example),
        ("3", "Voice Recording", voice_recording_example),
        ("4", "Conversation Context", conversation_context_example),
        ("5", "Audio Device Info", device_info_example),
    ]
    
    print("🎯 Voice AI Helpdesk Examples")
    print("=" * 40)
    
    for code, name, func in examples:
        print(f"{code}. {name}")
    
    print("0. Run all examples")
    print("=" * 40)
    
    choice = input("Select example (0-5): ").strip()
    
    if choice == "0":
        for _, name, func in examples:
            print(f"\n{'='*20} {name} {'='*20}")
            try:
                await func()
            except Exception as e:
                print(f"❌ Error in {name}: {e}")
    else:
        for code, name, func in examples:
            if choice == code:
                print(f"\n{'='*20} {name} {'='*20}")
                try:
                    await func()
                except Exception as e:
                    print(f"❌ Error: {e}")
                break
        else:
            print("❌ Invalid choice")

if __name__ == "__main__":
    asyncio.run(main())
