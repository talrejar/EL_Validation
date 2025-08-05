"""
VAD (Voice Activity Detection) demonstration script for ElevenLabs Conversational AI.
This script shows real-time VAD monitoring capabilities.
"""
import asyncio
import sys
import time
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent / 'src'))

from src.config import load_config
from src.orchestrator import VoiceAIOrchestrator
from loguru import logger

class VADMonitor:
    """Real-time VAD monitoring utility."""
    
    def __init__(self):
        self.config = load_config()
        self.orchestrator = VoiceAIOrchestrator(self.config)
        self.monitoring = False
        
    async def start_monitoring(self, duration: int = 60):
        """
        Start VAD monitoring for a specified duration.
        
        Args:
            duration: Monitoring duration in seconds (default 60)
        """
        print("🎤 Starting VAD Monitoring...")
        print("=" * 50)
        
        # Start conversation session
        if not await self.orchestrator.start_conversation_session():
            print("❌ Failed to start conversation session")
            return
        
        # Set up custom VAD callbacks for monitoring
        self.orchestrator.agent.on_vad_change = self._on_vad_change
        self.orchestrator.agent.on_speaking_start = self._on_speaking_start
        self.orchestrator.agent.on_speaking_end = self._on_speaking_end
        
        print("✅ VAD monitoring active")
        print("🗣️  Start speaking to see real-time VAD detection")
        print(f"⏱️  Monitoring for {duration} seconds...")
        print("📊 VAD Score | Speaking | Status")
        print("-" * 50)
        
        self.monitoring = True
        start_time = time.time()
        
        # Monitor for specified duration
        try:
            # Start response listener
            response_task = asyncio.create_task(self._listen_for_responses())
            
            # Wait for duration
            await asyncio.sleep(duration)
            
        except KeyboardInterrupt:
            print("\n🛑 Monitoring stopped by user")
        finally:
            self.monitoring = False
            response_task.cancel()
            await self.orchestrator.stop_conversation()
            
        print("\n📈 VAD Monitoring Summary:")
        vad_status = self.orchestrator.get_vad_status()
        print(f"Final VAD Score: {vad_status['current_score']:.2f}")
        print(f"Average VAD Score: {vad_status['average_score']:.2f}")
        print(f"Current Threshold: {vad_status['threshold']}")
        print(f"Speaking Status: {'🗣️  Speaking' if vad_status['is_speaking'] else '🤐 Silent'}")
    
    async def _listen_for_responses(self):
        """Listen for agent responses during monitoring."""
        try:
            async for response in self.orchestrator.agent.listen_for_responses():
                if not self.monitoring:
                    break
        except Exception as e:
            logger.error(f"Error in response listener: {e}")
    
    def _on_vad_change(self, vad_score: float, is_speaking: bool):
        """Handle VAD score changes with real-time display."""
        if self.monitoring:
            status = "🗣️  SPEAKING " if is_speaking else "🤐 Silent   "
            bar_length = int(vad_score * 20)  # Scale to 20 chars
            bar = "█" * bar_length + "░" * (20 - bar_length)
            
            # Print with carriage return to overwrite previous line
            print(f"\r{vad_score:6.2f}   |    {status} | {bar}", end="", flush=True)
    
    def _on_speaking_start(self, vad_score: float):
        """Handle speaking start events."""
        print(f"\n🎙️  SPEECH DETECTED! (VAD: {vad_score:.2f})")
        
    def _on_speaking_end(self, vad_score: float):
        """Handle speaking end events."""
        print(f"\n🔇 Speech ended (VAD: {vad_score:.2f})")

async def main():
    """Main VAD monitoring function."""
    print("🎙️  ElevenLabs VAD (Voice Activity Detection) Monitor")
    print("=" * 60)
    
    monitor = VADMonitor()
    
    # Configuration options
    print("\nConfiguration Options:")
    print("1. Default monitoring (60 seconds)")
    print("2. Custom duration")
    print("3. Adjust VAD threshold")
    print("4. Exit")
    
    choice = input("\nSelect option (1-4): ").strip()
    
    try:
        if choice == "1":
            await monitor.start_monitoring(60)
            
        elif choice == "2":
            try:
                duration = int(input("Enter monitoring duration (seconds): "))
                await monitor.start_monitoring(duration)
            except ValueError:
                print("❌ Invalid duration. Using default 60 seconds.")
                await monitor.start_monitoring(60)
                
        elif choice == "3":
            try:
                threshold = float(input("Enter VAD threshold (0.0-1.0, default 0.5): "))
                if 0.0 <= threshold <= 1.0:
                    monitor.orchestrator.set_vad_threshold(threshold)
                    print(f"✅ VAD threshold set to {threshold}")
                    await monitor.start_monitoring(60)
                else:
                    print("❌ Threshold must be between 0.0 and 1.0")
            except ValueError:
                print("❌ Invalid threshold value")
                
        elif choice == "4":
            print("👋 Goodbye!")
            return
            
        else:
            print("❌ Invalid option")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
