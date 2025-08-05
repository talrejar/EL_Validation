# 🎙️ Voice AI Helpdesk System

Welcome to your complete **end-to-end voice AI helpdesk system**! This project integrates ElevenLabs and OpenAI to create a seamless speech-to-speech AI assistant for customer support.

## 🚀 Quick Start

### 1. Get Your API Keys
- **OpenAI API Key**: Get it from [OpenAI Platform](https://platform.openai.com/api-keys)
- **ElevenLabs API Key**: Get it from [ElevenLabs Settings](https://elevenlabs.io/app/settings/api-keys)

### 2. Configure Environment
Edit the `.env` file and replace the placeholder values:
```bash
OPENAI_API_KEY=your_actual_openai_api_key_here
ELEVENLABS_API_KEY=your_actual_elevenlabs_api_key_here
```

### 3. Run the System
Choose your preferred way to run:

#### Interactive Voice Helpdesk
```bash
python main.py
```

#### Try Examples  
```bash
python examples.py
```

#### Web API Server
```bash
python api_server.py
```

## 🎯 What This System Does

1. **👂 Listen**: Records your voice input
2. **📝 Transcribe**: Converts speech to text using ElevenLabs
3. **🤖 Process**: Generates intelligent responses using OpenAI GPT
4. **🗣️ Speak**: Converts response to natural speech using ElevenLabs
5. **💭 Remember**: Maintains conversation context

## 📊 Features

- ✅ **Speech-to-Text** with ElevenLabs
- ✅ **Text-to-Speech** with natural voices
- ✅ **AI Conversations** with OpenAI GPT
- ✅ **Audio Recording & Playback**
- ✅ **Conversation Memory**
- ✅ **Intent Analysis**
- ✅ **Streaming Responses**
- ✅ **Web API Interface**
- ✅ **Multiple Voice Options**

## 🛠️ VS Code Integration

Use the built-in VS Code tasks:
- **Ctrl+Shift+P** → "Tasks: Run Task"
- Choose from available tasks:
  - Run Voice AI Helpdesk
  - Run API Server  
  - Run Examples
  - Install Dependencies

## 🧪 Testing

Run the setup validation:
```bash
python test_setup.py
```

## 📖 Need Help?

1. Check the detailed [README.md](README.md)
2. Run `python test_setup.py` to diagnose issues
3. Ensure your API keys are correctly set in `.env`
4. Verify your microphone and speakers are working

## 🎉 You're All Set!

Your voice AI helpdesk system is ready to use. Start with `python main.py` and begin talking to your AI assistant!
