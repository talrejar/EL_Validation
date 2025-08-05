"""
Main orchestrator for the Voice AI Helpdesk system.
This module coordinates the ElevenLabs Conversational AI agent for complete speech-to-speech interaction.
"""
import asyncio
import os
import tempfile
from typing import Optional, AsyncIterator, Dict, Any
from loguru import logger
from src.config import load_config, AppConfig
from src.conversational_agent import ElevenLabsAgent
from src.audio_manager import AudioManager

class VoiceAIOrchestrator:
    """Main orchestrator for voice AI helpdesk conversations using ElevenLabs Conversational AI."""
    
    def __init__(self, config: Optional[AppConfig] = None):
        """Initialize the orchestrator with ElevenLabs agent."""
        self.config = config or load_config()
        
        # Initialize services
        self.agent = ElevenLabsAgent(self.config)
        self.audio_manager = AudioManager(self.config.audio)
        
        # Conversation state
        self.is_listening = False
        self.is_speaking = False
        self.conversation_active = False
        
        # VAD state tracking
        self.user_speaking_detected = False
        self.silence_start_time: Optional[float] = None
        
        # Set up VAD callbacks
        self._setup_vad_callbacks()
        
        logger.info("Voice AI Orchestrator initialized with ElevenLabs Conversational AI and VAD support")
    
    def _setup_vad_callbacks(self):
        """Set up VAD event callbacks for the agent."""
        self.agent.on_vad_change = self._on_vad_change
        self.agent.on_speaking_start = self._on_speaking_start
        self.agent.on_speaking_end = self._on_speaking_end
    
    def _on_vad_change(self, vad_score: float, is_speaking: bool):
        """Handle VAD score changes."""
        # This could be used for real-time VAD monitoring
        pass
    
    def _on_speaking_start(self, vad_score: float):
        """Handle when user starts speaking."""
        self.user_speaking_detected = True
        self.silence_start_time = None
        logger.info(f"🗣️  User speaking detected (VAD: {vad_score:.2f})")
    
    def _on_speaking_end(self, vad_score: float):
        """Handle when user stops speaking."""
        self.user_speaking_detected = False
        import time
        self.silence_start_time = time.time()
        logger.info(f"🤐 User stopped speaking (VAD: {vad_score:.2f})")
    
    async def validate_services(self) -> bool:
        """
        Validate that the ElevenLabs agent can be created and connected.
        
        Returns:
            True if services are valid, False otherwise
        """
        try:
            logger.info("Validating ElevenLabs Conversational AI service...")
            
            # Try to create a test agent
            agent_id = await self.agent.create_agent()
            if agent_id:
                logger.info("✅ ElevenLabs Conversational AI validated successfully")
                return True
            else:
                logger.error("❌ Failed to validate ElevenLabs Conversational AI")
                return False
                
        except Exception as e:
            logger.error(f"Error validating services: {e}")
            return False
    
    async def start_conversation_session(self) -> bool:
        """
        Start a new conversation session with the ElevenLabs agent.
        
        Returns:
            True if session started successfully, False otherwise
        """
        try:
            logger.info("Starting conversation session...")
            
            # Create agent if not already created
            if not self.agent.agent_id:
                agent_id = await self.agent.create_agent()
                if not agent_id:
                    logger.error("Failed to create agent")
                    return False
            
            # Connect to agent
            success = await self.agent.connect_to_agent()
            if not success:
                logger.error("Failed to connect to agent")
                return False
            
            self.conversation_active = True
            logger.info("Conversation session started successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error starting conversation session: {e}")
            return False
    
    async def process_text_input(self, text: str) -> bool:
        """
        Process text input through the ElevenLabs agent.
        
        Args:
            text: Input text to process
            
        Returns:
            True if processed successfully, False otherwise
        """
        try:
            if not self.conversation_active:
                logger.error("No active conversation session")
                return False
            
            logger.info(f"Processing text input: {text}")
            
            # Send text to agent
            success = await self.agent.send_text_message(text)
            if not success:
                logger.error("Failed to send text message")
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"Error processing text input: {e}")
            return False
    
    async def start_voice_conversation(self, duration_seconds: int = 5) -> None:
        """
        Start an interactive voice conversation with automatic VAD-based processing.
        This method uses VAD events to automatically detect speech and process responses.
        """
        try:
            logger.info("Starting automatic voice conversation with VAD...")
            
            # Start conversation session
            if not await self.start_conversation_session():
                logger.error("Failed to start conversation session")
                return
            
            # Set up enhanced VAD-based callbacks
            self._setup_conversation_callbacks()
            
            print("🎤 Listening... Start speaking and the system will automatically process your input!")
            print("🤖 The AI will respond when you finish speaking")
            print("⏹️  Press Ctrl+C to stop the conversation")
            
            # Start continuous listening with VAD-based processing
            await self._continuous_vad_conversation()
            
        except KeyboardInterrupt:
            print("\n🛑 Voice conversation stopped by user")
        except Exception as e:
            logger.error(f"Error in voice conversation: {e}")
            print(f"❌ Error: {e}")
        finally:
            await self.stop_conversation()

    async def _continuous_vad_conversation(self):
        """
        Continuous conversation loop using VAD events for automatic speech processing.
        """
        # Start response listener
        response_task = asyncio.create_task(self._listen_for_agent_responses())
        
        try:
            # Keep the conversation active and let VAD handle speech detection
            while self.conversation_active:
                await asyncio.sleep(0.1)  # Small sleep to prevent busy waiting
                
        except Exception as e:
            logger.error(f"Error in continuous VAD conversation: {e}")
        finally:
            response_task.cancel()

    def _setup_conversation_callbacks(self):
        """Set up VAD and conversation callbacks for automatic processing."""
        
        def on_user_transcript(transcript: str):
            print(f"\n👤 You said: {transcript}")
        
        def on_agent_response(response: str):
            print(f"🤖 Assistant: {response}")
        
        def on_audio_response(audio_data: bytes):
            # Play the audio response automatically
            try:
                self.audio_manager.play_audio_data(audio_data)
            except Exception as e:
                logger.error(f"Error playing audio response: {e}")
        
        def on_speaking_start(vad_score: float):
            print(f"\n🎙️  Listening... (VAD: {vad_score:.2f})")
        
        def on_speaking_end(vad_score: float):
            print(f"🔄 Processing your input... (VAD: {vad_score:.2f})")
        
        # Set up all callbacks
        self.agent.on_user_transcript = on_user_transcript
        self.agent.on_agent_response = on_agent_response
        self.agent.on_audio_response = on_audio_response
        self.agent.on_speaking_start = on_speaking_start
        self.agent.on_speaking_end = on_speaking_end

    async def _listen_for_agent_responses(self):
        """Listen for agent responses during conversation."""
        try:
            async for response in self.agent.listen_for_responses():
                if not self.conversation_active:
                    break
        except Exception as e:
            logger.error(f"Error listening for responses: {e}")
            
            # Start listening for responses
            response_task = asyncio.create_task(self._listen_for_agent_responses())
            
            print("🎙️  Voice AI Helpdesk is ready!")
            print("Press Enter to start speaking, 'q' to quit")
            
            while self.conversation_active:
                # Wait for user input
                user_input = input("\nPress Enter to speak (or 'q' to quit): ").strip()
                
                if user_input.lower() == 'q':
                    break
                
                # Record and stream audio
                print(f"🔴 Recording for {duration_seconds} seconds...")
                
                # Create temporary file for recording
                with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_file:
                    input_audio_path = temp_file.name
                
                # Record audio
                success = await self.audio_manager.record_audio_to_file(
                    input_audio_path, 
                    duration_seconds
                )
                
                if not success:
                    print("❌ Failed to record audio")
                    continue
                
                print("🔄 Processing your request...")
                
                # Read and send audio to agent
                with open(input_audio_path, 'rb') as f:
                    audio_data = f.read()
                
                await self.agent.send_audio_chunk(audio_data)
                
                # Wait for audio response and play it
                await asyncio.sleep(2)  # Give time for response
                
                if collected_audio:
                    print("🔊 Playing response...")
                    combined_audio = b''.join(collected_audio)
                    await self.audio_manager.play_audio_from_bytes(combined_audio)
                    collected_audio.clear()
                
                # Clean up
                try:
                    os.unlink(input_audio_path)
                except:
                    pass
            
            print("👋 Conversation ended")
            response_task.cancel()
            
        except Exception as e:
            logger.error(f"Error in voice conversation: {e}")
        finally:
            await self.stop_conversation()
    
    async def _listen_for_agent_responses(self):
        """Listen for responses from the agent in the background."""
        try:
            async for response in self.agent.listen_for_responses():
                # Responses are handled by callbacks
                pass
        except Exception as e:
            logger.error(f"Error listening for agent responses: {e}")
    
    async def get_streaming_text_response(self, text: str) -> AsyncIterator[str]:
        """
        Get streaming text response from the agent.
        
        Args:
            text: Input text
            
        Yields:
            Text response chunks
        """
        try:
            if not self.conversation_active:
                await self.start_conversation_session()
            
            # Send text message
            await self.agent.send_text_message(text)
            
            # Listen for agent responses
            async for response in self.agent.listen_for_responses():
                if response.get("type") == "agent_response":
                    yield response["agent_response_event"]["agent_response"]
                    break
                    
        except Exception as e:
            logger.error(f"Error in streaming text response: {e}")
    
    async def get_streaming_audio_response(self, audio_stream: AsyncIterator[bytes]) -> AsyncIterator[bytes]:
        """
        Get streaming audio response from the agent.
        
        Args:
            audio_stream: Input audio stream
            
        Yields:
            Audio response chunks
        """
        try:
            if not self.conversation_active:
                await self.start_conversation_session()
            
            # Stream audio to agent and get responses
            async for audio_response in self.agent.stream_audio_conversation(audio_stream):
                yield audio_response
                
        except Exception as e:
            logger.error(f"Error in streaming audio response: {e}")
    
    async def stop_conversation(self):
        """Stop the current conversation session."""
        try:
            self.conversation_active = False
            await self.agent.disconnect()
            logger.info("Conversation session stopped")
        except Exception as e:
            logger.error(f"Error stopping conversation: {e}")
    
    def get_vad_status(self) -> Dict[str, Any]:
        """
        Get current VAD status from the agent.
        
        Returns:
            Dictionary containing VAD status information
        """
        agent_vad = self.agent.get_vad_status()
        return {
            **agent_vad,
            "user_speaking_detected": self.user_speaking_detected,
            "orchestrator_listening": self.is_listening
        }
    
    def set_vad_threshold(self, threshold: float):
        """
        Set the VAD threshold for voice activity detection.
        
        Args:
            threshold: VAD threshold (0.0 to 1.0)
        """
        self.agent.set_vad_threshold(threshold)
        logger.info(f"VAD threshold updated to {threshold}")
    
    def is_user_currently_speaking(self) -> bool:
        """
        Check if user is currently speaking based on VAD.
        
        Returns:
            True if user is speaking, False otherwise
        """
        return self.agent.is_user_speaking
    
    async def get_available_agents(self) -> list:
        """Get list of available agents."""
        return await self.agent.get_available_agents()
    
    # Legacy methods for backward compatibility
    async def process_voice_input(self, audio_file_path: str) -> Optional[str]:
        """Legacy method - processes voice input and returns audio response path."""
        logger.warning("process_voice_input is deprecated. Use start_voice_conversation instead.")
        return None
    
    def clear_conversation_history(self):
        """Legacy method - ElevenLabs agent handles conversation context internally."""
        logger.info("Conversation history is managed by ElevenLabs agent")
