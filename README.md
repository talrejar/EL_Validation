# Voice AI Helpdesk System

A comprehensive end-to-end voice AI system for helpdesk support using ElevenLabs orchestrator, speech-to-text, text-to-speech, and OpenAI LLM integration.

## Features

- 🎙️ **Speech-to-Text**: Convert voice input to text using ElevenLabs API
- 🤖 **AI Processing**: Generate intelligent responses using OpenAI GPT models
- 🔊 **Text-to-Speech**: Convert AI responses to natural speech using ElevenLabs voices
- 🎧 **Audio Management**: Real-time audio recording and playback
- 📝 **Conversation Context**: Maintain conversation history for better context
- 🎯 **Intent Analysis**: Analyze user intent for better helpdesk routing
- 📊 **Streaming Support**: Real-time streaming for both text and audio

## Quick Start

### Prerequisites

- Python 3.8 or higher
- OpenAI API key
- ElevenLabs API key
- Audio input/output devices

### Installation

1. **Clone or navigate to the project directory**
   ```bash
   cd /Users/dreamteam/Desktop/workspace/ElevenLabs_Testing
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` file and add your API keys:
   ```bash
   OPENAI_API_KEY=your_openai_api_key_here
   ELEVENLABS_API_KEY=your_elevenlabs_api_key_here
   ```

4. **Run the application**
   ```bash
   python main.py
   ```

## Configuration

The system uses environment variables for configuration. Key settings include:

- **API Keys**: OpenAI and ElevenLabs API credentials
- **Voice Settings**: Voice ID, model selection, and speech parameters
- **Audio Settings**: Sample rate, chunk size, and audio format
- **LLM Settings**: Model selection, temperature, and token limits

## Usage

### Interactive Voice Mode

1. Start the application: `python main.py`
2. Choose option 1: "Start voice conversation"
3. Press Enter to start recording
4. Speak your question/request
5. Listen to the AI response

### Text Input Mode

1. Choose option 2: "Process text input"
2. Type your question
3. Listen to the AI response

### Component Testing

Use option 3 to test individual components:
- Test OpenAI LLM responses
- Test ElevenLabs text-to-speech
- Check available audio devices

## Project Structure

```
├── main.py                 # Main application entry point
├── requirements.txt        # Python dependencies
├── .env.example           # Environment variables template
├── src/
│   ├── __init__.py        # Package initialization
│   ├── config.py          # Configuration management
│   ├── orchestrator.py    # Main orchestrator class
│   ├── speech_to_text.py  # ElevenLabs STT integration
│   ├── text_to_speech.py  # ElevenLabs TTS integration
│   ├── llm_processor.py   # OpenAI LLM integration
│   └── audio_manager.py   # Audio recording/playback
└── logs/                  # Application logs (created automatically)
```

## API Integration

### ElevenLabs Integration

- **Speech-to-Text**: Converts voice input to text
- **Text-to-Speech**: Generates natural-sounding speech from text
- **Voice Selection**: Supports multiple voice options
- **Streaming**: Real-time audio processing

### OpenAI Integration

- **LLM Processing**: Generates intelligent responses using GPT models
- **Context Management**: Maintains conversation history
- **Intent Analysis**: Analyzes user requests for better routing
- **Streaming Responses**: Real-time text generation

## Features in Detail

### Conversation Management

- Maintains conversation context across interactions
- Automatic conversation history management
- Intent analysis for better response routing
- Support for different urgency levels

### Audio Processing

- Real-time audio recording and playback
- Support for various audio formats
- Configurable audio parameters
- Device detection and management

### Error Handling

- Comprehensive error logging
- Graceful failure handling
- Service validation and health checks
- Automatic retry mechanisms

## Customization

### Voice Settings

Modify voice parameters in `.env`:
```bash
ELEVENLABS_VOICE_ID=21m00Tcm4TlvDq8ikWAM  # Voice ID
ELEVENLABS_MODEL_ID=eleven_multilingual_v2  # Model
```

### LLM Settings

Adjust AI behavior:
```bash
OPENAI_MODEL=gpt-4
OPENAI_TEMPERATURE=0.7
OPENAI_MAX_TOKENS=150
```

### System Prompt

Customize the helpdesk personality:
```bash
HELPDESK_SYSTEM_PROMPT="You are a helpful customer service assistant..."
```

## Troubleshooting

### Common Issues

1. **Audio device errors**: Check audio device permissions and availability
2. **API key errors**: Verify API keys are correctly set in `.env`
3. **Network issues**: Ensure stable internet connection for API calls
4. **Audio quality**: Adjust audio settings in configuration

### Logs

Check application logs in the `logs/` directory for detailed error information.

## Development

### Adding New Features

1. Create new modules in the `src/` directory
2. Update the orchestrator to integrate new functionality
3. Add configuration options in `config.py`
4. Update the main application menu

### Testing

Use the built-in component testing features to validate individual services:
- LLM response generation
- Text-to-speech synthesis
- Audio device functionality

## Performance Optimization

- **Streaming**: Use streaming modes for real-time responses
- **Chunking**: Process audio in optimized chunks
- **Caching**: Consider implementing response caching for common queries
- **Async Processing**: All API calls are asynchronous for better performance

## Security Considerations

- Store API keys securely in environment variables
- Never commit API keys to version control
- Use HTTPS for all API communications
- Implement rate limiting for production use

## License

This project is for educational and development purposes. Please ensure compliance with OpenAI and ElevenLabs terms of service when using their APIs.

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review application logs
3. Verify API key configuration
4. Test individual components
