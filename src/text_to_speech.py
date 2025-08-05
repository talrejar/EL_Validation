"""
ElevenLabs Text-to-Speech integration.
"""
import asyncio
import io
from typing import Optional, AsyncIterator
from elevenlabs import ElevenLabs, Voice, VoiceSettings
from loguru import logger
from src.config import ElevenLabsConfig

class ElevenLabsTTS:
    """ElevenLabs Text-to-Speech service."""
    
    def __init__(self, config: ElevenLabsConfig):
        """Initialize the TTS service."""
        self.config = config
        self.client = ElevenLabs(api_key=config.api_key)
        logger.info("ElevenLabs TTS service initialized")
    
    async def synthesize_text(self, text: str, voice_id: Optional[str] = None) -> Optional[bytes]:
        """
        Convert text to speech.
        
        Args:
            text: Text to convert to speech
            voice_id: Voice ID to use (defaults to config voice_id)
            
        Returns:
            Audio data in bytes or None if synthesis fails
        """
        try:
            voice_id = voice_id or self.config.voice_id
            
            # Generate speech using ElevenLabs
            audio_generator = await asyncio.to_thread(
                self.client.generate,
                text=text,
                voice=Voice(
                    voice_id=voice_id,
                    settings=VoiceSettings(
                        stability=0.71,
                        similarity_boost=0.5,
                        style=0.0,
                        use_speaker_boost=True
                    )
                ),
                model=self.config.model_id
            )
            
            # Collect audio chunks
            audio_chunks = []
            for chunk in audio_generator:
                if chunk:
                    audio_chunks.append(chunk)
            
            if audio_chunks:
                audio_data = b''.join(audio_chunks)
                logger.info(f"Successfully synthesized text: {text[:50]}...")
                return audio_data
            else:
                logger.warning("Speech synthesis resulted in empty audio")
                return None
                
        except Exception as e:
            logger.error(f"Error synthesizing text: {e}")
            return None
    
    async def synthesize_streaming(self, text: str, voice_id: Optional[str] = None) -> AsyncIterator[bytes]:
        """
        Convert text to speech with streaming output.
        
        Args:
            text: Text to convert to speech
            voice_id: Voice ID to use (defaults to config voice_id)
            
        Yields:
            Audio chunks in bytes
        """
        try:
            voice_id = voice_id or self.config.voice_id
            
            # Generate speech using ElevenLabs with streaming
            audio_generator = await asyncio.to_thread(
                self.client.generate,
                text=text,
                voice=Voice(
                    voice_id=voice_id,
                    settings=VoiceSettings(
                        stability=0.71,
                        similarity_boost=0.5,
                        style=0.0,
                        use_speaker_boost=True
                    )
                ),
                model=self.config.model_id,
                stream=True
            )
            
            # Stream audio chunks
            for chunk in audio_generator:
                if chunk:
                    yield chunk
                    
        except Exception as e:
            logger.error(f"Error in streaming synthesis: {e}")
    
    async def save_audio_to_file(self, text: str, output_path: str, voice_id: Optional[str] = None) -> bool:
        """
        Convert text to speech and save to file.
        
        Args:
            text: Text to convert to speech
            output_path: Path to save the audio file
            voice_id: Voice ID to use (defaults to config voice_id)
            
        Returns:
            True if successful, False otherwise
        """
        try:
            audio_data = await self.synthesize_text(text, voice_id)
            
            if audio_data:
                with open(output_path, 'wb') as audio_file:
                    audio_file.write(audio_data)
                logger.info(f"Audio saved to: {output_path}")
                return True
            else:
                logger.error("Failed to generate audio data")
                return False
                
        except Exception as e:
            logger.error(f"Error saving audio to file: {e}")
            return False
    
    async def get_available_voices(self) -> list:
        """
        Get list of available voices.
        
        Returns:
            List of available voices
        """
        try:
            voices = await asyncio.to_thread(self.client.voices.get_all)
            logger.info(f"Retrieved {len(voices.voices)} available voices")
            return voices.voices
        except Exception as e:
            logger.error(f"Error getting available voices: {e}")
            return []
    
    def validate_connection(self) -> bool:
        """
        Validate the connection to ElevenLabs API.
        
        Returns:
            True if connection is valid, False otherwise
        """
        try:
            # Try to get user info to validate API key
            user_info = self.client.user.get()
            logger.info(f"ElevenLabs TTS connection validated for user: {getattr(user_info, 'email', 'Unknown')}")
            return True
        except Exception as e:
            logger.error(f"ElevenLabs TTS connection validation failed: {e}")
            return False
