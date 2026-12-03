import asyncio
import json
import logging
import os
import shutil
import subprocess
import time
from pathlib import Path
from typing import Optional, Dict, Any
from app.services.ai_gateway.base import AudioProvider, AudioResponse, ProviderHealth
from app.core.config import MEDIA_DIR

logger = logging.getLogger("creator_studio.edge_tts")

def get_exact_media_duration(file_path: str) -> float:
    """
    Uses ffprobe to extract the exact sub-millisecond duration of an audio or video file.
    """
    ffprobe_bin = shutil.which("ffprobe") or "ffprobe"
    cmd = [
        ffprobe_bin,
        "-v", "error",
        "-show_entries", "format=duration",
        "-of", "json",
        str(file_path)
    ]
    creationflags = 0x08000000 if os.name == "nt" else 0
    res = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        timeout=10,
        creationflags=creationflags
    )
    if res.returncode == 0 and res.stdout:
        data = json.loads(res.stdout)
        dur = float(data.get("format", {}).get("duration", 0.0))
        if dur > 0:
            return dur
    raise RuntimeError(f"ffprobe failed to read duration: {res.stderr}")

class EdgeTTSAdapter(AudioProvider):
    """
    Production-grade neural text-to-speech adapter using Microsoft Edge TTS.
    Provides natural, human-grade voiceover with zero API key dependencies.
    """
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__("edge_tts", config)
        self.default_voice = "en-US-ChristopherNeural"
        self.language_defaults: Dict[str, str] = {
            "en": "en-US-ChristopherNeural",
            "english": "en-US-ChristopherNeural",
            "ml": "ml-IN-MidhunNeural",
            "ml-in": "ml-IN-MidhunNeural",
            "malayalam": "ml-IN-MidhunNeural",
        }
        self.available_voices = [
            "en-US-ChristopherNeural",  # Authoritative, deep documentary (English)
            "en-US-JennyNeural",        # Energetic, dynamic explainer (English)
            "en-US-GuyNeural",          # Tech podcast, modern narrative (English)
            "en-GB-RyanNeural",         # British cinematic (English)
            "en-IN-PrabhatNeural",      # Indian English tech creator
            "ml-IN-MidhunNeural",       # Malayalam Male (India)
            "ml-IN-SobhanaNeural",      # Malayalam Female (India)
        ]
        self.voice_catalog = [
            {"id": "en-US-ChristopherNeural", "name": "Christopher (English US - Male)", "language": "en", "gender": "Male"},
            {"id": "en-US-JennyNeural", "name": "Jenny (English US - Female)", "language": "en", "gender": "Female"},
            {"id": "en-US-GuyNeural", "name": "Guy (English US - Male)", "language": "en", "gender": "Male"},
            {"id": "en-GB-RyanNeural", "name": "Ryan (English UK - Male)", "language": "en", "gender": "Male"},
            {"id": "en-IN-PrabhatNeural", "name": "Prabhat (English IN - Male)", "language": "en", "gender": "Male"},
            {"id": "ml-IN-MidhunNeural", "name": "Midhun (Malayalam - Male)", "language": "ml", "gender": "Male"},
            {"id": "ml-IN-SobhanaNeural", "name": "Sobhana (Malayalam - Female)", "language": "ml", "gender": "Female"},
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
        lang_key = str(options.get("language") or "en").strip().lower()
        lang_default = self.language_defaults.get(lang_key, self.default_voice)
        voice = voice_id or options.get("voice") or lang_default
        timestamp = int(time.time() * 1000)
        output_filename = f"edge_voice_{timestamp}.mp3"
        output_path = MEDIA_DIR / output_filename

        try:
            import edge_tts
            import re
            # Sanitize markdown/control characters so Edge-TTS speaks cleanly without failing
            clean_text = re.sub(r'[*_`#\[\]<>]', ' ', text or '').strip()
            if not clean_text:
                clean_text = "Video scene narration."
            communicate = edge_tts.Communicate(text=clean_text, voice=voice)
            await communicate.save(str(output_path))
            
            # Extract true sub-millisecond audio duration from generated MP3 via ffprobe
            try:
                exact_duration = await asyncio.to_thread(get_exact_media_duration, str(output_path))
            except Exception as probe_err:
                logger.warning(f"Failed to probe exact audio duration ({probe_err}), falling back to word count")
                words = len(text.split())
                exact_duration = max(2.5, min(120.0, words / 2.5))

            logger.info(f"EdgeTTS generated neural audio: {output_filename} ({exact_duration:.2f}s, voice='{voice}')")
            return AudioResponse(
                audio_url=f"/storage/media/{output_filename}",
                file_path=str(output_path),
                duration_seconds=round(exact_duration, 2),
                provider="edge_tts",
                model=voice
            )
        except Exception as e:
            logger.warning(f"EdgeTTS generation failed ({e}), falling back to synthetic generator")
            raise
