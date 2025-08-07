"""
Audio utilities for recording and processing audio streams.
"""
import asyncio
import io
import wave
import threading
from typing import Optional, AsyncIterator, Callable
import pyaudio
from loguru import logger
from src.config import AudioConfig

class AudioManager:
    """Audio recording and playback manager."""
    
    def __init__(self, config: AudioConfig):
        """Initialize the audio manager."""
        self.config = config
        self.pyaudio = pyaudio.PyAudio()
        self.recording = False
        self.recording_thread: Optional[threading.Thread] = None
        self.audio_queue = asyncio.Queue()
        logger.info("Audio manager initialized")
    
    def __del__(self):
        """Clean up PyAudio instance."""
        if hasattr(self, 'pyaudio'):
            self.pyaudio.terminate()
    
    def cleanup(self):
        """Clean up audio manager resources."""
        try:
            self.recording = False
            if self.recording_thread and self.recording_thread.is_alive():
                self.recording_thread.join(timeout=1.0)
            if hasattr(self, 'pyaudio'):
                self.pyaudio.terminate()
            logger.info("Audio manager cleanup completed")
        except Exception as e:
            logger.error(f"Error during audio manager cleanup: {e}")
    
    async def record_audio_stream(self, duration_seconds: Optional[int] = None) -> AsyncIterator[bytes]:
        """
        Record audio in streaming chunks.
        
        Args:
            duration_seconds: Maximum recording duration (None for continuous)
            
        Yields:
            Audio chunks in bytes
        """
        stream = None
        try:
            # Audio recording parameters
            format = pyaudio.paInt16
            channels = self.config.channels
            rate = self.config.sample_rate
            chunk = self.config.chunk_size
            
            # Open audio stream
            stream = self.pyaudio.open(
                format=format,
                channels=channels,
                rate=rate,
                input=True,
                frames_per_buffer=chunk,
                input_device_index=None  # Use default input device
            )
            
            logger.info("Started audio recording")
            self.recording = True
            
            frames_recorded = 0
            max_frames = None
            if duration_seconds:
                max_frames = int(rate / chunk * duration_seconds)
            
            try:
                while self.recording:
                    try:
                        data = stream.read(chunk, exception_on_overflow=False)
                        yield data
                        
                        frames_recorded += 1
                        if max_frames and frames_recorded >= max_frames:
                            break
                            
                        # Small async sleep to prevent blocking
                        await asyncio.sleep(0.001)
                        
                    except Exception as read_error:
                        logger.error(f"Error reading audio chunk: {read_error}")
                        break
                        
            finally:
                if stream and stream.is_active():
                    stream.stop_stream()
                if stream:
                    stream.close()
                self.recording = False
                logger.info("Audio recording stopped")
                
        except Exception as e:
            logger.error(f"Error in audio recording: {e}")
            if stream:
                try:
                    if stream.is_active():
                        stream.stop_stream()
                    stream.close()
                except:
                    pass
            self.recording = False
    
    async def record_audio_to_file(self, output_path: str, duration_seconds: int) -> bool:
        """
        Record audio to a WAV file.
        
        Args:
            output_path: Path to save the audio file
            duration_seconds: Recording duration in seconds
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Audio recording parameters
            format = pyaudio.paInt16
            channels = self.config.channels
            rate = self.config.sample_rate
            chunk = self.config.chunk_size
            
            # Open audio stream
            stream = self.pyaudio.open(
                format=format,
                channels=channels,
                rate=rate,
                input=True,
                frames_per_buffer=chunk
            )
            
            logger.info(f"Recording audio for {duration_seconds} seconds...")
            
            frames = []
            for _ in range(0, int(rate / chunk * duration_seconds)):
                data = stream.read(chunk)
                frames.append(data)
            
            stream.stop_stream()
            stream.close()
            
            # Save to WAV file
            with wave.open(output_path, 'wb') as wf:
                wf.setnchannels(channels)
                wf.setsampwidth(self.pyaudio.get_sample_size(format))
                wf.setframerate(rate)
                wf.writeframes(b''.join(frames))
            
            logger.info(f"Audio saved to: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error recording audio to file: {e}")
            return False
    
    async def play_audio_from_bytes(self, audio_data: bytes) -> bool:
        """
        Play audio from bytes data.
        
        Args:
            audio_data: Audio data in bytes
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Create a temporary WAV file in memory
            audio_io = io.BytesIO(audio_data)
            
            # Try to open as WAV
            try:
                with wave.open(audio_io, 'rb') as wf:
                    frames = wf.readframes(wf.getnframes())
                    sample_rate = wf.getframerate()
                    channels = wf.getnchannels()
                    sample_width = wf.getsampwidth()
            except wave.Error:
                # If not WAV, assume raw audio data
                frames = audio_data
                sample_rate = self.config.sample_rate
                channels = self.config.channels
                sample_width = 2  # 16-bit
            
            # Open audio stream for playback
            stream = self.pyaudio.open(
                format=self.pyaudio.get_format_from_width(sample_width),
                channels=channels,
                rate=sample_rate,
                output=True
            )
            
            # Play audio
            stream.write(frames)
            stream.stop_stream()
            stream.close()
            
            logger.info("Audio playback completed")
            return True
            
        except Exception as e:
            logger.error(f"Error playing audio: {e}")
            return False
    
    async def play_audio_from_file(self, audio_file_path: str) -> bool:
        """
        Play audio from a file.
        
        Args:
            audio_file_path: Path to the audio file
            
        Returns:
            True if successful, False otherwise
        """
        try:
            with open(audio_file_path, 'rb') as audio_file:
                audio_data = audio_file.read()
            
            return await self.play_audio_from_bytes(audio_data)
            
        except Exception as e:
            logger.error(f"Error playing audio file: {e}")
            return False
    
    def stop_recording(self):
        """Stop the current recording."""
        self.recording = False
        logger.info("Recording stop requested")
    
    def get_input_devices(self) -> list:
        """
        Get list of available audio input devices.
        
        Returns:
            List of input device information
        """
        devices = []
        try:
            for i in range(self.pyaudio.get_device_count()):
                device_info = self.pyaudio.get_device_info_by_index(i)
                if device_info['maxInputChannels'] > 0:
                    devices.append({
                        'index': i,
                        'name': device_info['name'],
                        'channels': device_info['maxInputChannels'],
                        'sample_rate': device_info['defaultSampleRate']
                    })
        except Exception as e:
            logger.error(f"Error getting input devices: {e}")
        
        return devices
    
    def get_output_devices(self) -> list:
        """
        Get list of available audio output devices.
        
        Returns:
            List of output device information
        """
        devices = []
        try:
            for i in range(self.pyaudio.get_device_count()):
                device_info = self.pyaudio.get_device_info_by_index(i)
                if device_info['maxOutputChannels'] > 0:
                    devices.append({
                        'index': i,
                        'name': device_info['name'],
                        'channels': device_info['maxOutputChannels'],
                        'sample_rate': device_info['defaultSampleRate']
                    })
        except Exception as e:
            logger.error(f"Error getting output devices: {e}")
        
        return devices

    def play_audio_data(self, audio_data: bytes) -> bool:
        """
        Play audio data directly.
        
        Args:
            audio_data: Raw audio data to play
            
        Returns:
            True if played successfully, False otherwise
        """
        try:
            # ElevenLabs typically returns audio in these formats:
            # - Sample rate: 24000 Hz (common for ElevenLabs)
            # - Format: 16-bit PCM
            # - Channels: 1 (mono)
            
            # Try with ElevenLabs standard format first
            format = pyaudio.paInt16
            channels = 1  # ElevenLabs usually returns mono
            rate = 24000  # ElevenLabs standard sample rate
            
            logger.info(f"Playing audio: {len(audio_data)} bytes at {rate}Hz, {channels} channel(s)")
            
            # Open audio stream for playback
            stream = self.pyaudio.open(
                format=format,
                channels=channels,
                rate=rate,
                output=True
            )
            
            # Play the audio data
            stream.write(audio_data)
            
            # Clean up
            stream.stop_stream()
            stream.close()
            
            logger.info("Audio playback completed successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error playing audio data: {e}")
            
            # Try fallback with our config sample rate
            try:
                logger.info("Trying fallback audio format...")
                format = pyaudio.paInt16
                channels = 1
                rate = self.config.sample_rate  # Use our configured rate as fallback
                
                stream = self.pyaudio.open(
                    format=format,
                    channels=channels,
                    rate=rate,
                    output=True
                )
                
                stream.write(audio_data)
                stream.stop_stream()
                stream.close()
                
                logger.info("Fallback audio playback completed")
                return True
                
            except Exception as fallback_error:
                logger.error(f"Fallback audio playback failed: {fallback_error}")
                return False
