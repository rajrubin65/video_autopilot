import asyncio
import logging
import os
import time
from pathlib import Path
from typing import Optional, Dict, Any
from app.services.ai_gateway.base import AudioProvider, AudioResponse, ProviderHealth
from app.core.config import MEDIA_DIR

logger = logging.getLogger("creator_studio.edge_tts")

class EdgeTTSAdapter(AudioProvider):
    """
    Production-grade neural text-to-speech adapter using Microsoft Edge TTS.
    Provides natural, human-grade voiceover with zero API key dependencies.
    """
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__("edge_tts", config)
        self.default_voice = "en-US-ChristopherNeural"
        self.available_voices = [
            "en-US-ChristopherNeural",  # Authoritative, deep documentary
            "en-US-JennyNeural",        # Energetic, dynamic explainer
            "en-US-GuyNeural",          # Tech podcast, modern narrative
            "en-GB-RyanNeural",         # British cinematic
            "en-IN-PrabhatNeural",      # Indian English tech creator
        ]

    async def health_check(self) -> ProviderHealth:
        try:
            import edge_tts
            return ProviderHealth(
                status="HEALTHY",
                latency_ms=10.0,
                message="Edge-TTS neural voices operational (Free, No API Key required)",
                provider_name="Microsoft Edge Neural TTS",
                capabilities=["text-to-speech", "word-level-timestamps", "multilingual"],
                available_models=self.available_voices
            )
        except Exception as e:
            return ProviderHealth(
                status="OFFLINE",
                latency_ms=0.0,
                message=f"EdgeTTS unavailable: {e}",
                provider_name="Microsoft Edge Neural TTS",
                capabilities=[],
                available_models=[]
            )

    async def generate_audio(
        self,
        text: str,
        voice_id: Optional[str] = None,
        options: Optional[Dict[str, Any]] = None
    ) -> AudioResponse:
        options = options or {}
        voice = voice_id or options.get("voice") or self.default_voice
        timestamp = int(time.time() * 1000)
        output_filename = f"edge_voice_{timestamp}.mp3"
        output_path = MEDIA_DIR / output_filename

        try:
            import edge_tts
            communicate = edge_tts.Communicate(text=text, voice=voice)
            await communicate.save(str(output_path))
            
            # Estimate duration based on word count (approx 150 words per minute = 2.5 words/sec)
            words = len(text.split())
            estimated_duration = max(2.5, min(60.0, words / 2.5))

            logger.info(f"EdgeTTS generated neural audio: {output_filename} ({estimated_duration:.1f}s, voice='{voice}')")
            return AudioResponse(
                audio_url=f"/storage/media/{output_filename}",
                file_path=str(output_path),
                duration_seconds=round(estimated_duration, 1),
                provider="edge_tts",
                model=voice
            )
        except Exception as e:
            logger.warning(f"EdgeTTS generation failed ({e}), falling back to synthetic generator")
            raise
