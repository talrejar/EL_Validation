"""
ElevenLabs Speech-to-Text integration.
"""
import asyncio
import io
import wave
from typing import Optional, AsyncIterator
from elevenlabs import ElevenLabs
from loguru import logger
from src.config import ElevenLabsConfig

class ElevenLabsSTT:
    """ElevenLabs Speech-to-Text service."""
    
    def __init__(self, config: ElevenLabsConfig):
        """Initialize the STT service."""
        self.config = config
        self.client = ElevenLabs(api_key=config.api_key)
        logger.info("ElevenLabs STT service initialized")
    
    async def transcribe_audio_file(self, audio_file_path: str) -> Optional[str]:
        """
        Transcribe audio from a file.
        
        Args:
            audio_file_path: Path to the audio file
            
        Returns:
            Transcribed text or None if transcription fails
        """
        try:
            with open(audio_file_path, 'rb') as audio_file:
                audio_data = audio_file.read()
            
            # Use ElevenLabs speech-to-text
            result = await asyncio.to_thread(
                self.client.speech_to_text.convert_as_stream,
                audio=audio_data
            )
            
            # Convert async iterator to text
            text_chunks = []
            async for chunk in result:
                if hasattr(chunk, 'text'):
                    text_chunks.append(chunk.text)
                else:
                    text_chunks.append(str(chunk))
            
            transcribed_text = ''.join(text_chunks).strip()
            
            if transcribed_text:
                logger.info(f"Successfully transcribed audio: {transcribed_text[:50]}...")
                return transcribed_text
            else:
                logger.warning("Transcription resulted in empty text")
                return None
                
        except Exception as e:
            logger.error(f"Error transcribing audio file: {e}")
            return None
    
    async def transcribe_audio_data(self, audio_data: bytes) -> Optional[str]:
        """
        Transcribe audio from raw bytes.
        
        Args:
            audio_data: Raw audio data in bytes
            
        Returns:
            Transcribed text or None if transcription fails
        """
        try:
            # Use ElevenLabs speech-to-text
            result = await asyncio.to_thread(
                self.client.speech_to_text.convert_as_stream,
                audio=audio_data
            )
            
            # Convert async iterator to text
            text_chunks = []
            async for chunk in result:
                if hasattr(chunk, 'text'):
                    text_chunks.append(chunk.text)
                else:
                    text_chunks.append(str(chunk))
            
            transcribed_text = ''.join(text_chunks).strip()
            
            if transcribed_text:
                logger.info(f"Successfully transcribed audio data: {transcribed_text[:50]}...")
                return transcribed_text
            else:
                logger.warning("Transcription resulted in empty text")
                return None
                
        except Exception as e:
            logger.error(f"Error transcribing audio data: {e}")
            return None
    
    async def transcribe_streaming(self, audio_stream: AsyncIterator[bytes]) -> AsyncIterator[str]:
        """
        Transcribe streaming audio data.
        
        Args:
            audio_stream: Async iterator of audio chunks
            
        Yields:
            Transcribed text chunks
        """
        try:
            audio_buffer = io.BytesIO()
            
            async for chunk in audio_stream:
                audio_buffer.write(chunk)
                
                # Process when buffer reaches a certain size
                if audio_buffer.tell() > 1024 * 100:  # 100KB chunks
                    audio_data = audio_buffer.getvalue()
                    audio_buffer = io.BytesIO()
                    
                    transcribed = await self.transcribe_audio_data(audio_data)
                    if transcribed:
                        yield transcribed
            
            # Process remaining data
            if audio_buffer.tell() > 0:
                audio_data = audio_buffer.getvalue()
                transcribed = await self.transcribe_audio_data(audio_data)
                if transcribed:
                    yield transcribed
                    
        except Exception as e:
            logger.error(f"Error in streaming transcription: {e}")
    
    def validate_connection(self) -> bool:
        """
        Validate the connection to ElevenLabs API.
        
        Returns:
            True if connection is valid, False otherwise
        """
        try:
            # Try to get user info to validate API key
            user_info = self.client.user.get()
            logger.info(f"ElevenLabs connection validated for user: {getattr(user_info, 'email', 'Unknown')}")
            return True
        except Exception as e:
            logger.error(f"ElevenLabs connection validation failed: {e}")
            return False
