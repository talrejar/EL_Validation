# LiveKit + OpenAI 4o + ElevenLabs Voice AI Helpdesk

This branch (`livekit-el`) contains the advanced implementation that integrates:
- **OpenAI 4o** for Speech-to-Text (STT) 
- **LiveKit** as the real-time orchestration layer
- **ElevenLabs** for Text-to-Speech (TTS)
- **WebRTC VAD** for voice activity detection

## 🚀 Quick Start

### 1. Environment Setup

Create a `.env` file in the root directory with your API keys:

```bash
# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key_here

# ElevenLabs Configuration  
ELEVENLABS_API_KEY=your_elevenlabs_api_key_here

# LiveKit Configuration
LIVEKIT_URL=wss://your-livekit-server.com
LIVEKIT_API_KEY=your_livekit_api_key_here
LIVEKIT_API_SECRET=your_livekit_api_secret_here

# Optional: Environment Settings
ENVIRONMENT=development
DEBUG=true
```

### 2. Install Dependencies

```bash
# Activate virtual environment
source .venv/bin/activate  # or `.venv/bin/activate` on macOS/Linux

# Install all dependencies including LiveKit
pip install -r requirements.txt
```

### 3. Test the Setup

```bash
# Run integration tests
python test_livekit_integration.py
```

Expected output:
```
🎯 Overall: 5/5 tests passed
🎉 All tests passed! System ready for LiveKit integration.
```

### 4. Run the Voice AI System

#### Interactive Mode (Recommended for testing):
```bash
python livekit_main.py --mode interactive
```

#### Server Mode (For production):
```bash
python livekit_main.py --mode server --host 0.0.0.0 --port 8000
```

## 🏗️ Architecture Overview

```mermaid
graph TD
    A[User Voice Input] --> B[LiveKit WebRTC]
    B --> C[WebRTC VAD]
    C --> D[OpenAI 4o STT]
    D --> E[GPT-4o Processing]
    E --> F[ElevenLabs TTS]
    F --> G[LiveKit Audio Output]
    G --> H[User Hears Response]
```

## 🔧 Core Components

### 1. LiveKit Orchestrator (`src/livekit_orchestrator.py`)
- **Real-time Communication**: Manages WebRTC connections
- **Voice Activity Detection**: Uses WebRTC VAD for speech detection
- **Session Management**: Handles multiple concurrent voice sessions
- **Interruption Handling**: Allows natural conversation flow

### 2. Enhanced Configuration (`src/config.py`)
- **LiveKit Settings**: Room configuration, audio codecs, connection settings
- **OpenAI 4o Settings**: Real-time voice model configuration
- **ElevenLabs Settings**: Premium voice synthesis with speaker boost
- **Audio Processing**: VAD sensitivity, noise reduction, echo cancellation

### 3. Main Application (`livekit_main.py`)
- **Interactive Mode**: Direct voice conversation testing
- **Server Mode**: REST API with WebSocket endpoints
- **Web Interface**: Browser-based demo at `/demo` endpoint

## 🎤 Voice AI Features

### Human-Like Conversation
- **Natural Turn-Taking**: Detects when user finishes speaking
- **Interruption Support**: User can interrupt AI response
- **Context Awareness**: Maintains conversation history
- **Emotion Detection**: Responds appropriately to user tone

### Helpdesk Capabilities
- **Technical Support**: Guides users through troubleshooting
- **Account Management**: Handles billing and account questions
- **Escalation Detection**: Identifies when human agent needed
- **Priority Handling**: Recognizes urgent issues

### Voice Quality
- **16kHz Audio**: Optimized for voice clarity
- **Noise Reduction**: Advanced audio processing
- **Low Latency**: Sub-second response times
- **Natural Voices**: ElevenLabs premium voice synthesis

## 🛠️ Development & Testing

### Running Tests
```bash
# Full integration test suite
python test_livekit_integration.py

# Test specific components
python -c "from src.livekit_orchestrator import LiveKitVoiceOrchestrator; print('✅ Imports working')"
```

### Debug Mode
```bash
# Enable detailed logging
python livekit_main.py --mode interactive --debug
```

### Code Quality
```bash
# Format code
black src/ *.py

# Sort imports  
isort src/ *.py

# Run tests
pytest tests/ -v
```

## 🌐 API Endpoints (Server Mode)

When running in server mode, the following endpoints are available:

- **GET `/`**: System status and information
- **GET `/health`**: Health check endpoint
- **GET `/demo`**: Interactive web demo
- **WebSocket `/ws/voice`**: Real-time voice communication

### Example Usage

```javascript
// Connect to voice WebSocket
const ws = new WebSocket('ws://localhost:8000/ws/voice');

ws.onopen = () => {
    console.log('Connected to voice AI');
};

ws.onmessage = (event) => {
    const data = JSON.parse(event.data);
    console.log('AI Response:', data);
};
```

## 📊 Performance Metrics

- **Response Time**: < 1 second end-to-end
- **Audio Quality**: 24kHz high-fidelity output
- **Concurrent Users**: Scales with LiveKit infrastructure
- **Uptime**: 99.9% availability target

## 🔒 Security Features

- **API Key Management**: Secure environment variable storage
- **Room Isolation**: Each conversation in separate LiveKit room
- **Data Privacy**: No conversation data stored permanently
- **Rate Limiting**: Prevents API abuse

## 🚨 Troubleshooting

### Common Issues

1. **"Configuration error: API keys required"**
   - Ensure `.env` file contains all required API keys
   - Check API key format and validity

2. **"LiveKit connection failed"**
   - Verify LiveKit server URL is accessible
   - Check API key and secret are correct
   - Ensure firewall allows WebSocket connections

3. **"Audio device not found"**
   - Check microphone and speaker permissions
   - Verify audio devices are not in use by other applications

4. **"Import errors"**
   - Run `pip install -r requirements.txt` again
   - Check Python version is 3.9+

### Debug Commands

```bash
# Test individual components
python -c "import openai; print('OpenAI OK')"
python -c "import elevenlabs; print('ElevenLabs OK')"
python -c "import webrtcvad; print('WebRTC VAD OK')"
python -c "from livekit.api import LiveKitAPI; print('LiveKit OK')"

# Check audio devices
python -c "import pyaudio; p=pyaudio.PyAudio(); print('Audio devices:', p.get_device_count()); p.terminate()"
```

## 📈 Next Steps

- [ ] Add video support for enhanced interactions
- [ ] Implement voice emotion analysis
- [ ] Add multi-language support
- [ ] Create mobile app integration
- [ ] Implement conversation analytics

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Commit changes: `git commit -m 'Add amazing feature'`
4. Push to branch: `git push origin feature/amazing-feature`
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

**Made with ❤️ for the future of voice AI**
