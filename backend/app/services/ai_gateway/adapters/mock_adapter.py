import asyncio
import json
import logging
import math
import os
import time
import wave
import struct
from pathlib import Path
from typing import Dict, Any, Optional
from PIL import Image, ImageDraw, ImageFont
from app.core.config import MEDIA_DIR
from app.services.ai_gateway.base import (
    LLMProvider, ImageProvider, VideoProvider, AudioProvider,
    ProviderHealth, LLMResponse, ImageResponse, VideoResponse, AudioResponse, ModelInfo
)

logger = logging.getLogger("creator_studio.mock_adapter")

class MockAIAdapter(LLMProvider, ImageProvider, VideoProvider, AudioProvider):
    """
    High-fidelity, deterministic Mock AI Adapter.
    Generates realistic structured responses, valid image files, and synthetic audio files
    for complete offline development, unit tests, and seamless fallback.
    """
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__("mock_ai_studio", config)
        self.default_model = "mock-studio-fast"

    async def list_models(self) -> list[ModelInfo]:
        return [
            ModelInfo(
                id="mock-studio-fast",
                display_name="Mock Studio Fast",
                description="Instant deterministic generation for local development and CI",
                provider="mock",
                is_default=True
            ),
            ModelInfo(
                id="mock-cinematic-pro",
                display_name="Mock Cinematic Pro",
                description="High-fidelity simulated storyboard and multi-scene narration",
                provider="mock",
                is_default=False
            )
        ]

    async def health_check(self) -> ProviderHealth:
        return ProviderHealth(
            status="HEALTHY",
            latency_ms=1.5,
            message="Mock AI Studio ready (Text, Image, Video, Audio synthetic engine)",
            provider_name="Mock Studio Gateway",
            capabilities=["trend-analysis", "script-generation", "prompt-refinement", "image-generation", "video-generation", "tts"],
            available_models=["mock-studio-fast", "mock-cinematic-pro"]
        )

    async def generate(self, prompt: str, system_prompt: Optional[str] = None, options: Optional[Dict[str, Any]] = None) -> LLMResponse:
        start = time.time()
        options = options or {}
        task = options.get("task", "general")
        await asyncio.sleep(0.05)  # Simulate minimal processing time

        if task == "script_generation" or (task == "general" and ("scenes" in prompt.lower() or "script" in prompt.lower())):
            structured = {
                "title": "The Autonomous AI Video Revolution: What Creators Need to Know",
                "alternative_titles": [
                    "I Let AI Direct My Entire YouTube Channel for 30 Days",
                    "Stop Editing Manually: The Rise of Agentic Video Studios",
                    "Why 2026 is the Year Human Creators Upgrade to AI Directorship"
                ],
                "opening_hook": "In the next 60 seconds, an AI agent will research a trending topic, write an 8-scene script, and direct a cinematic video. Here is the exact system making it happen.",
                "introduction": "Traditional content creation takes 40 hours a week. But what happens when you turn your production pipeline into an autonomous swarm?",
                "scenes": [
                    {
                        "scene_number": 1,
                        "narration": "Every viral video on YouTube starts with one hidden pattern that 99% of creators completely overlook.",
                        "dialogue": "",
                        "visual_description": "Extreme close-up of a holographic dashboard scanning trending curves, pulsing in vivid crimson and dark charcoal tones.",
                        "on_screen_text": "THE VIRAL ALGORITHM EXPOSED",
                        "sound_effects": "Deep bass drop swoosh, subtle digital data tick",
                        "background_music": "Tense cinematic synth swell",
                        "transition": "Glitch Cut",
                        "estimated_duration_seconds": 4.5
                    },
                    {
                        "scene_number": 2,
                        "narration": "Instead of guessing what your audience wants, automated trend engines analyze velocity, retention vectors, and emotional triggers in real time.",
                        "dialogue": "",
                        "visual_description": "Split screen showing viral video analytics on the left and automated AI decomposition cards on the right.",
                        "on_screen_text": "VELOCITY > RAW VIEWS",
                        "sound_effects": "Keyboard clicks, subtle notification chime",
                        "background_music": "Pulsing modern electronic beat",
                        "transition": "Pan Right",
                        "estimated_duration_seconds": 6.0
                    },
                    {
                        "scene_number": 3,
                        "narration": "Next comes the Script Lab. It decomposes viral structures into multi-act psychological hooks and scene-by-scene audio-visual cues.",
                        "dialogue": "",
                        "visual_description": "Smooth camera pan over a script editor where text dynamically formats into modular cinematic scenes.",
                        "on_screen_text": "STRUCTURED SCRIPT LAB",
                        "sound_effects": "Page rustle, mechanical click",
                        "background_music": "Driving tech rhythm",
                        "transition": "Zoom In",
                        "estimated_duration_seconds": 5.5
                    },
                    {
                        "scene_number": 4,
                        "narration": "Then the magic happens: scenes are routed to specialized visual models, generating 4K cinematic footage matched with studio-grade narration.",
                        "dialogue": "",
                        "visual_description": "A dark studio with rendering monitors displaying photorealistic 3D cinematic scenes stitching together seamlessly.",
                        "on_screen_text": "MULTI-MODEL GENERATION",
                        "sound_effects": "Camera shutter snap, electrical hum",
                        "background_music": "Epic uplifting chord progression",
                        "transition": "Cross Dissolve",
                        "estimated_duration_seconds": 6.5
                    },
                    {
                        "scene_number": 5,
                        "narration": "If you are ready to build the future of AI video production, clone this architecture and start creating today.",
                        "dialogue": "",
                        "visual_description": "Creator sitting before a triple-monitor workstation in a moody studio, smiling as the rendered video completes.",
                        "on_screen_text": "SUBSCRIBE & ACCESS THE BLUEPRINT",
                        "sound_effects": "Notification bell chime",
                        "background_music": "Cinematic outro fade",
                        "transition": "Fade to Black",
                        "estimated_duration_seconds": 5.0
                    }
                ],
                "ending": "The future of creation belongs to those who direct the machines. Hit subscribe for the complete source walkthrough.",
                "call_to_action": "Subscribe to stay ahead of the AI production revolution and drop a comment below.",
                "description": "Discover how AI-driven content intelligence and modular video generation are reshaping creator studios in 2026. Full architecture breakdown inside.",
                "hashtags": ["#AI", "#VideoProduction", "#ContentCreation", "#YouTubeStudio", "#TechTrends"],
                "seo_keywords": ["ai video generator", "creator intelligence", "trend discovery youtube", "automated script writing", "ffmpeg video rendering"]
            }
            content = json.dumps(structured, indent=2)

        elif task == "trend_analysis" or (task == "general" and ("hook" in prompt.lower() or "storytelling" in prompt.lower())):
            structured = {
                "hook_analysis": "The opening 3 seconds presents an intense visual pattern interrupt with a high-stakes question, arresting viewer scroll velocity and creating an immediate information gap.",
                "content_structure": {
                    "act_1": "Cold open hook + existential problem formulation (0:00 - 0:45)",
                    "act_2": "Technical deep dive with 3 concrete real-world proofs (0:45 - 6:30)",
                    "act_3": "High-urgency synthesis and actionable call-to-action (6:30 - 8:15)"
                },
                "storytelling_technique": "Hero's Journey coupled with Curiosity Escalation Loop. Each answer reveals an even larger underlying conundrum.",
                "target_audience": "Tech builders, AI practitioners, software architects, and forward-looking creators aged 20-38.",
                "emotional_triggers": ["Curiosity", "Fear of Missing Out", "Professional Empowerment", "Intellectual Awe"],
                "visual_style": "High-contrast cinematic dark UI, fast kinetic typography, dynamic code snippets, and tactile diagrams.",
                "narration_style": "Authoritative, fast-paced (165 WPM), punchy cadence with strategic micro-pauses.",
                "engagement_strategy": "Controversial question pinned in comments prompting debate on system architecture paradigms.",
                "creation_potential_score": 9.4,
                "actionable_recommendations": [
                    "Reframe the topic around 'What no one is telling you about agentic loops'",
                    "Use side-by-side terminal versus visual comparison in the first 10 seconds",
                    "Include downloadable architecture blueprint in the pinned description"
                ],
                "suggested_video_angles": [
                    "Why 90% of Autonomous Agents Fail in Production (And the 1 Architecture That Works)",
                    "I Built an End-to-End AI Video Engine in 24 Hours: Here's the Source Code",
                    "The Death of Traditional Video Production: Agentic Workflows Explained"
                ]
            }
            content = json.dumps(structured, indent=2)

        elif task == "prompt_refinement" or "refine" in prompt.lower():
            structured = {
                "original_prompt": prompt,
                "refined_prompt": f"Cinematic master shot of {prompt}. 8k resolution, photorealistic volumetric lighting, moody cyberpunk studio atmosphere, anamorphic lens flare, sharp focus on subject, detailed textures, Unreal Engine 5 render style, 35mm film grain, neutral color grading with subtle crimson accents --ar 16:9 --v 6.0",
                "camera_movement": "Slow forward dolly with subtle tilt-up",
                "lighting": "Volumetric side-rim lighting with subtle ambient fill",
                "color_palette": "Deep obsidian (#0F0F0F), titanium gray, and neon crimson highlights",
                "motion": "Fluid, natural micro-movements, cinematic 24fps motion blur",
                "negative_prompt": "blurry, low quality, oversaturated, deformed hands, cartoonish artifacts, stutter"
            }
            content = json.dumps(structured, indent=2)
        else:
            structured = {"result": "Mock generation completed successfully", "prompt": prompt}
            content = f"Mock AI Generated response for: {prompt[:100]}..."

        return LLMResponse(
            content=content,
            structured_data=structured,
            provider="mock_ai_studio",
            model="mock-gpt-4o",
            tokens_used=len(content.split()),
            latency_ms=round((time.time() - start) * 1000, 2)
        )

    async def generate_image(self, prompt: str, options: Optional[Dict[str, Any]] = None) -> ImageResponse:
        options = options or {}
        scene_num = options.get("scene_number", 1)
        width = options.get("width", 1280)
        height = options.get("height", 720)
        
        # Create deterministic synthetic image
        img = Image.new("RGB", (width, height), color=(15, 15, 15))
        draw = ImageDraw.Draw(img)
        
        # Draw background pattern and aesthetic dark studio grid
        for x in range(0, width, 80):
            draw.line([(x, 0), (x, height)], fill=(30, 30, 30), width=1)
        for y in range(0, height, 80):
            draw.line([(0, y), (width, y)], fill=(30, 30, 30), width=1)
            
        # Draw YouTube Red accent frame & badges
        draw.rectangle([40, 40, width - 40, height - 40], outline=(255, 0, 0), width=3)
        draw.rectangle([60, 60, 260, 110], fill=(255, 0, 0))
        draw.text((75, 75), f"SCENE {scene_num:02d} PREVIEW", fill=(255, 255, 255))
        
        # Draw prompt title
        display_prompt = prompt[:80] + ("..." if len(prompt) > 80 else "")
        draw.text((60, 140), f"PROMPT: {display_prompt}", fill=(240, 240, 240))
        draw.text((60, 180), "STYLE: Cinematic Photorealistic 4K", fill=(170, 170, 170))
        draw.text((60, height - 80), "CREATOR STUDIO AI // SYNTHESIS PIPELINE", fill=(100, 100, 100))

        # Save to media storage
        filename = f"gen_img_scene_{scene_num}_{int(time.time() * 1000)}.jpg"
        file_path = MEDIA_DIR / filename
        img.save(str(file_path), "JPEG", quality=90)
        
        return ImageResponse(
            image_url=f"/storage/media/{filename}",
            file_path=str(file_path),
            prompt_used=prompt,
            provider="mock_image_studio",
            model="mock-diffusion-xl"
        )

    async def generate_video(self, prompt: str, options: Optional[Dict[str, Any]] = None) -> VideoResponse:
        options = options or {}
        duration = float(options.get("duration", 5.0))
        scene_num = options.get("scene_number", 1)
        
        # Generate thumbnail image first
        img_resp = await self.generate_image(prompt, options)
        
        # Return video response pointing to media
        filename = f"gen_video_scene_{scene_num}_{int(time.time() * 1000)}.mp4"
        file_path = MEDIA_DIR / filename
        
        return VideoResponse(
            video_url=f"/storage/media/{filename}",
            file_path=str(file_path),
            duration_seconds=duration,
            provider="mock_video_studio",
            model="mock-sora-fast",
            status="COMPLETED"
        )

    async def get_job_status(self, job_id: str) -> Dict[str, Any]:
        return {"job_id": job_id, "status": "COMPLETED", "progress": 100}

    async def cancel_job(self, job_id: str) -> bool:
        return True

    async def generate_audio(self, text: str, voice_id: Optional[str] = None, options: Optional[Dict[str, Any]] = None) -> AudioResponse:
        # Create a valid synthetic WAV file with subtle modulation
        sample_rate = 22050
        duration = max(2.5, min(15.0, len(text.split()) * 0.45))
        total_samples = int(sample_rate * duration)
        
        filename = f"synth_audio_{int(time.time() * 1000)}.wav"
        file_path = MEDIA_DIR / filename
        
        with wave.open(str(file_path), 'w') as wav_file:
            wav_file.setnchannels(1)  # Mono
            wav_file.setsampwidth(2)  # 16-bit
            wav_file.setframerate(sample_rate)
            
            # Generate soft sine wave pulses to simulate speech cadence
            frames = bytearray()
            for i in range(total_samples):
                t = float(i) / sample_rate
                # Harmonic frequencies simulating vocal cord resonance
                val = 0.2 * math.sin(2 * math.pi * 180 * t) + 0.1 * math.sin(2 * math.pi * 360 * t)
                # Envelope modulation for word breaks
                envelope = 0.5 * (1 + math.sin(2 * math.pi * 4 * t))
                sample_val = int(val * envelope * 32767)
                frames.extend(struct.pack('<h', max(-32767, min(32767, sample_val))))
                
            wav_file.writeframes(frames)

        return AudioResponse(
            audio_url=f"/storage/media/{filename}",
            file_path=str(file_path),
            duration_seconds=duration,
            provider="mock_tts_studio",
            model="mock-eleven-v2"
        )
