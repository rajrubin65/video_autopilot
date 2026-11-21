import asyncio
import logging
from typing import Optional, Dict, Any, List
from sqlalchemy.orm import Session
from app.models.entities import Script, ScriptScene, ScriptVersion, Channel, Trend
from app.schemas.all import ScriptGenerateRequest, ScriptUpdate
from app.services.ai_gateway.router import ai_router

logger = logging.getLogger("creator_studio.script_service")

class ScriptService:
    async def generate_script(self, req: ScriptGenerateRequest, db: Session) -> Script:
        # Resolve Channel Context
        channel = None
        if req.channel_id:
            channel = db.query(Channel).filter(Channel.id == req.channel_id).first()

        # Resolve Trend Context
        trend = None
        if req.trend_id:
            trend = db.query(Trend).filter(Trend.id == req.trend_id).first()

        channel_context = ""
        if channel:
            channel_context = f"\nChannel Niche: {channel.niche}\nTone: {channel.tone}\nTarget Audience: {channel.target_audience}"

        trend_context = ""
        if trend:
            trend_context = f"\nSource Trend Title: {trend.title}\nCategory: {trend.category}\nSource Views: {trend.view_count}"

        topic = req.topic or (trend.title if trend else "AI Creator Intelligence")
        
        prompt = (
            f"You are a professional video director and scriptwriter. Write a complete, high-retention video script for:\n"
            f"Topic: {topic}\n"
            f"Target Platform: {req.target_platform}\n"
            f"Format: {req.video_format}\n"
            f"Target Duration: {req.target_duration}\n"
            f"Tone: {req.tone}\n"
            f"Storytelling Style: {req.storytelling_style}\n"
            f"Hook Style: {req.hook_style}\n"
            f"Call to Action: {req.call_to_action}\n"
            f"{channel_context}\n"
            f"{trend_context}\n"
            f"Additional Instructions: {req.custom_instructions or 'Engaging, technical, cinematic, zero-fluff'}\n\n"
            f"CRITICAL: Output ONLY a valid JSON object with keys: title, alternative_titles, opening_hook, introduction, ending, description, hashtags, seo_keywords, scenes.\n"
            f"Each scene in 'scenes' must have: scene_number, narration, visual_description, on_screen_text, transition, estimated_duration_seconds."
        )

        resp = await ai_router.route_llm(prompt, task="script_generation")
        data = resp.structured_data or {}

        script = Script(
            channel_id=req.channel_id,
            trend_id=req.trend_id,
            title=data.get("title", f"The Truth About {topic}"),
            alternative_titles=data.get("alternative_titles", [f"Deep Dive: {topic}", f"{topic} Explained"]),
            topic=topic,
            target_platform=req.target_platform,
            video_format=req.video_format,
            target_duration=req.target_duration,
            language=req.language,
            tone=req.tone,
            storytelling_style=req.storytelling_style,
            narration_perspective="Second / Third Person",
            hook_style=req.hook_style,
            call_to_action=req.call_to_action,
            opening_hook=data.get("opening_hook", f"What if everything you thought about {topic} was wrong?"),
            introduction=data.get("introduction", f"Today we analyze the reality behind {topic} and what it means for creators."),
            ending=data.get("ending", f"The era of {topic} is just beginning. Subscribe for continuous intelligence."),
            description=data.get("description", f"An in-depth breakdown of {topic}."),
            hashtags=data.get("hashtags", [f"#{topic.split()[0]}", "#CreatorStudio", "#Tech"]),
            seo_keywords=data.get("seo_keywords", [topic.lower(), "ai intelligence", "viral strategy"]),
            status="DRAFT"
        )
        db.add(script)
        db.flush()

        # Add Scenes
        raw_scenes = data.get("scenes", [])
        if not raw_scenes:
            raw_scenes = [
                {
                    "scene_number": 1,
                    "narration": f"Here is the untold reality behind {topic}.",
                    "visual_description": f"Dramatic cinematic cold-open establishing {topic} with high contrast studio lighting.",
                    "on_screen_text": topic[:25].upper(),
                    "transition": "Cut",
                    "estimated_duration_seconds": 5.0
                },
                {
                    "scene_number": 2,
                    "narration": f"When analyzing {topic}, the underlying pattern immediately reveals itself.",
                    "visual_description": f"Dynamic motion graphic sequence showing core data and structural mechanics of {topic}.",
                    "on_screen_text": "SYSTEM ANALYSIS",
                    "transition": "Cross Dissolve",
                    "estimated_duration_seconds": 6.0
                },
                {
                    "scene_number": 3,
                    "narration": f"Creators who understand {topic} will dominate the algorithm. Follow for more strategic breakdowns.",
                    "visual_description": f"Cinematic closing perspective with dark studio glow framing {topic}.",
                    "on_screen_text": "THE VERDICT",
                    "transition": "Fade to Black",
                    "estimated_duration_seconds": 5.0
                }
            ]
        for sc in raw_scenes:
            scene_obj = ScriptScene(
                script_id=script.id,
                scene_number=sc.get("scene_number", 1),
                narration=sc.get("narration", ""),
                dialogue=sc.get("dialogue", ""),
                visual_description=sc.get("visual_description", ""),
                on_screen_text=sc.get("on_screen_text", ""),
                sound_effects=sc.get("sound_effects", ""),
                background_music=sc.get("background_music", ""),
                transition=sc.get("transition", "Cut"),
                estimated_duration_seconds=float(sc.get("estimated_duration_seconds", 5.0))
            )
            db.add(scene_obj)

        # Version 1 Snapshot
        ver = ScriptVersion(
            script_id=script.id,
            version_number=1,
            content_json=data,
            notes="Initial AI Generation"
        )
        db.add(ver)

        db.commit()
        # Query fresh with scenes relationship populated
        fresh_script = db.query(Script).filter(Script.id == script.id).first()
        return fresh_script

    def update_script(self, script_id: str, update: ScriptUpdate, db: Session) -> Script:
        script = db.query(Script).filter(Script.id == script_id).first()
        if not script:
            raise ValueError(f"Script {script_id} not found")

        if update.title: script.title = update.title
        if update.opening_hook: script.opening_hook = update.opening_hook
        if update.introduction: script.introduction = update.introduction
        if update.main_content: script.main_content = update.main_content
        if update.ending: script.ending = update.ending
        if update.call_to_action: script.call_to_action = update.call_to_action

        if update.scenes:
            # Update scenes
            db.query(ScriptScene).filter(ScriptScene.script_id == script.id).delete()
            for sc in update.scenes:
                new_scene = ScriptScene(
                    script_id=script.id,
                    scene_number=sc.scene_number,
                    narration=sc.narration,
                    dialogue=sc.dialogue,
                    visual_description=sc.visual_description,
                    on_screen_text=sc.on_screen_text,
                    sound_effects=sc.sound_effects,
                    background_music=sc.background_music,
                    transition=sc.transition,
                    estimated_duration_seconds=sc.estimated_duration_seconds
                )
                db.add(new_scene)

        db.commit()
        # Query fresh with scenes relationship populated
        fresh_script = db.query(Script).filter(Script.id == script.id).first()
        return fresh_script

    def approve_script(self, script_id: str, db: Session) -> Script:
        script = db.query(Script).filter(Script.id == script_id).first()
        if not script:
            raise ValueError(f"Script {script_id} not found")
        script.status = "APPROVED"
        db.commit()
        # Query fresh with scenes relationship populated
        fresh_script = db.query(Script).filter(Script.id == script.id).first()
        return fresh_script

script_service = ScriptService()
