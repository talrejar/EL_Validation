#!/usr/bin/env python3
"""
LiveKit-based Voice AI Helpdesk System - Main Entry Point
Integrates OpenAI 4o (STT) + LiveKit (Orchestration) + ElevenLabs (TTS)
"""

import asyncio
import signal
import sys
from pathlib import Path
from loguru import logger

# Add src to Python path
sys.path.append(str(Path(__file__).parent / "src"))

from src.config import config
from src.livekit_orchestrator import LiveKitVoiceOrchestrator


class VoiceHelpdesk:
    """Main application class for the LiveKit-based Voice AI Helpdesk."""
    
    def __init__(self):
        self.orchestrator = None
        self.running = False
        
    async def setup(self):
        """Initialize the voice helpdesk system."""
        try:
            logger.info("🚀 Initializing LiveKit Voice AI Helpdesk System...")
            
            # Validate configuration
            self._validate_config()
            
            # Initialize orchestrator
            self.orchestrator = LiveKitVoiceOrchestrator()
            await self.orchestrator.initialize()
            
            logger.success("✅ Voice AI Helpdesk System initialized successfully!")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize system: {e}")
            return False
    
    def _validate_config(self):
        """Validate that all required configuration is present."""
        missing_keys = []
        
        if not config.openai.api_key:
            missing_keys.append("OPENAI_API_KEY")
        
        if not config.elevenlabs.api_key:
            missing_keys.append("ELEVENLABS_API_KEY")
            
        if not config.livekit.api_key:
            missing_keys.append("LIVEKIT_API_KEY")
            
        if not config.livekit.api_secret:
            missing_keys.append("LIVEKIT_API_SECRET")
        
        if missing_keys:
            raise ValueError(f"Missing required environment variables: {', '.join(missing_keys)}")
    
    async def start_interactive_session(self):
        """Start an interactive voice session."""
        if not self.orchestrator:
            logger.error("System not initialized. Call setup() first.")
            return
        
        try:
            logger.info("🎤 Starting interactive voice session...")
            logger.info("💡 Say something to begin the conversation!")
            logger.info("⏹️  Press Ctrl+C to stop")
            
            # Create a new session
            session_id = await self.orchestrator.create_session()
            
            # Start the conversation
            await self.orchestrator.start_conversation(session_id)
            
            # Keep the session running
            self.running = True
            while self.running:
                await asyncio.sleep(0.1)
                
        except KeyboardInterrupt:
            logger.info("🛑 Stopping voice session...")
            await self.stop()
        except Exception as e:
            logger.error(f"❌ Error in voice session: {e}")
            await self.stop()
    
    async def start_server_mode(self, host: str = None, port: int = None):
        """Start the system in server mode for API access."""
        if not self.orchestrator:
            logger.error("System not initialized. Call setup() first.")
            return
        
        try:
            from fastapi import FastAPI, WebSocket
            from fastapi.responses import HTMLResponse
            import uvicorn
            
            app = FastAPI(title="LiveKit Voice AI Helpdesk")
            
            @app.get("/")
            async def root():
                return {"message": "LiveKit Voice AI Helpdesk Server", "status": "running"}
            
            @app.get("/health")
            async def health_check():
                return {"status": "healthy", "orchestrator": "ready"}
            
            @app.websocket("/ws/voice")
            async def websocket_endpoint(websocket: WebSocket):
                await websocket.accept()
                try:
                    # Create session for this WebSocket connection
                    session_id = await self.orchestrator.create_session()
                    logger.info(f"🔗 New WebSocket voice session: {session_id}")
                    
                    # Handle WebSocket communication
                    while True:
                        # Wait for audio data or commands
                        data = await websocket.receive_bytes()
                        
                        # Process audio through orchestrator
                        # This would integrate with LiveKit's WebSocket handling
                        # For now, we'll use a placeholder
                        await websocket.send_json({
                            "type": "audio_received",
                            "session_id": session_id,
                            "message": "Audio processing not yet implemented in WebSocket mode"
                        })
                        
                except Exception as e:
                    logger.error(f"WebSocket error: {e}")
                    await websocket.close()
            
            @app.get("/demo", response_class=HTMLResponse)
            async def demo_page():
                return """
                <!DOCTYPE html>
                <html>
                <head>
                    <title>LiveKit Voice AI Helpdesk</title>
                    <style>
                        body { font-family: Arial, sans-serif; max-width: 800px; margin: 50px auto; padding: 20px; }
                        .status { padding: 10px; margin: 10px 0; border-radius: 5px; }
                        .ready { background-color: #d4edda; color: #155724; }
                        .info { background-color: #cce6ff; color: #0056b3; }
                        button { padding: 10px 20px; margin: 10px 5px; font-size: 16px; }
                        #output { border: 1px solid #ccc; padding: 10px; height: 200px; overflow-y: scroll; }
                    </style>
                </head>
                <body>
                    <h1>🎤 LiveKit Voice AI Helpdesk</h1>
                    <div class="status ready">✅ System Ready</div>
                    <div class="status info">
                        💡 This is the web interface for the LiveKit-based Voice AI Helpdesk system.<br>
                        🔧 Integration: OpenAI 4o (STT) + LiveKit (Orchestration) + ElevenLabs (TTS)
                    </div>
                    
                    <h3>System Information</h3>
                    <ul>
                        <li><strong>STT:</strong> OpenAI 4o Real-time API</li>
                        <li><strong>Orchestration:</strong> LiveKit Real-time Server</li>
                        <li><strong>TTS:</strong> ElevenLabs Advanced Voice Synthesis</li>
                        <li><strong>VAD:</strong> WebRTC Voice Activity Detection</li>
                    </ul>
                    
                    <h3>Quick Actions</h3>
                    <button onclick="testConnection()">Test Connection</button>
                    <button onclick="showLogs()">View Logs</button>
                    
                    <h3>Output</h3>
                    <div id="output">Ready for voice interactions...</div>
                    
                    <script>
                        function testConnection() {
                            fetch('/health')
                                .then(response => response.json())
                                .then(data => {
                                    document.getElementById('output').innerHTML += 
                                        '✅ Health Check: ' + JSON.stringify(data) + '<br>';
                                });
                        }
                        
                        function showLogs() {
                            document.getElementById('output').innerHTML += 
                                '📋 Check console logs for detailed system information<br>';
                        }
                    </script>
                </body>
                </html>
                """
            
            host = host or config.host
            port = port or config.port
            
            logger.info(f"🌐 Starting LiveKit Voice AI Helpdesk server...")
            logger.info(f"📍 Server URL: http://{host}:{port}")
            logger.info(f"🎤 WebSocket endpoint: ws://{host}:{port}/ws/voice")
            logger.info(f"🔗 Demo page: http://{host}:{port}/demo")
            
            await uvicorn.run(app, host=host, port=port)
            
        except Exception as e:
            logger.error(f"❌ Failed to start server: {e}")
    
    async def stop(self):
        """Stop the voice helpdesk system."""
        self.running = False
        
        if self.orchestrator:
            await self.orchestrator.cleanup()
        
        logger.info("🛑 Voice AI Helpdesk System stopped")


async def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description="LiveKit Voice AI Helpdesk System")
    parser.add_argument(
        "--mode",
        choices=["interactive", "server"],
        default="interactive",
        help="Run mode: interactive voice session or server mode"
    )
    parser.add_argument("--host", default=None, help="Server host (server mode only)")
    parser.add_argument("--port", type=int, default=None, help="Server port (server mode only)")
    parser.add_argument("--debug", action="store_true", help="Enable debug logging")
    
    args = parser.parse_args()
    
    # Configure logging
    if args.debug:
        logger.remove()
        logger.add(sys.stderr, level="DEBUG")
        logger.add(config.logging.file_path, level="DEBUG", rotation="10 MB")
    
    # Initialize the voice helpdesk
    helpdesk = VoiceHelpdesk()
    
    # Setup signal handlers for graceful shutdown
    def signal_handler(signum, frame):
        logger.info("🛑 Received shutdown signal...")
        asyncio.create_task(helpdesk.stop())
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    try:
        # Initialize the system
        if not await helpdesk.setup():
            logger.error("❌ Failed to initialize system")
            return 1
        
        # Run in selected mode
        if args.mode == "interactive":
            await helpdesk.start_interactive_session()
        elif args.mode == "server":
            await helpdesk.start_server_mode(args.host, args.port)
        
        return 0
        
    except KeyboardInterrupt:
        logger.info("🛑 Interrupted by user")
        return 0
    except Exception as e:
        logger.error(f"❌ Unexpected error: {e}")
        return 1
    finally:
        await helpdesk.stop()


if __name__ == "__main__":
    """Run the LiveKit Voice AI Helpdesk System."""
    try:
        exit_code = asyncio.run(main())
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n🛑 Voice AI Helpdesk System terminated by user")
        sys.exit(0)
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        sys.exit(1)
