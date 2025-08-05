"""
ElevenLabs Conversational AI Agent integration.
This replaces the separate STT, LLM, TTS approach with ElevenLabs' unified orchestrator.
"""
import asyncio
import json
import base64
import websockets
import httpx
from typing import Optional, Callable, Dict, Any, AsyncIterator
from loguru import logger
from .config import AppConfig, ElevenLabsConfig, OpenAIConfig

class ElevenLabsAgent:
    """ElevenLabs Conversational AI Agent for complete speech-to-speech interaction."""
    
    def __init__(self, config: AppConfig):
        """Initialize the ElevenLabs Conversational AI agent."""
        self.config = config
        self.base_url = config.elevenlabs.base_url + "/v1"
        self.agent_id: Optional[str] = None
        self.websocket: Optional[websockets.WebSocketServerProtocol] = None
        self.conversation_id: Optional[str] = None
        self.is_connected = False
        
        # Audio response queue for streaming
        self.audio_queue = asyncio.Queue()
        self.response_handlers: Dict[str, Callable] = {}
        
        # VAD (Voice Activity Detection) tracking
        self.current_vad_score: float = 0.0
        self.vad_threshold: float = 0.5  # Configurable VAD threshold
        self.is_user_speaking: bool = False
        self.vad_history: list = []  # Track VAD scores over time
        
        # Event callbacks
        self.on_user_transcript: Optional[Callable] = None
        self.on_agent_response: Optional[Callable] = None
        self.on_audio_response: Optional[Callable] = None
        self.on_vad_change: Optional[Callable] = None  # New VAD callback
        self.on_speaking_start: Optional[Callable] = None
        self.on_speaking_end: Optional[Callable] = None
        
        logger.info("ElevenLabs Conversational AI agent initialized with VAD support")
    
    async def create_agent(self) -> str:
        """Create a new conversational AI agent and return its ID"""
        try:
            logger.info("Creating ElevenLabs conversational AI agent...")
            
            # Agent configuration - simplified structure matching API docs
            agent_config = {
                "conversation_config": {
                    "agent": {
                        "prompt": {
                            "prompt": self.config.helpdesk_system_prompt
                        },
                        "first_message": "Hello! I'm your AI helpdesk assistant. How can I help you today?",
                        "language": "en"
                    },
                    "tts": {
                        "voice_id": self.config.elevenlabs.voice_id
                    },
                    "conversation": {
                        "turn_detection": {
                            "type": "server_vad",
                            "threshold": 0.5
                        }
                    }
                }
            }
            
            headers = {
                "xi-api-key": self.config.elevenlabs.api_key,
                "Content-Type": "application/json"
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/convai/agents/create",  # Fixed endpoint
                    json=agent_config,
                    headers=headers,
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    data = response.json()
                    agent_id = data.get("agent_id")
                    self.agent_id = agent_id  # Store the agent ID
                    logger.success(f"Agent created successfully with ID: {agent_id}")
                    return agent_id
                else:
                    error_msg = f"Failed to create agent: {response.status_code} - {response.text}"
                    logger.error(error_msg)
                    raise Exception(error_msg)
                    
        except Exception as e:
            logger.error(f"Error creating agent: {str(e)}")
            raise
    
    async def connect_to_agent(self, agent_id: Optional[str] = None) -> bool:
        """
        Connect to the conversational AI agent via WebSocket.
        
        Args:
            agent_id: Agent ID to connect to (uses self.agent_id if not provided)
            
        Returns:
            True if connected successfully, False otherwise
        """
        try:
            target_agent_id = agent_id or self.agent_id
            if not target_agent_id:
                logger.error("No agent ID provided")
                return False
            
            # WebSocket URL with API key as query parameter
            ws_url = f"wss://api.elevenlabs.io/v1/convai/conversation?agent_id={target_agent_id}"
            
            # Connect to WebSocket with headers
            headers = {"xi-api-key": self.config.elevenlabs.api_key}
            self.websocket = await websockets.connect(
                ws_url,
                additional_headers=headers
            )
            
            # Send conversation initiation with OpenAI configuration
            initiation_data = {
                "type": "conversation_initiation_client_data",
                "conversation_config_override": {
                    "agent": {
                        "language": "en",
                        "llm": {
                            "model": self.config.openai.model,
                            "temperature": self.config.openai.temperature,
                            "api_key": self.config.openai.api_key,
                            "max_tokens": self.config.openai.max_tokens
                        }
                    }
                }
            }
            
            await self.websocket.send(json.dumps(initiation_data))
            
            # Wait for initiation response
            response = await self.websocket.recv()
            response_data = json.loads(response)
            
            if response_data.get("type") == "conversation_initiation_metadata":
                self.conversation_id = response_data["conversation_initiation_metadata_event"]["conversation_id"]
                self.is_connected = True
                logger.info(f"Connected to agent, conversation ID: {self.conversation_id}")
                return True
            else:
                logger.error(f"Unexpected initiation response: {response_data}")
                return False
                
        except Exception as e:
            logger.error(f"Error connecting to agent: {e}")
            return False
    
    async def send_audio_chunk(self, audio_chunk: bytes) -> None:
        """Send audio chunk to ElevenLabs for VAD processing."""
        try:
            if self.websocket and not self.websocket.closed:
                # Send audio chunk as binary data
                await self.websocket.send(audio_chunk)
        except Exception as e:
            logger.error(f"Error sending audio chunk: {e}")
    
    async def send_user_message(self, message: str) -> None:
        """
        Send a text message to the agent.
        
        Args:
            message: The text message to send
        
        Returns:
            True if sent successfully, False otherwise
        """
        try:
            if not self.websocket or not self.is_connected:
                logger.error("Not connected to agent")
                return False
            
            msg = {
                "type": "user_message",
                "text": message
            }
            
            await self.websocket.send(json.dumps(msg))
            logger.info(f"Sent text message: {message}")
            return True
            
        except Exception as e:
            logger.error(f"Error sending user message: {e}")
            return False
    
    async def send_audio_chunk(self, audio_chunk: bytes) -> None:
        """Send audio chunk to ElevenLabs for VAD processing."""
        try:
            if self.websocket and self.is_connected:
                # Encode audio chunk as base64 and send as JSON message
                import base64
                audio_base64 = base64.b64encode(audio_chunk).decode('utf-8')
                
                message = {
                    "user_audio_chunk": audio_base64
                }
                
                await self.websocket.send(json.dumps(message))
        except Exception as e:
            logger.error(f"Error sending audio chunk: {e}")
    
    async def send_text_message(self, text: str) -> bool:
        """
        Send text message to the agent.
        
        Args:
            text: Text message to send
            
        Returns:
            True if sent successfully, False otherwise
        """
        try:
            if not self.websocket or not self.is_connected:
                logger.error("Not connected to agent")
                return False
            
            message = {
                "type": "user_message",
                "text": text
            }
            
            await self.websocket.send(json.dumps(message))
            return True
            
        except Exception as e:
            logger.error(f"Error sending text message: {e}")
            return False
    
    async def listen_for_responses(self) -> AsyncIterator[Dict[str, Any]]:
        """
        Listen for responses from the agent.
        
        Yields:
            Response messages from the agent
        """
        try:
            if not self.websocket or not self.is_connected:
                logger.error("Not connected to agent")
                return
            
            while self.is_connected:
                try:
                    response = await asyncio.wait_for(self.websocket.recv(), timeout=1.0)
                    response_data = json.loads(response)
                    
                    # Handle different response types
                    response_type = response_data.get("type")
                    
                    if response_type == "user_transcript":
                        transcript = response_data["user_transcription_event"]["user_transcript"]
                        logger.info(f"User transcript: {transcript}")
                        if self.on_user_transcript:
                            self.on_user_transcript(transcript)
                    
                    elif response_type == "agent_response":
                        agent_text = response_data["agent_response_event"]["agent_response"]
                        logger.info(f"Agent response: {agent_text}")
                        if self.on_agent_response:
                            self.on_agent_response(agent_text)
                    
                    elif response_type == "audio":
                        audio_base64 = response_data["audio_event"]["audio_base_64"]
                        audio_data = base64.b64decode(audio_base64)
                        logger.info("Received audio response")
                        if self.on_audio_response:
                            self.on_audio_response(audio_data)
                    
                    elif response_type == "vad_score":
                        # Handle VAD (Voice Activity Detection) events
                        vad_score = response_data["vad_score_event"]["vad_score"]
                        await self._handle_vad_score(vad_score)
                    
                    elif response_type == "ping":
                        # Respond to ping
                        pong_message = {
                            "type": "pong",
                            "event_id": response_data["ping_event"]["event_id"]
                        }
                        await self.websocket.send(json.dumps(pong_message))
                    
                    yield response_data
                    
                except asyncio.TimeoutError:
                    # Continue listening
                    continue
                except websockets.exceptions.ConnectionClosed:
                    logger.info("WebSocket connection closed")
                    self.is_connected = False
                    break
                    
        except Exception as e:
            logger.error(f"Error listening for responses: {e}")
            self.is_connected = False
    
    async def _handle_vad_score(self, vad_score: float):
        """
        Handle VAD (Voice Activity Detection) score updates.
        
        Args:
            vad_score: VAD confidence score (0.0 to 1.0)
        """
        self.current_vad_score = vad_score
        
        # Add to history (keep last 10 scores)
        self.vad_history.append(vad_score)
        if len(self.vad_history) > 10:
            self.vad_history.pop(0)
        
        # Determine if user is speaking based on threshold
        was_speaking = self.is_user_speaking
        self.is_user_speaking = vad_score > self.vad_threshold
        
        # Log significant VAD changes
        if vad_score > 0.8:
            logger.debug(f"🎤 High voice activity detected: {vad_score:.2f}")
        elif vad_score < 0.2:
            logger.debug(f"🔇 Low voice activity: {vad_score:.2f}")
        
        # Trigger callbacks for speaking state changes
        if not was_speaking and self.is_user_speaking:
            logger.info("🗣️  User started speaking")
            if self.on_speaking_start:
                self.on_speaking_start(vad_score)
        elif was_speaking and not self.is_user_speaking:
            logger.info("🤐 User stopped speaking")
            if self.on_speaking_end:
                self.on_speaking_end(vad_score)
        
        # General VAD change callback
        if self.on_vad_change:
            self.on_vad_change(vad_score, self.is_user_speaking)
    
    def set_vad_threshold(self, threshold: float):
        """
        Set the VAD threshold for determining when user is speaking.
        
        Args:
            threshold: VAD threshold (0.0 to 1.0, default 0.5)
        """
        if 0.0 <= threshold <= 1.0:
            self.vad_threshold = threshold
            logger.info(f"VAD threshold set to {threshold}")
        else:
            logger.warning("VAD threshold must be between 0.0 and 1.0")
    
    def get_vad_status(self) -> Dict[str, Any]:
        """
        Get current VAD status information.
        
        Returns:
            Dictionary containing VAD status
        """
        return {
            "current_score": self.current_vad_score,
            "is_speaking": self.is_user_speaking,
            "threshold": self.vad_threshold,
            "average_score": sum(self.vad_history) / len(self.vad_history) if self.vad_history else 0.0,
            "history": self.vad_history.copy()
        }
    
    async def disconnect(self):
        """Disconnect from the agent."""
        try:
            if self.websocket:
                await self.websocket.close()
                self.websocket = None
            
            self.is_connected = False
            self.conversation_id = None
            logger.info("Disconnected from agent")
            
        except Exception as e:
            logger.error(f"Error disconnecting from agent: {e}")
    
    async def stream_audio_conversation(self, audio_stream: AsyncIterator[bytes]) -> AsyncIterator[bytes]:
        """
        Stream audio conversation with the agent.
        
        Args:
            audio_stream: Stream of audio chunks from user
            
        Yields:
            Audio response chunks from agent
        """
        try:
            if not self.is_connected:
                logger.error("Not connected to agent")
                return
            
            # Start listening for responses in background
            response_task = asyncio.create_task(self._collect_audio_responses())
            
            # Send audio chunks
            async for audio_chunk in audio_stream:
                await self.send_audio_chunk(audio_chunk)
            
            # Wait for and yield audio responses
            async for audio_response in response_task:
                yield audio_response
                
        except Exception as e:
            logger.error(f"Error in audio streaming: {e}")
    
    async def _collect_audio_responses(self) -> AsyncIterator[bytes]:
        """Collect audio responses from the agent."""
        async for response in self.listen_for_responses():
            if response.get("type") == "audio":
                audio_base64 = response["audio_event"]["audio_base_64"]
                audio_data = base64.b64decode(audio_base64)
                yield audio_data
    
    async def disconnect(self):
        """Disconnect from the agent."""
        try:
            self.is_connected = False
            if self.websocket:
                await self.websocket.close()
                self.websocket = None
            logger.info("Disconnected from agent")
        except Exception as e:
            logger.error(f"Error disconnecting: {e}")
    
    def set_callbacks(self, 
                     on_user_transcript: Optional[Callable[[str], None]] = None,
                     on_agent_response: Optional[Callable[[str], None]] = None,
                     on_audio_response: Optional[Callable[[bytes], None]] = None):
        """Set callback functions for different events."""
        self.on_user_transcript = on_user_transcript
        self.on_agent_response = on_agent_response
        self.on_audio_response = on_audio_response
    
    async def get_available_agents(self) -> list:
        """Get list of available agents."""
        try:
            import httpx
            
            headers = {
                "xi-api-key": self.config.elevenlabs.api_key
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.config.elevenlabs.base_url}/v1/convai/agents",
                    headers=headers
                )
                
                if response.status_code == 200:
                    return response.json().get("agents", [])
                else:
                    logger.error(f"Failed to get agents: {response.status_code}")
                    return []
                    
        except Exception as e:
            logger.error(f"Error getting agents: {e}")
            return []
