"""
FastAPI web server for Voice AI Helpdesk System.
Provides REST API endpoints for integration with other systems.
"""
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.responses import FileResponse
from pydantic import BaseModel
import tempfile
import os
import uvicorn
from typing import Optional
from src.orchestrator import VoiceAIOrchestrator
from loguru import logger

app = FastAPI(
    title="Voice AI Helpdesk API",
    description="REST API for Voice AI Helpdesk System with speech-to-speech capabilities",
    version="1.0.0"
)

# Global orchestrator instance
orchestrator: Optional[VoiceAIOrchestrator] = None

class TextInput(BaseModel):
    text: str
    maintain_context: bool = True

class ConversationResponse(BaseModel):
    response_text: str
    audio_url: str
    intent_analysis: dict

@app.on_event("startup")
async def startup_event():
    """Initialize the orchestrator on startup."""
    global orchestrator
    try:
        orchestrator = VoiceAIOrchestrator()
        if not await orchestrator.validate_services():
            logger.error("Service validation failed during startup")
            raise Exception("Service validation failed")
        logger.info("Voice AI Helpdesk API started successfully")
    except Exception as e:
        logger.error(f"Failed to start API: {e}")
        raise

@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Voice AI Helpdesk API",
        "version": "1.0.0",
        "endpoints": [
            "/process-text",
            "/process-audio",
            "/health",
            "/conversation-history",
            "/clear-history"
        ]
    }

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    if orchestrator is None:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    # Validate all services
    is_healthy = await orchestrator.validate_services()
    
    if is_healthy:
        return {"status": "healthy", "services": "all_operational"}
    else:
        raise HTTPException(status_code=503, detail="One or more services are not available")

@app.post("/process-text", response_model=ConversationResponse)
async def process_text(input_data: TextInput):
    """Process text input and return AI response with audio."""
    if orchestrator is None:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    try:
        # Analyze intent
        intent = await orchestrator.analyze_request_intent(input_data.text)
        
        # Generate LLM response
        response_text = await orchestrator.llm_service.generate_response(
            input_data.text, 
            maintain_context=input_data.maintain_context
        )
        
        if not response_text:
            raise HTTPException(status_code=500, detail="Failed to generate response")
        
        # Generate audio
        audio_path = await orchestrator.process_text_input(input_data.text)
        if not audio_path:
            raise HTTPException(status_code=500, detail="Failed to generate audio")
        
        return ConversationResponse(
            response_text=response_text,
            audio_url=f"/download-audio/{os.path.basename(audio_path)}",
            intent_analysis=intent
        )
    
    except Exception as e:
        logger.error(f"Error processing text: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/process-audio")
async def process_audio(audio_file: UploadFile = File(...)):
    """Process audio file and return AI response."""
    if orchestrator is None:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    try:
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_file:
            content = await audio_file.read()
            temp_file.write(content)
            input_path = temp_file.name
        
        # Process voice input
        response_audio_path = await orchestrator.process_voice_input(input_path)
        
        # Clean up input file
        os.unlink(input_path)
        
        if response_audio_path:
            return FileResponse(
                response_audio_path,
                media_type="audio/wav",
                filename="response.wav"
            )
        else:
            raise HTTPException(status_code=500, detail="Failed to process audio")
    
    except Exception as e:
        logger.error(f"Error processing audio: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/download-audio/{filename}")
async def download_audio(filename: str):
    """Download generated audio file."""
    # This is a simplified implementation
    # In production, you'd want to store files securely and validate access
    file_path = f"/tmp/{filename}"
    if os.path.exists(file_path):
        return FileResponse(file_path, media_type="audio/wav")
    else:
        raise HTTPException(status_code=404, detail="Audio file not found")

@app.get("/conversation-history")
async def get_conversation_history():
    """Get current conversation history."""
    if orchestrator is None:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    history = orchestrator.llm_service.get_conversation_history()
    return {"conversation_history": history}

@app.post("/clear-history")
async def clear_conversation_history():
    """Clear conversation history."""
    if orchestrator is None:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    orchestrator.clear_conversation_history()
    return {"message": "Conversation history cleared"}

@app.get("/voices")
async def get_available_voices():
    """Get list of available ElevenLabs voices."""
    if orchestrator is None:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    try:
        voices = await orchestrator.tts_service.get_available_voices()
        return {"voices": [{"id": v.voice_id, "name": v.name} for v in voices]}
    except Exception as e:
        logger.error(f"Error getting voices: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(
        "api_server:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
