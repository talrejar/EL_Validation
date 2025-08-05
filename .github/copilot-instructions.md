<!-- Use this file to provide workspace-specific custom instructions to Copilot. For more details, visit https://code.visualstudio.com/docs/copilot/copilot-customization#_use-a-githubcopilotinstructionsmd-file -->

# Voice AI Helpdesk System - Copilot Instructions

This project is a comprehensive voice AI system for helpdesk support that integrates multiple APIs and services.

## Project Context

- **Main Purpose**: End-to-end voice AI helpdesk system with speech-to-speech capabilities
- **Key Technologies**: Python, ElevenLabs API, OpenAI API, PyAudio, AsyncIO
- **Architecture**: Modular design with separate services for STT, TTS, LLM, and audio management

## Key Components

1. **Speech-to-Text (STT)**: ElevenLabs API integration for voice transcription
2. **Text-to-Speech (TTS)**: ElevenLabs API integration for voice synthesis
3. **LLM Processing**: OpenAI GPT integration for intelligent responses
4. **Audio Management**: PyAudio-based recording and playback
5. **Orchestrator**: Main coordination service for the entire pipeline

## Development Guidelines

- Use async/await patterns for all API calls and I/O operations
- Implement comprehensive error handling and logging using loguru
- Follow the existing configuration pattern using Pydantic models
- Maintain conversation context for better user experience
- Use type hints throughout the codebase

## Code Patterns

- **Configuration**: Use environment variables loaded through `src/config.py`
- **Logging**: Use loguru logger with structured logging
- **Error Handling**: Graceful degradation with informative error messages
- **API Integration**: Async wrappers around external APIs
- **Audio Processing**: Chunked processing for streaming audio

## Testing Approach

- Component-level testing for individual services
- Integration testing through the orchestrator
- Manual testing through the interactive CLI

## Performance Considerations

- Stream audio and text when possible for real-time experience
- Use appropriate chunk sizes for audio processing
- Implement connection validation for all external services
- Consider rate limiting and retry logic for API calls

## Security Notes

- Never hardcode API keys - use environment variables
- Validate all user inputs before processing
- Implement proper cleanup for temporary audio files
- Use secure communication protocols for all API calls
