"""
Configuration management for the Voice AI Helpdesk system.
"""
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
