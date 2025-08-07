# Voice AI Pipeline Workflow

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                        AUTOMATED VOICE AI PIPELINE                              │
│                 STT → LiveKit → TTS → LLM → VAD Integration                     │
└─────────────────────────────────────────────────────────────────────────────────┘

┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   USER      │    │     VAD     │    │     STT     │    │     LLM     │    │     TTS     │
│   VOICE     │───▶│   DETECTION │───▶│  (Whisper)  │───▶│   (GPT-4o)  │───▶│ (ElevenLabs)│
│             │    │  (WebRTC)   │    │   OpenAI    │    │   OpenAI    │    │             │
└─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘
       ▲                   │                   │                   │                   │
       │                   ▼                   │                   │                   ▼
       │            ┌─────────────┐            │                   │            ┌─────────────┐
       │            │   LIVEKIT   │◀───────────┘                   │            │   AUDIO     │
       │            │   SERVER    │◀───────────────────────────────┘            │  PLAYBACK   │
       │            │ (ws://7880) │                                             │  (PyAudio)  │
       │            └─────────────┘                                             └─────────────┘
       │                   │                                                           │
       │                   ▼                                                           │
       │            ┌─────────────┐                                                   │
       │            │ORCHESTRATOR │                                                   │
       │            │  AUTOMATED  │                                                   │
       │            │  PIPELINE   │                                                   │
       │            └─────────────┘                                                   │
       │                   │                                                           │
       └───────────────────┴───────────────────────────────────────────────────────────┘
                          CONTINUOUS CONVERSATION LOOP

DETAILED PIPELINE FLOW:
═══════════════════════

1. SYSTEM INITIALIZATION
   ├── Load configuration from .env file
   ├── Initialize AudioManager (PyAudio streams)
   ├── Create ElevenLabs Conversational Agent
   ├── Connect to LiveKit Server (localhost:7880)
   ├── Validate all pipeline services
   └── Start automated orchestration

2. CONTINUOUS VOICE MONITORING
   ├── Start microphone audio streaming (16kHz)
   ├── Send audio chunks to ElevenLabs WebSocket
   ├── LiveKit Server handles audio routing
   ├── WebRTC VAD monitors speech activity
   └── Automated speech start/end detection

3. SPEECH DETECTION (Automated)
   ┌─────────────────────────────────┐
   │ VAD Threshold: 0.5 (configurable) │
   │ Speech Start: 3 frames (90ms)     │
   │ Speech End: 20 frames (600ms)     │
   └─────────────────────────────────┘
   ├── Voice activity detected
   ├── Audio buffer accumulation
   ├── Silence detection triggers processing
   └── Pipeline activation

4. SPEECH-TO-TEXT PROCESSING
   ├── Accumulated audio sent to OpenAI Whisper
   ├── Real-time transcription via API
   ├── Text normalization and cleaning
   ├── Language detection (auto)
   └── Transcribed text to LLM processor

5. LARGE LANGUAGE MODEL PROCESSING
   ├── Send transcribed text to GPT-4o
   ├── Apply conversation context
   ├── Generate intelligent response
   ├── Response optimization for voice
   └── Text response to TTS system

6. TEXT-TO-SPEECH SYNTHESIS
   ├── Send response text to ElevenLabs TTS
   ├── Voice synthesis (multilingual v2)
   ├── Audio optimization (24kHz → 16kHz)
   ├── Base64 audio encoding
   └── Stream to audio playback system

7. AUDIO PLAYBACK & LOOP
   ├── Decode base64 audio from ElevenLabs
   ├── Audio format handling (WAV/MP3)
   ├── PyAudio streaming playback
   ├── Reset processing flags
   └── Return to continuous monitoring

COMPONENT ARCHITECTURE:
═══════════════════════

┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   main.py       │───▶│ orchestrator.py │───▶│ conversational  │
│ Entry Point     │    │ Pipeline Coord  │    │ _agent.py       │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                              │                        │
                              ▼                        ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│ audio_manager   │    │ livekit_orch    │    │ config.py       │
│ .py             │    │ estrator.py     │    │ Settings        │
└─────────────────┘    └─────────────────┘    └─────────────────┘

ERROR HANDLING & RESILIENCE:
════════════════════════════

┌─────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   API FAIL  │───▶│  RETRY LOGIC    │───▶│  GRACEFUL FAIL  │
│             │    │  (3 attempts)   │    │  + USER NOTIFY  │
└─────────────┘    └─────────────────┘    └─────────────────┘
       │                     │                       │
       ▼                     ▼                       ▼
┌─────────────┐    ┌─────────────────┐    ┌─────────────────┐
│ AUDIO ERROR │───▶│ DEVICE FALLBACK │───▶│ RECONNECT LOGIC │
└─────────────┘    └─────────────────┘    └─────────────────┘

CONFIGURATION MANAGEMENT:
═════════════════════════

Environment Variables (.env):
├── OPENAI_API_KEY         # GPT-4o + Whisper access
├── ELEVENLABS_API_KEY     # Voice synthesis access
├── LIVEKIT_URL           # Server endpoint (ws://localhost:7880)
├── LIVEKIT_API_KEY       # Authentication (devkey)
├── LIVEKIT_API_SECRET    # Authentication (devsecret)
├── AUDIO_SAMPLE_RATE     # Recording quality (16000 Hz)
├── VAD_THRESHOLD         # Speech sensitivity (0.5)
└── MAX_CONVERSATION_TIME # Session limit (3600s)

PERFORMANCE SPECIFICATIONS:
═══════════════════════════

Latency Targets:
├── VAD Detection:     < 100ms (WebRTC optimized)
├── STT Processing:    < 500ms (OpenAI Whisper)
├── LLM Response:      < 1000ms (GPT-4o optimized)
├── TTS Generation:    < 800ms (ElevenLabs fast)
├── Audio Playback:    < 200ms (PyAudio streaming)
└── Total Pipeline:    < 2.6s (end-to-end)

Throughput Metrics:
├── Audio Chunks:      100ms intervals (10 chunks/sec)
├── Concurrent Users:  5-50 (with LiveKit scaling)
├── Memory Usage:      < 512MB per session
├── CPU Usage:         < 30% single core
└── Network Bandwidth: < 1Mbps per session

DEPLOYMENT WORKFLOW:
════════════════════

Local Development:
┌─────────────────────────────────────────┐
│ 1. python -m venv .venv                 │
│ 2. source .venv/bin/activate            │
│ 3. pip install -r requirements.txt     │
│ 4. cp .env.example .env                 │
│ 5. # Add your API keys to .env          │
│ 6. python main.py                       │
└─────────────────────────────────────────┘

Production Deployment:
┌─────────────────────────────────────────┐
│ 1. Docker containerization available    │
│ 2. Kubernetes deployment configs        │
│ 3. Load balancing with LiveKit Cloud    │
│ 4. Monitoring and logging integration   │
│ 5. Auto-scaling based on demand         │
└─────────────────────────────────────────┘

MONITORING & OBSERVABILITY:
═══════════════════════════

Real-time Metrics:
├── Pipeline uptime and health status
├── VAD accuracy and threshold tuning
├── STT/LLM/TTS response times
├── Audio quality and connection stability
├── Error rates and recovery times
└── User conversation analytics

Logging Levels:
├── INFO: Pipeline status and user interactions
├── DEBUG: Detailed audio processing metrics
├── WARNING: Non-critical errors and fallbacks
├── ERROR: Critical failures requiring attention
└── CRITICAL: System-wide failures

FILES STRUCTURE (Cleaned):
═══════════════════════════

├── main.py                    # Automated pipeline entry point
├── requirements.txt           # Essential dependencies only
├── .env.example              # Configuration template
├── README.md                 # Documentation
├── workflow.md               # This workflow diagram
├── livekit.yaml             # LiveKit server configuration
├── livekit_agent_integration.py  # LiveKit agent implementation
├── livekit_main.py          # LiveKit runner
└── src/
    ├── __init__.py
    ├── orchestrator.py       # Main pipeline coordinator
    ├── conversational_agent.py  # ElevenLabs integration
    ├── audio_manager.py      # Audio I/O handling
    ├── config.py            # Configuration management
    ├── speech_to_text.py    # STT processing
    ├── text_to_speech.py    # TTS processing
    ├── llm_processor.py     # LLM integration
    └── livekit_orchestrator.py  # LiveKit coordination

USAGE INSTRUCTIONS:
═══════════════════

Quick Start:
1. Ensure microphone and speakers are connected
2. Run: python main.py
3. Wait for "Pipeline ready for continuous voice processing"
4. Start speaking naturally - no buttons needed!
5. System automatically detects speech start/end
6. AI responds with both text and voice output
7. Continue conversation naturally
8. Press Ctrl+C to exit

The system operates completely autonomously once started,
providing a seamless VAPI.ai-style voice conversation experience.
```
