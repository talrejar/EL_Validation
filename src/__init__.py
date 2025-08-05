"""
Voice AI Helpdesk System Package
"""

__version__ = "1.0.0"
__author__ = "Voice AI Team"
__description__ = "End-to-end voice AI helpdesk system using ElevenLabs and OpenAI"

from .config import load_config
from .orchestrator import VoiceAIOrchestrator

__all__ = ["load_config", "VoiceAIOrchestrator"]
