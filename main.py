#!/usr/bin/env python3
"""
Automated Voice AI Pipeline
STT → LiveKit → TTS → LLM → VAD integration for seamless voice conversations
"""

import asyncio
import logging
import signal
from src.orchestrator import VoiceAIOrchestrator

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class AutomatedVoicePipeline:
    """Main automated voice AI pipeline controller."""
    
    def __init__(self):
        self.orchestrator = VoiceAIOrchestrator()
        self.running = False
        
    async def start(self):
        """Start the automated voice pipeline."""
        logger.info("🚀 Starting Automated Voice AI Pipeline")
        logger.info("🔄 STT → LiveKit → TTS → LLM → VAD Integration")
        
        try:
            # Validate all pipeline services
            if not await self.orchestrator.validate_services():
                logger.error("❌ Pipeline service validation failed")
                return
                
            logger.info("✅ All pipeline services validated")
            
            # Initialize automated conversation session
            await self.orchestrator.start_conversation_session()
            
            # Start continuous voice processing
            logger.info("🎤 Starting automated voice processing...")
            logger.info("💡 Pipeline active - speak naturally for automated processing!")
            
            self.running = True
            await self.orchestrator.start_voice_conversation(duration_seconds=3600)  # 1 hour session
            
        except KeyboardInterrupt:
            logger.info("👋 Automated pipeline stopped by user")
        except Exception as e:
            logger.error(f"❌ Pipeline error: {e}")
            raise
        finally:
            self.running = False
            await self.cleanup()
    
    async def cleanup(self):
        """Clean up pipeline resources."""
        logger.info("🧹 Cleaning up pipeline resources...")
        if hasattr(self.orchestrator, 'cleanup'):
            await self.orchestrator.cleanup()


async def main():
    """Main entry point for automated voice pipeline."""
    pipeline = AutomatedVoicePipeline()
    
    # Handle graceful shutdown
    def signal_handler(signum, frame):
        logger.info("🛑 Shutdown signal received")
        pipeline.running = False
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    await pipeline.start()


if __name__ == "__main__":
    asyncio.run(main())
