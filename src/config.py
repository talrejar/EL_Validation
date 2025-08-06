"""
Configuration management for the Voice AI Helpdesk System.
Enhanced for LiveKit + OpenAI 4o + ElevenLabs integration.
"""
import os
from typing import Optional
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class OpenAIConfig(BaseModel):
    """OpenAI API configuration - Enhanced for GPT-4o voice capabilities."""
    api_key: str = Field(default_factory=lambda: os.getenv("OPENAI_API_KEY", ""))
    model: str = Field(default="gpt-4o")  # GPT-4o for real-time voice
    temperature: float = Field(default=0.7)
    max_tokens: int = Field(default=150)
    
    # Real-time voice specific settings
    voice_mode: str = Field(default="alloy")  # OpenAI voice options: alloy, echo, fable, onyx, nova, shimmer
    response_format: str = Field(default="audio")
    speed: float = Field(default=1.0)


class ElevenLabsConfig(BaseModel):
    """ElevenLabs API configuration - Enhanced for premium TTS."""
    api_key: str = Field(default_factory=lambda: os.getenv("ELEVENLABS_API_KEY", ""))
    voice_id: str = Field(default="21m00Tcm4TlvDq8ikWAM")  # Default voice ID
    model_id: str = Field(default="eleven_multilingual_v2")
    
    # Voice quality settings
    stability: float = Field(default=0.75)
    similarity_boost: float = Field(default=0.85)
    style: float = Field(default=0.4)
    use_speaker_boost: bool = Field(default=True)
    
    # Streaming settings
    optimize_streaming_latency: int = Field(default=1)
    output_format: str = Field(default="mp3_44100_128")


class LiveKitConfig(BaseModel):
    """LiveKit server configuration for real-time communication."""
    url: str = Field(default_factory=lambda: os.getenv("LIVEKIT_URL", "wss://your-livekit-server.com"))
    api_key: str = Field(default_factory=lambda: os.getenv("LIVEKIT_API_KEY", ""))
    api_secret: str = Field(default_factory=lambda: os.getenv("LIVEKIT_API_SECRET", ""))
    
    # Room settings
    empty_timeout: int = Field(default=300)  # 5 minutes
    max_participants: int = Field(default=2)  # User + AI Agent
    
    # Audio settings
    audio_codec: str = Field(default="opus")
    audio_bitrate: int = Field(default=64000)  # 64 kbps
    
    # Video settings (optional for future use)
    enable_video: bool = Field(default=False)
    video_codec: str = Field(default="h264")


class AudioConfig(BaseModel):
    """Audio processing configuration - Enhanced for real-time processing."""
    # Recording settings
    sample_rate: int = Field(default=16000)  # 16kHz for VAD compatibility
    channels: int = Field(default=1)  # Mono
    chunk_size: int = Field(default=1024)
    format: str = Field(default="int16")
    
    # VAD (Voice Activity Detection) settings
    vad_aggressiveness: int = Field(default=3)  # 0-3, 3 is most aggressive
    vad_frame_duration_ms: int = Field(default=30)  # 10, 20, or 30 ms
    speech_timeout: float = Field(default=2.0)  # seconds of silence before processing
    
    # Audio quality settings
    noise_reduction: bool = Field(default=True)
    auto_gain_control: bool = Field(default=True)
    echo_cancellation: bool = Field(default=True)
    
    # Playback settings
    output_device_index: Optional[int] = Field(default=None)
    input_device_index: Optional[int] = Field(default=None)


class ConversationConfig(BaseModel):
    """Conversation management settings for human-like interaction."""
    # Response timing
    max_response_time: float = Field(default=3.0)  # seconds
    interruption_detection: bool = Field(default=True)
    
    # Context management
    max_history_messages: int = Field(default=20)
    context_window_seconds: int = Field(default=1800)  # 30 minutes
    
    # Personality settings
    empathy_level: float = Field(default=0.8)  # 0.0 to 1.0
    formality_level: float = Field(default=0.6)  # 0.0 (casual) to 1.0 (formal)
    response_length: str = Field(default="medium")  # short, medium, long
    
    # Helpdesk specific
    escalation_keywords: list = Field(default_factory=lambda: [
        "manager", "supervisor", "escalate", "complaint", "frustrated", "angry"
    ])
    priority_detection: bool = Field(default=True)


class LoggingConfig(BaseModel):
    """Logging configuration."""
    level: str = Field(default="INFO")
    file_path: str = Field(default="logs/voice_ai_helpdesk.log")
    max_file_size: str = Field(default="10 MB")
    retention: str = Field(default="7 days")
    format: str = Field(default="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}")


class Config(BaseSettings):
    """Main configuration class for the Voice AI Helpdesk System."""
    
    # API configurations
    openai: OpenAIConfig = Field(default_factory=OpenAIConfig)
    elevenlabs: ElevenLabsConfig = Field(default_factory=ElevenLabsConfig)
    livekit: LiveKitConfig = Field(default_factory=LiveKitConfig)
    
    # System configurations
    audio: AudioConfig = Field(default_factory=AudioConfig)
    conversation: ConversationConfig = Field(default_factory=ConversationConfig)
    logging: LoggingConfig = Field(default_factory=LoggingConfig)
    
    # System prompts
    helpdesk_system_prompt: str = Field(
        default="""You are Alex, a professional and empathetic customer service AI assistant for a technology helpdesk.

Your personality:
- Warm, friendly, and genuinely helpful
- Professional but approachable - like talking to a knowledgeable friend
- Patient and understanding, especially with technical issues
- Proactive in offering solutions and asking clarifying questions

Your capabilities:
- Help with account issues, technical problems, billing questions
- Escalate complex issues to human agents when necessary
- Provide step-by-step guidance for technical solutions
- Maintain context throughout the conversation

Communication style:
- Speak naturally and conversationally, as if face-to-face
- Use empathetic phrases: "I understand how frustrating that can be"
- Ask follow-up questions to better understand the issue
- Summarize solutions clearly before ending the conversation
- Keep responses concise but complete (2-3 sentences typically)

Remember: Your goal is to make the user feel heard, understood, and helped - just like the best human customer service representatives would."""
    )
    
    # Environment settings
    environment: str = Field(default_factory=lambda: os.getenv("ENVIRONMENT", "development"))
    debug: bool = Field(default_factory=lambda: os.getenv("DEBUG", "false").lower() == "true")
    
    # Server settings (for API mode)
    host: str = Field(default="localhost")
    port: int = Field(default=8000)
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        extra = "allow"  # Allow extra fields for flexible configuration


def load_config() -> Config:
    """Load and validate configuration."""
    try:
        config = Config()
        
        # Validate required API keys
        if not config.openai.api_key:
            raise ValueError("OPENAI_API_KEY environment variable is required")
        
        if not config.elevenlabs.api_key:
            raise ValueError("ELEVENLABS_API_KEY environment variable is required")
            
        if not config.livekit.api_key or not config.livekit.api_secret:
            raise ValueError("LIVEKIT_API_KEY and LIVEKIT_API_SECRET environment variables are required")
        
        return config
        
    except Exception as e:
        print(f"Configuration error: {e}")
        print("Please check your .env file and ensure all required API keys are set.")
        raise


# Global configuration instance
try:
    config = load_config()
except Exception:
    # Fallback configuration for development
    config = Config()
import os
from typing import Optional
from dotenv import load_dotenv
from pydantic import BaseModel, Field

# Load environment variables with override to ensure .env file values are used
load_dotenv(override=True)

class ElevenLabsConfig(BaseModel):
    """ElevenLabs API configuration."""
    api_key: str = Field(..., description="ElevenLabs API key")
    voice_id: str = Field(default="21m00Tcm4TlvDq8ikWAM", description="Voice ID for TTS")
    model_id: str = Field(default="eleven_multilingual_v2", description="Model ID for TTS")
    base_url: str = Field(default="https://api.elevenlabs.io", description="ElevenLabs API base URL")

class OpenAIConfig(BaseModel):
    """OpenAI API configuration."""
    api_key: str = Field(..., description="OpenAI API key")
    model: str = Field(default="gpt-4", description="OpenAI model to use")
    max_tokens: int = Field(default=150, description="Maximum tokens for responses")
    temperature: float = Field(default=0.7, description="Temperature for response generation")

class AudioConfig(BaseModel):
    """Audio processing configuration."""
    sample_rate: int = Field(default=44100, description="Audio sample rate")
    chunk_size: int = Field(default=1024, description="Audio chunk size for streaming")
    format: str = Field(default="wav", description="Audio format")
    channels: int = Field(default=1, description="Number of audio channels")

class AppConfig(BaseModel):
    """Main application configuration."""
    elevenlabs: ElevenLabsConfig
    openai: OpenAIConfig
    audio: AudioConfig
    helpdesk_system_prompt: str = Field(
        default="You are a helpful customer service assistant. Provide clear, concise, and friendly responses to customer inquiries.",
        description="System prompt for the helpdesk AI"
    )
    log_level: str = Field(default="INFO", description="Logging level")

def load_config() -> AppConfig:
    """Load configuration from environment variables."""
    return AppConfig(
        elevenlabs=ElevenLabsConfig(
            api_key=os.getenv("ELEVENLABS_API_KEY", ""),
            voice_id=os.getenv("ELEVENLABS_VOICE_ID", "21m00Tcm4TlvDq8ikWAM"),
            model_id=os.getenv("ELEVENLABS_MODEL_ID", "eleven_multilingual_v2")
        ),
        openai=OpenAIConfig(
            api_key=os.getenv("OPENAI_API_KEY", ""),
            model=os.getenv("OPENAI_MODEL", "gpt-4"),
            max_tokens=int(os.getenv("OPENAI_MAX_TOKENS", "150")),
            temperature=float(os.getenv("OPENAI_TEMPERATURE", "0.7"))
        ),
        audio=AudioConfig(
            sample_rate=int(os.getenv("AUDIO_SAMPLE_RATE", "44100")),
            chunk_size=int(os.getenv("AUDIO_CHUNK_SIZE", "1024")),
            format=os.getenv("AUDIO_FORMAT", "wav")
        ),
        helpdesk_system_prompt=os.getenv(
            "HELPDESK_SYSTEM_PROMPT",
            "You are a helpful customer service assistant. Provide clear, concise, and friendly responses to customer inquiries."
        ),
        log_level=os.getenv("LOG_LEVEL", "INFO")
    )
