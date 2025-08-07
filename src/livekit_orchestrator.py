"""
LiveKit-based Voice AI Orchestrator for Helpdesk System.

This module integrates:
- OpenAI GPT-4o for real-time voice processing (STT + LLM)
- LiveKit as the orchestration layer for real-time communication
- ElevenLabs for high-quality text-to-speech synthesis
- WebRTC VAD for voice activity detection

The goal is to create a human-like voice AI agent for helpdesk support.
"""

import asyncio
import json
import base64
import time
from typing import Optional, Callable, Dict, Any, List
from dataclasses import dataclass
from enum import Enum

import numpy as np
import webrtcvad
from livekit import api, rtc
from livekit.api import LiveKitAPI
from livekit.api.room_service import RoomService
from livekit.rtc import Room, RemoteAudioTrack, LocalAudioTrack, AudioFrame
import openai
from elevenlabs import ElevenLabs, Voice, VoiceSettings
from loguru import logger

from .config import Config
from .audio_manager import AudioManager


class ConversationState(Enum):
    """Conversation states for the voice AI agent."""
    IDLE = "idle"
    LISTENING = "listening"
    PROCESSING = "processing"
    SPEAKING = "speaking"
    ERROR = "error"


@dataclass
class VoiceSession:
    """Voice session data structure."""
    session_id: str
    user_id: str
    room_name: str
    conversation_history: List[Dict[str, Any]]
    state: ConversationState
    start_time: float
    last_activity: float


class LiveKitVoiceOrchestrator:
    """
    Advanced Voice AI Orchestrator using LiveKit for real-time communication.
    
    Features:
    - Real-time bidirectional audio streaming via LiveKit
    - OpenAI GPT-4o for intelligent conversation processing
    - ElevenLabs for natural text-to-speech synthesis
    - WebRTC VAD for accurate voice activity detection
    - Human-like conversation flow with interruption handling
    """
    
    def __init__(self, config: Config):
        """Initialize the LiveKit Voice Orchestrator."""
        self.config = config
        self.audio_manager = AudioManager(config.audio)
        
        # LiveKit components
        self.livekit_api: Optional[LiveKitAPI] = None
        self.room: Optional[Room] = None
        self.room_service: Optional[RoomService] = None
        
        # OpenAI client for GPT-4o
        self.openai_client = openai.AsyncOpenAI(api_key=config.openai.api_key)
        
        # ElevenLabs client for TTS
        self.elevenlabs_client = ElevenLabs(api_key=config.elevenlabs.api_key)
        
        # Voice Activity Detection
        self.vad = webrtcvad.Vad(3)  # Aggressiveness level 3 (most aggressive)
        self.vad_frame_duration = 30  # ms
        self.vad_sample_rate = 16000  # Hz (required by WebRTC VAD)
        
        # Session management
        self.current_session: Optional[VoiceSession] = None
        self.conversation_buffer: List[bytes] = []
        self.is_speaking = False
        self.speech_timeout = 2.0  # seconds of silence before processing
        
        # Callbacks
        self.on_user_speech: Optional[Callable] = None
        self.on_ai_response: Optional[Callable] = None
        self.on_conversation_update: Optional[Callable] = None
        
        logger.info("LiveKit Voice Orchestrator initialized")
    
    async def validate_connection(self) -> bool:
        """Validate LiveKit server connection."""
        try:
            return await self.initialize_livekit()
        except Exception as e:
            logger.error(f"❌ LiveKit connection validation failed: {e}")
            return False
    
    async def initialize_session(self):
        """Initialize LiveKit session."""
        if not self.current_session:
            self.current_session = await self.create_voice_session("user", "automated-voice-chat")
        return self.current_session
    
    async def start_audio_routing(self):
        """Start audio routing for automated pipeline."""
        await self._start_audio_input_processing()
    
    async def process_audio_chunk(self, audio_chunk: bytes):
        """Process audio chunk through LiveKit."""
        # This is a placeholder - implement as needed
        pass
    
    async def get_status(self) -> Dict[str, Any]:
        """Get LiveKit status."""
        return await self.get_session_status()
    
    async def cleanup(self):
        """Clean up LiveKit resources."""
        if self.current_session:
            await self.end_conversation()

    async def initialize_livekit(self) -> bool:
        """Initialize LiveKit API and services."""
        try:
            self.livekit_api = LiveKitAPI(
                url=self.config.livekit.url,
                api_key=self.config.livekit.api_key,
                api_secret=self.config.livekit.api_secret
            )
            
            self.room_service = RoomService(
                url=self.config.livekit.url,
                api_key=self.config.livekit.api_key,
                api_secret=self.config.livekit.api_secret
            )
            
            logger.info("LiveKit services initialized successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to initialize LiveKit: {e}")
            return False
    
    async def create_voice_session(self, user_id: str, room_name: Optional[str] = None) -> VoiceSession:
        """Create a new voice session in a LiveKit room."""
        if not room_name:
            room_name = f"helpdesk-{user_id}-{int(time.time())}"
        
        session = VoiceSession(
            session_id=f"session-{int(time.time())}",
            user_id=user_id,
            room_name=room_name,
            conversation_history=[],
            state=ConversationState.IDLE,
            start_time=time.time(),
            last_activity=time.time()
        )
        
        # Create LiveKit room
        try:
            await self.room_service.create_room(
                api.CreateRoomRequest(
                    name=room_name,
                    empty_timeout=300,  # 5 minutes
                    max_participants=2  # User + AI Agent
                )
            )
            logger.info(f"Created LiveKit room: {room_name}")
            
        except Exception as e:
            logger.warning(f"Room may already exist: {e}")
        
        self.current_session = session
        return session
    
    async def connect_to_room(self, session: VoiceSession) -> bool:
        """Connect to the LiveKit room for the session."""
        try:
            self.room = rtc.Room()
            
            # Set up event handlers
            self.room.on("participant_connected", self._on_participant_connected)
            self.room.on("participant_disconnected", self._on_participant_disconnected)
            self.room.on("track_subscribed", self._on_track_subscribed)
            self.room.on("track_unsubscribed", self._on_track_unsubscribed)
            
            # Generate access token for the AI agent
            token = api.AccessToken(
                api_key=self.config.livekit.api_key,
                api_secret=self.config.livekit.api_secret
            )
            token.with_identity("ai-agent")
            token.with_name("Helpdesk AI Assistant")
            token.with_grants(api.VideoGrants(room_join=True, room=session.room_name))
            
            # Connect to room
            await self.room.connect(
                url=self.config.livekit.url,
                token=token.to_jwt()
            )
            
            logger.info(f"Connected to LiveKit room: {session.room_name}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to connect to room: {e}")
            return False
    
    async def start_voice_conversation(self, user_id: str) -> bool:
        """Start a real-time voice conversation session."""
        try:
            # Initialize LiveKit if not already done
            if not self.livekit_api:
                if not await self.initialize_livekit():
                    return False
            
            # Create session and connect to room
            session = await self.create_voice_session(user_id)
            if not await self.connect_to_room(session):
                return False
            
            # Start audio processing tasks
            await asyncio.gather(
                self._start_audio_input_processing(),
                self._start_conversation_management(),
                return_exceptions=True
            )
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to start voice conversation: {e}")
            return False
    
    async def _start_audio_input_processing(self):
        """Process incoming audio for voice activity detection."""
        logger.info("Starting audio input processing with VAD")
        
        silence_start = None
        audio_buffer = []
        
        try:
            async for audio_chunk in self.audio_manager.record_audio_stream():
                if not self.current_session:
                    break
                
                # Convert audio to format required by VAD (16kHz, 16-bit)
                audio_data = self._prepare_audio_for_vad(audio_chunk)
                
                # Process in VAD-compatible frame sizes (10, 20, or 30ms)
                frame_size = int(self.vad_sample_rate * self.vad_frame_duration / 1000)
                
                for i in range(0, len(audio_data), frame_size):
                    frame = audio_data[i:i + frame_size]
                    if len(frame) == frame_size:
                        # Check voice activity
                        is_speech = self.vad.is_speech(frame.tobytes(), self.vad_sample_rate)
                        
                        if is_speech:
                            if self.current_session.state == ConversationState.IDLE:
                                self.current_session.state = ConversationState.LISTENING
                                logger.info("🎙️ Voice detected - listening...")
                                if self.on_user_speech:
                                    await self.on_user_speech("started")
                            
                            # Add to conversation buffer
                            audio_buffer.extend(frame)
                            silence_start = None
                            
                        else:
                            # Handle silence
                            if self.current_session.state == ConversationState.LISTENING:
                                if silence_start is None:
                                    silence_start = time.time()
                                elif time.time() - silence_start > self.speech_timeout:
                                    # Process the accumulated speech
                                    if audio_buffer:
                                        await self._process_user_speech(audio_buffer)
                                        audio_buffer = []
                                    silence_start = None
                        
                        # Update activity timestamp
                        self.current_session.last_activity = time.time()
                
        except Exception as e:
            logger.error(f"Error in audio input processing: {e}")
    
    def _prepare_audio_for_vad(self, audio_chunk: bytes) -> np.ndarray:
        """Convert audio chunk to format required by WebRTC VAD."""
        # Convert bytes to numpy array (assuming 16-bit PCM)
        audio_array = np.frombuffer(audio_chunk, dtype=np.int16)
        
        # Resample to 16kHz if needed (VAD requirement)
        if self.config.audio.sample_rate != self.vad_sample_rate:
            # Simple resampling (for production, use librosa.resample)
            ratio = self.vad_sample_rate / self.config.audio.sample_rate
            new_length = int(len(audio_array) * ratio)
            audio_array = np.interp(
                np.linspace(0, len(audio_array), new_length),
                np.arange(len(audio_array)),
                audio_array
            ).astype(np.int16)
        
        return audio_array
    
    async def _process_user_speech(self, audio_buffer: List[np.ndarray]):
        """Process user speech using OpenAI GPT-4o real-time voice API."""
        logger.info("🔄 Processing user speech with OpenAI GPT-4o...")
        logger.debug(f"📊 Audio buffer info: {len(audio_buffer)} chunks")
        
        if not self.current_session:
            logger.warning("⚠️ No current session available")
            return
        
        self.current_session.state = ConversationState.PROCESSING
        
        try:
            # Convert audio buffer to bytes - handle empty or malformed arrays
            if not audio_buffer or len(audio_buffer) == 0:
                logger.warning("⚠️ Empty audio buffer received")
                return
            
            # Filter out empty arrays and ensure consistent dimensions
            valid_audio_chunks = []
            for chunk in audio_buffer:
                if isinstance(chunk, np.ndarray) and chunk.size > 0:
                    # Flatten to 1D if needed
                    chunk_flat = chunk.flatten()
                    if len(chunk_flat) > 0:
                        valid_audio_chunks.append(chunk_flat)
            
            if not valid_audio_chunks:
                logger.warning("⚠️ No valid audio chunks found")
                return
            
            # Concatenate valid chunks
            audio_data = np.concatenate(valid_audio_chunks).tobytes()
            
            if len(audio_data) == 0:
                logger.warning("⚠️ Empty audio data after processing")
                return
            
            # Use OpenAI's real-time voice API (GPT-4o)
            response = await self.openai_client.audio.transcriptions.create(
                model="whisper-1",  # Will be updated to GPT-4o voice when available
                file=("audio.wav", audio_data),
                response_format="text"
            )
            
            user_text = response.strip()
            logger.info(f"👤 User said: {user_text}")
            
            if user_text:
                # Add to conversation history
                self.current_session.conversation_history.append({
                    "role": "user",
                    "content": user_text,
                    "timestamp": time.time()
                })
                
                # Generate AI response
                await self._generate_ai_response(user_text)
            
        except Exception as e:
            logger.error(f"Error processing user speech: {e}")
            self.current_session.state = ConversationState.ERROR
    
    async def _generate_ai_response(self, user_input: str):
        """Generate AI response using OpenAI GPT-4o and convert to speech."""
        logger.info("🤖 Generating AI response...")
        
        try:
            # Prepare conversation context
            messages = [
                {
                    "role": "system",
                    "content": """You are a professional and empathetic helpdesk AI assistant. 
                    Respond naturally and conversationally, as if you're a human customer service representative.
                    Keep responses concise but helpful. Ask clarifying questions when needed.
                    Express empathy and understanding for user issues."""
                }
            ]
            
            # Add conversation history
            for msg in self.current_session.conversation_history[-10:]:  # Last 10 messages
                messages.append({
                    "role": msg["role"],
                    "content": msg["content"]
                })
            
            # Generate response with GPT-4o
            response = await self.openai_client.chat.completions.create(
                model="gpt-4o",
                messages=messages,
                max_tokens=150,
                temperature=0.7,
                stream=False
            )
            
            ai_text = response.choices[0].message.content
            logger.info(f"🤖 AI response: {ai_text}")
            
            # Add to conversation history
            self.current_session.conversation_history.append({
                "role": "assistant",
                "content": ai_text,
                "timestamp": time.time()
            })
            
            # Convert to speech using ElevenLabs
            await self._convert_to_speech_and_play(ai_text)
            
        except Exception as e:
            logger.error(f"Error generating AI response: {e}")
            self.current_session.state = ConversationState.ERROR
    
    async def _convert_to_speech_and_play(self, text: str):
        """Convert text to speech using ElevenLabs and play through LiveKit."""
        logger.info("🔊 Converting to speech with ElevenLabs...")
        
        try:
            self.current_session.state = ConversationState.SPEAKING
            self.is_speaking = True
            
            # Generate speech with ElevenLabs
            audio = self.elevenlabs_client.generate(
                text=text,
                voice=Voice(
                    voice_id=self.config.elevenlabs.voice_id,
                    settings=VoiceSettings(
                        stability=0.75,
                        similarity_boost=0.85,
                        style=0.4,
                        use_speaker_boost=True
                    )
                ),
                model="eleven_multilingual_v2"
            )
            
            # Play through LiveKit room (publish audio track)
            if self.room:
                # Create audio track from ElevenLabs output
                audio_track = LocalAudioTrack.create_audio_track("ai-response")
                await self.room.local_participant.publish_track(audio_track)
                
                # Send audio data
                # Note: This is a simplified version - actual implementation would
                # need proper audio frame conversion and streaming
                
            # Also play locally for immediate feedback
            success = self.audio_manager.play_audio_data(audio)
            
            if success:
                logger.info("✅ AI response played successfully")
            
            # Reset state
            self.current_session.state = ConversationState.IDLE
            self.is_speaking = False
            
            if self.on_ai_response:
                await self.on_ai_response(text)
                
        except Exception as e:
            logger.error(f"Error in text-to-speech conversion: {e}")
            self.current_session.state = ConversationState.ERROR
            self.is_speaking = False
    
    async def _start_conversation_management(self):
        """Manage conversation state and handle interruptions."""
        logger.info("Starting conversation management")
        
        while self.current_session:
            try:
                # Handle conversation timeouts
                if (time.time() - self.current_session.last_activity) > 300:  # 5 minutes
                    logger.info("Session timeout - ending conversation")
                    await self.end_conversation()
                    break
                
                # Handle interruptions (user speaking while AI is speaking)
                if (self.is_speaking and 
                    self.current_session.state == ConversationState.LISTENING):
                    logger.info("User interrupted AI - stopping current speech")
                    # Stop current TTS and prepare for new input
                    self.is_speaking = False
                    self.current_session.state = ConversationState.LISTENING
                
                # Update conversation status
                if self.on_conversation_update:
                    await self.on_conversation_update({
                        "session_id": self.current_session.session_id,
                        "state": self.current_session.state.value,
                        "history_length": len(self.current_session.conversation_history),
                        "duration": time.time() - self.current_session.start_time
                    })
                
                await asyncio.sleep(0.1)  # Check every 100ms
                
            except Exception as e:
                logger.error(f"Error in conversation management: {e}")
                break
    
    async def end_conversation(self):
        """End the current conversation session."""
        if self.current_session:
            logger.info(f"Ending conversation session: {self.current_session.session_id}")
            
            # Disconnect from LiveKit room
            if self.room:
                await self.room.disconnect()
                self.room = None
            
            # Clean up session
            session_summary = {
                "session_id": self.current_session.session_id,
                "duration": time.time() - self.current_session.start_time,
                "message_count": len(self.current_session.conversation_history),
                "end_time": time.time()
            }
            
            logger.info(f"Session summary: {session_summary}")
            self.current_session = None
    
    # Event handlers for LiveKit
    def _on_participant_connected(self, participant):
        logger.info(f"Participant connected: {participant.identity}")
    
    def _on_participant_disconnected(self, participant):
        logger.info(f"Participant disconnected: {participant.identity}")
    
    def _on_track_subscribed(self, track, publication, participant):
        logger.info(f"Track subscribed: {track.kind} from {participant.identity}")
        if isinstance(track, RemoteAudioTrack):
            # Handle incoming audio from user
            pass
    
    def _on_track_unsubscribed(self, track, publication, participant):
        logger.info(f"Track unsubscribed: {track.kind} from {participant.identity}")
    
    async def get_session_status(self) -> Dict[str, Any]:
        """Get current session status."""
        if not self.current_session:
            return {"status": "no_active_session"}
        
        return {
            "status": "active",
            "session_id": self.current_session.session_id,
            "state": self.current_session.state.value,
            "duration": time.time() - self.current_session.start_time,
            "message_count": len(self.current_session.conversation_history),
            "room_name": self.current_session.room_name
        }
