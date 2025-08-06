#!/usr/bin/env python3
"""
Simple LiveKit Voice AI Testing Script
Tests the basic integration components without complex orchestration.
"""

import asyncio
import sys
from pathlib import Path

# Add src to Python path
sys.path.append(str(Path(__file__).parent / "src"))

from src.config import config
from loguru import logger


async def test_openai_connection():
    """Test OpenAI connection."""
    try:
        import openai
        client = openai.AsyncOpenAI(api_key=config.openai.api_key)
        
        # Test basic completion
        response = await client.chat.completions.create(
            model="gpt-4o-mini",  # Use a simpler model for testing
            messages=[{"role": "user", "content": "Say hello in exactly 3 words."}],
            max_tokens=10
        )
        
        logger.success(f"✅ OpenAI test successful: {response.choices[0].message.content}")
        return True
        
    except Exception as e:
        logger.error(f"❌ OpenAI test failed: {e}")
        return False


async def test_elevenlabs_connection():
    """Test ElevenLabs connection."""
    try:
        from elevenlabs import voices, Voice
        from elevenlabs.client import ElevenLabs
        
        client = ElevenLabs(api_key=config.elevenlabs.api_key)
        
        # Test voice listing
        voice_list = client.voices.get_all()
        logger.success(f"✅ ElevenLabs test successful: Found {len(voice_list.voices)} voices")
        return True
        
    except Exception as e:
        logger.error(f"❌ ElevenLabs test failed: {e}")
        return False


async def test_webrtc_vad():
    """Test WebRTC VAD."""
    try:
        import webrtcvad
        
        # Create VAD instance
        vad = webrtcvad.Vad(3)  # Aggressiveness level 3
        
        # Create test audio data (silence)
        import numpy as np
        sample_rate = 16000
        frame_duration = 30  # ms
        frame_length = int(sample_rate * frame_duration / 1000)
        audio_data = np.zeros(frame_length, dtype=np.int16).tobytes()
        
        # Test VAD
        is_speech = vad.is_speech(audio_data, sample_rate)
        logger.success(f"✅ WebRTC VAD test successful: Speech detected = {is_speech}")
        return True
        
    except Exception as e:
        logger.error(f"❌ WebRTC VAD test failed: {e}")
        return False


async def test_audio_setup():
    """Test audio system setup."""
    try:
        import pyaudio
        
        # Initialize PyAudio
        p = pyaudio.PyAudio()
        
        # Get default devices
        default_input = p.get_default_input_device_info()
        default_output = p.get_default_output_device_info()
        
        logger.success(f"✅ Audio setup test successful:")
        logger.info(f"   Input device: {default_input['name']}")
        logger.info(f"   Output device: {default_output['name']}")
        
        p.terminate()
        return True
        
    except Exception as e:
        logger.error(f"❌ Audio setup test failed: {e}")
        return False


async def test_livekit_basic():
    """Test basic LiveKit imports and setup."""
    try:
        from livekit.api import LiveKitAPI
        
        # Just test that we can create the API object
        # (without actually connecting)
        logger.success("✅ LiveKit basic import test successful")
        return True
        
    except Exception as e:
        logger.error(f"❌ LiveKit basic test failed: {e}")
        return False


async def main():
    """Run all tests."""
    logger.info("🧪 Starting LiveKit Voice AI Integration Tests...")
    
    tests = [
        ("OpenAI Connection", test_openai_connection),
        ("ElevenLabs Connection", test_elevenlabs_connection),
        ("WebRTC VAD", test_webrtc_vad),
        ("Audio Setup", test_audio_setup),
        ("LiveKit Basic", test_livekit_basic),
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        logger.info(f"🔍 Testing {test_name}...")
        try:
            results[test_name] = await test_func()
        except Exception as e:
            logger.error(f"❌ {test_name} failed with exception: {e}")
            results[test_name] = False
    
    # Summary
    logger.info("\n📊 Test Results Summary:")
    passed = 0
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        logger.info(f"   {test_name}: {status}")
        if result:
            passed += 1
    
    logger.info(f"\n🎯 Overall: {passed}/{total} tests passed")
    
    if passed == total:
        logger.success("🎉 All tests passed! System ready for LiveKit integration.")
        return 0
    else:
        logger.warning("⚠️ Some tests failed. Check the errors above.")
        return 1


if __name__ == "__main__":
    """Run the test suite."""
    try:
        exit_code = asyncio.run(main())
        sys.exit(exit_code)
    except KeyboardInterrupt:
        logger.info("🛑 Tests interrupted by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"❌ Test suite failed: {e}")
        sys.exit(1)
