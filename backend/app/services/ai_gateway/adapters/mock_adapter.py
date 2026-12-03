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
            import re
            # Extract actual topic and language from prompt so fallback NEVER leaks unrelated topics
            topic_match = re.search(r'^Topic:\s*(.+)$', prompt, re.MULTILINE | re.IGNORECASE)
            extracted_topic = topic_match.group(1).strip() if topic_match else "Modern Creator Strategy"
            is_ml = (
                "malayalam" in prompt.lower()
                or "ml-in" in prompt.lower()
                or bool(re.search(r'[\u0D00-\u0D7F]', prompt))
            )

            if is_ml:
                structured = {
                    "title": f"{extracted_topic} — സമ്പൂർണ്ണ വീഡിയോ സ്ക്രിപ്റ്റ്",
                    "alternative_titles": [
                        f"{extracted_topic}: അറിയേണ്ട പ്രധാന കാര്യങ്ങൾ",
                        f"{extracted_topic} — പുതിയ കാഴ്ചപ്പാട്"
                    ],
                    "opening_hook": f"{extracted_topic} എന്ന വിഷയത്തെക്കുറിച്ച് നിങ്ങൾ ഇതുവരെ ശ്രദ്ധിക്കാത്ത ഏറ്റവും പ്രധാനപ്പെട്ട കാര്യമാണ് ഈ വീഡിയോയിൽ പറയുന്നത്.",
                    "introduction": f"നമുക്ക് {extracted_topic} വിശദമായി പരിശോധിക്കാം. തുടക്കം മുതൽ അവസാനം വരെ ശ്രദ്ധയോടെ കാണുക.",
                    "scenes": [
                        {
                            "scene_number": 1,
                            "narration": f"{extracted_topic} എന്നതിന്റെ തുടക്കം വളരെ രസകരമാണ്. ഇതാണ് ഈ കഥയുടെയും വിഷയത്തിന്റെയും പ്രധാന അടിത്തറ.",
                            "dialogue": "",
                            "visual_description": f"Opening establishing scene illustrating {extracted_topic} with clear focal composition and smooth camera push-in.",
                            "on_screen_text": extracted_topic[:32],
                            "sound_effects": "Gentle whoosh, soft chime",
                            "background_music": "Warm engaging ambient underscore",
                            "transition": "Cut",
                            "estimated_duration_seconds": 6.0
                        },
                        {
                            "scene_number": 2,
                            "narration": f"ഇനി {extracted_topic} സംബന്ധിച്ച പ്രധാന വഴിത്തിരിവ് എന്താണെന്ന് നമുക്ക് നോക്കാം. ഓരോ ചെറിയ കാര്യവും ഇവിടെ നിർണ്ണായകമാണ്.",
                            "dialogue": "",
                            "visual_description": f"Mid-scene visual progression highlighting the core conflict or key details of {extracted_topic}.",
                            "on_screen_text": "പ്രധാന വഴിത്തിരിവ്",
                            "sound_effects": "Subtle tension swell",
                            "background_music": "Storytelling pulse",
                            "transition": "Cross Dissolve",
                            "estimated_duration_seconds": 6.0
                        },
                        {
                            "scene_number": 3,
                            "narration": f"{extracted_topic} നമ്മളെ പഠിപ്പിക്കുന്ന ഏറ്റവും വലിയ പാഠം കൃത്യമായ തിരിച്ചറിവും ശ്രദ്ധയുമാണ്.",
                            "dialogue": "",
                            "visual_description": f"Visual climax and key takeaway card summarizing the core message of {extracted_topic}.",
                            "on_screen_text": "പ്രധാന സന്ദേശം",
                            "sound_effects": "Bright accent chime",
                            "background_music": "Uplifting melodic bed",
                            "transition": "Cross Dissolve",
                            "estimated_duration_seconds": 6.0
                        },
                        {
                            "scene_number": 4,
                            "narration": f"ഈ ആശയം നിത്യജീവിതത്തിലും ചിന്തകളിലും വലിയ മാറ്റങ്ങൾ കൊണ്ടുവരാൻ സഹായിക്കും.",
                            "dialogue": "",
                            "visual_description": f"Practical reflection scene showing positive outcome related to {extracted_topic}.",
                            "on_screen_text": "നിത്യജീവിത പാഠം",
                            "sound_effects": "Soft paper flip",
                            "background_music": "Warm acoustic resolve",
                            "transition": "Cross Dissolve",
                            "estimated_duration_seconds": 5.5
                        },
                        {
                            "scene_number": 5,
                            "narration": f"{extracted_topic} കുറിച്ചുള്ള ഈ വീഡിയോ ഇഷ്ടമായെങ്കിൽ ലൈക് ചെയ്യാനും ചാനൽ സബ്സ്ക്രൈബ് ചെയ്യാനും മറക്കരുത്.",
                            "dialogue": "",
                            "visual_description": f"Closing presenter card and subscribe callout for {extracted_topic}.",
                            "on_screen_text": "സബ്സ്ക്രൈബ് ചെയ്യുക",
                            "sound_effects": "Notification chime",
                            "background_music": "Clean outro fade",
                            "transition": "Fade to White",
                            "estimated_duration_seconds": 5.5
                        }
                    ],
                    "ending": f"{extracted_topic} — കൂടുതൽ നല്ല വീഡിയോകൾക്കായി ഞങ്ങളുടെ ചാനൽ പിന്തുടരുക.",
                    "call_to_action": "വീഡിയോ ഇഷ്ടമായെങ്കിൽ ലൈക് ചെയ്ത് കമന്റ് രേഖപ്പെടുത്തുക.",
                    "description": f"{extracted_topic} — പൂർണ്ണമായ മലയാളം വീഡിയോ വിവരണം.",
                    "hashtags": ["#Malayalam", "#Story", "#CreatorStudio"],
                    "seo_keywords": [extracted_topic, "malayalam video", "malayalam story"]
                }
            else:
                structured = {
                    "title": f"{extracted_topic}: Complete Breakdown",
                    "alternative_titles": [
                        f"Why {extracted_topic} Matters Right Now",
                        f"The Real Story Behind {extracted_topic}"
                    ],
                    "opening_hook": f"Here is the surprising reality behind {extracted_topic} that most people miss at first glance.",
                    "introduction": f"Today we break down {extracted_topic} step by step, from the opening premise to the final takeaway.",
                    "scenes": [
                        {
                            "scene_number": 1,
                            "narration": f"To understand {extracted_topic}, we have to start with the core hook that drives the entire story.",
                            "dialogue": "",
                            "visual_description": f"Establishing visual frame introducing {extracted_topic} with clean typography and smooth motion.",
                            "on_screen_text": extracted_topic[:32].upper(),
                            "sound_effects": "Clean whoosh, subtle chime",
                            "background_music": "Modern editorial pulse",
                            "transition": "Cut",
                            "estimated_duration_seconds": 5.5
                        },
                        {
                            "scene_number": 2,
                            "narration": f"As we look closer at {extracted_topic}, the key turning point becomes immediately clear.",
                            "dialogue": "",
                            "visual_description": f"Dynamic illustration of the central mechanism and turning point in {extracted_topic}.",
                            "on_screen_text": "KEY TURNING POINT",
                            "sound_effects": "Subtle click, rising synth",
                            "background_music": "Driving storytelling beat",
                            "transition": "Cross Dissolve",
                            "estimated_duration_seconds": 5.5
                        },
                        {
                            "scene_number": 3,
                            "narration": f"This is the central insight of {extracted_topic} that changes how you look at the entire subject.",
                            "dialogue": "",
                            "visual_description": f"Focused visual highlight emphasizing the core insight of {extracted_topic}.",
                            "on_screen_text": "CORE INSIGHT",
                            "sound_effects": "Accent chime",
                            "background_music": "Uplifting melodic underscore",
                            "transition": "Cross Dissolve",
                            "estimated_duration_seconds": 5.5
                        },
                        {
                            "scene_number": 4,
                            "narration": f"Applying the lessons from {extracted_topic} leads to sharper decisions and better outcomes.",
                            "dialogue": "",
                            "visual_description": f"Practical takeaway visualization for {extracted_topic}.",
                            "on_screen_text": "PRACTICAL TAKEAWAY",
                            "sound_effects": "Soft transition sweep",
                            "background_music": "Warm modern resolve",
                            "transition": "Cross Dissolve",
                            "estimated_duration_seconds": 5.0
                        },
                        {
                            "scene_number": 5,
                            "narration": f"If you enjoyed this breakdown of {extracted_topic}, subscribe and share your thoughts in the comments.",
                            "dialogue": "",
                            "visual_description": f"Closing presenter card and subscribe callout for {extracted_topic}.",
                            "on_screen_text": "SUBSCRIBE & COMMENT",
                            "sound_effects": "Notification bell chime",
                            "background_music": "Clean outro fade",
                            "transition": "Fade to White",
                            "estimated_duration_seconds": 5.0
                        }
                    ],
                    "ending": f"Thanks for watching this deep dive into {extracted_topic}. Subscribe for more.",
                    "call_to_action": "Subscribe and comment your thoughts below.",
                    "description": f"A complete breakdown of {extracted_topic}.",
                    "hashtags": ["#CreatorStudio", "#DeepDive", "#Explainer"],
                    "seo_keywords": [extracted_topic.lower(), "explainer", "breakdown"]
                }
            content = json.dumps(structured, indent=2, ensure_ascii=False)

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
        scene_num = int(options.get("scene_number", 1))
        total_scenes = int(options.get("total_scenes", 3))
        subtitle_text = options.get("subtitle_text")
        aspect_ratio = options.get("aspect_ratio", "16:9")
        title = options.get("title", "Video Presentation")

        from app.services.media.puppet_video_renderer import puppet_video_renderer
        file_path_str = await puppet_video_renderer.render_scene_still(
            prompt=prompt,
            scene_number=scene_num,
            total_scenes=total_scenes,
            subtitle_text=subtitle_text,
            aspect_ratio=aspect_ratio,
            title=title
        )
        filename = Path(file_path_str).name
        
        return ImageResponse(
            image_url=f"/storage/media/{filename}",
            file_path=file_path_str,
            prompt_used=prompt,
            provider="papermorph_puppet_studio",
            model="papermorph-vector-v2"
        )

    async def generate_video(self, prompt: str, options: Optional[Dict[str, Any]] = None) -> VideoResponse:
        options = options or {}
        duration = float(options.get("duration", 4.0))
        scene_num = int(options.get("scene_number", 1))
        total_scenes = int(options.get("total_scenes", 1))
        subtitle_text = options.get("subtitle_text")
        aspect_ratio = options.get("aspect_ratio", "16:9")
        title = options.get("title", "Video Presentation")

        from app.services.media.puppet_video_renderer import puppet_video_renderer
        mp4_path, thumb_path = await puppet_video_renderer.render_scene_clip(
            prompt=prompt,
            scene_number=scene_num,
            total_scenes=total_scenes,
            subtitle_text=subtitle_text,
            duration=duration,
            aspect_ratio=aspect_ratio,
            title=title
        )
        filename = Path(mp4_path).name

        return VideoResponse(
            video_url=f"/storage/media/{filename}",
            file_path=mp4_path,
            duration_seconds=duration,
            provider="papermorph_puppet_studio",
            model="papermorph-actor-v2",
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
