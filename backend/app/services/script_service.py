import asyncio
import logging
from typing import Optional, Dict, Any, List
from sqlalchemy.orm import Session
from app.models.entities import Script, ScriptScene, ScriptVersion, Channel, Trend, TrendAnalysis
from app.schemas.all import ScriptGenerateRequest, ScriptUpdate
from app.services.ai_gateway.router import ai_router
from app.services.prompt_registry import prompt_registry
from app.services.trend_service import trend_service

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
        cloned_style_context = ""
        if trend:
            trend_context = f"\nSource Trend Title: {trend.title}\nCategory: {trend.category}\nSource Views: {trend.view_count}"

        effective_storytelling_style = req.storytelling_style
        tone_lower = (req.tone or "").strip().lower()
        tone_directive = ""

        if tone_lower == "story mode":
            effective_storytelling_style = "Narrative Story Arc"
            tone_directive = (
                "\nMODE DIRECTIVE — STORY MODE:\n"
                "- Write the entire video as a compelling, character-driven narrative story rather than a generic explainer or listicle.\n"
                "- Structure the scenes chronologically through a clear story arc: (1) Setup & relatable protagonist in a vivid environment, "
                "(2) Inciting incident / problem, (3) Rising conflict & escalating stakes, (4) Turning point / climax, (5) Resolution & takeaway.\n"
                "- Give every scene specific character actions, expressive reactions, environmental storytelling, and dynamic camera movements."
            )
        elif tone_lower == "clone":
            effective_storytelling_style = "Cloned Source Presentation"
            if trend:
                analysis = db.query(TrendAnalysis).filter(TrendAnalysis.trend_id == trend.id).first()
                if not analysis:
                    try:
                        analysis = await trend_service.analyze_trend(trend.id, db)
                    except Exception as e:
                        logger.warning(f"Could not auto-analyze trend {trend.id} for Clone mode: {e}")
                        db.rollback()
                        analysis = db.query(TrendAnalysis).filter(TrendAnalysis.trend_id == trend.id).first()
                if analysis:
                    cloned_style_context = (
                        f"\nCLONED SOURCE BLUEPRINT (from '{trend.title}' by {trend.channel_title}):\n"
                        f"- Opening Hook Pattern: {analysis.hook_analysis}\n"
                        f"- Storytelling Technique: {analysis.storytelling_technique}\n"
                        f"- Narration Style & Cadence: {analysis.narration_style}\n"
                        f"- Visual Style & Framing: {analysis.visual_style}\n"
                        f"- Content Structure: {analysis.content_structure}\n"
                        f"- Emotional Triggers: {', '.join(analysis.emotional_triggers or [])}\n"
                        f"- Engagement Strategy: {analysis.engagement_strategy}\n"
                    )
                tone_directive = (
                    "\nMODE DIRECTIVE — CLONE MODE:\n"
                    f"- Mirror the EXACT tone, pacing, sentence cadence, hook structure, visual framing, and presentation style of '{trend.title}' by {trend.channel_title}.\n"
                    "- Match the source video's rhythm and structural beats in every scene while adapting the content to the requested topic and language."
                    f"{cloned_style_context}"
                )
            else:
                tone_directive = (
                    "\nMODE DIRECTIVE — CLONE MODE:\n"
                    "- Mirror the exact tone, pacing, sentence cadence, hook structure, and presentation style described in the topic or custom instructions."
                )

        topic = req.topic or (trend.title if trend else "AI Creator Intelligence")
        import re
        trend_lang = (trend.language if trend and trend.language else "").strip().lower()
        req_lang = (req.language or "en").strip().lower()
        has_malayalam_chars = bool(re.search(r'[\u0D00-\u0D7F]', f"{topic} {req.custom_instructions or ''}"))
        is_malayalam = (
            req_lang in ("ml", "ml-in", "malayalam")
            or trend_lang in ("ml", "ml-in", "malayalam")
            or has_malayalam_chars
        )
        effective_language = "ml" if is_malayalam else (req.language or "en")
        language_instruction = (
            "Language: Malayalam (ml-IN). CRITICAL: Write title, opening_hook, introduction, ending, "
            "and every scene's narration and on_screen_text in natural, engaging Malayalam script (മലയാളം). "
            "Keep visual_description in English for the video renderer."
            if is_malayalam
            else f"Language: {effective_language}"
        )

        dur_str = (req.target_duration or "60 sec").lower()
        target_secs = 60
        if "min" in dur_str:
            try:
                target_secs = int(float(dur_str.split("min")[0].strip()) * 60)
            except Exception:
                target_secs = 300
        elif "sec" in dur_str:
            try:
                target_secs = int(float(dur_str.split("sec")[0].strip()))
            except Exception:
                target_secs = 60

        recommended_scenes = max(4, min(16, round(target_secs / 40))) if target_secs >= 180 else max(3, round(target_secs / 12))
        words_per_scene = "90-130 words (approx 35-45 seconds of narration)" if target_secs >= 180 else "25-40 words"

        # Resolve dynamic Markdown prompts from Prompt Registry
        pres_key = "presentation_shorts_reels" if (req.video_format or "").lower() == "shorts" else "presentation_youtube_longform"
        presentation_block = prompt_registry.render_prompt(
            db, pres_key, {"topic": topic, "target_duration": req.target_duration}
        )
        if "news" in f"{topic} {req.custom_instructions or ''}".lower() or "open source" in f"{topic} {req.custom_instructions or ''}".lower():
            news_block = prompt_registry.render_prompt(db, "presentation_ai_daily_news", {"topic": topic})
            if news_block:
                presentation_block = f"{presentation_block}\n\n{news_block}"

        hook_lower = (req.hook_style or "").lower()
        hook_key = (
            "hook_pattern_interrupt" if "interrupt" in hook_lower
            else "hook_story_cold_open" if "story" in hook_lower
            else "hook_curiosity_gap"
        )
        hook_block = prompt_registry.render_prompt(db, hook_key, {"topic": topic})

        tone_key_map = {
            "story mode": "tone_story_mode",
            "clone": "tone_clone",
            "cinematic & authoritative": "tone_cinematic",
            "high-energy fast paced": "tone_high_energy",
            "documentary explainer": "tone_documentary",
            "technical deep-dive": "tone_technical",
        }
        tone_key = tone_key_map.get(tone_lower)
        if tone_key and tone_lower not in ("story mode", "clone"):
            tone_directive = prompt_registry.render_prompt(db, tone_key, {"topic": topic})
        elif tone_lower == "story mode":
            tone_directive = prompt_registry.render_prompt(db, "tone_story_mode", {"topic": topic}, fallback=tone_directive)
        elif tone_lower == "clone" and trend:
            tone_directive = prompt_registry.render_prompt(
                db,
                "tone_clone",
                {
                    "source_title": trend.title,
                    "source_channel": trend.channel_title,
                    "cloned_blueprint": cloned_style_context or "Mirror the source video's exact pacing, tone, and framing.",
                },
                fallback=tone_directive,
            )

        prompt = prompt_registry.render_prompt(
            db,
            "script_master_system",
            {
                "topic": topic,
                "target_platform": req.target_platform,
                "video_format": req.video_format,
                "target_duration": req.target_duration,
                "target_secs": target_secs,
                "language_instruction": language_instruction,
                "tone": req.tone,
                "storytelling_style": effective_storytelling_style,
                "hook_style": req.hook_style,
                "call_to_action": req.call_to_action,
                "channel_context": channel_context,
                "trend_context": trend_context,
                "presentation_block": presentation_block,
                "hook_block": hook_block,
                "tone_directive": tone_directive,
                "custom_instructions": req.custom_instructions or "Engaging, technical, cinematic, zero-fluff",
                "recommended_scenes": recommended_scenes,
                "words_per_scene": words_per_scene,
            },
        )

        resp = await ai_router.route_llm(prompt, task="script_generation", options={"timeout": 180.0})
        data = resp.structured_data or {}

        default_theme = {
            "palette": "Warm sky blue, crisp white ink outlines, vibrant accent highlights",
            "character_design": "Expressive 2D stick-figure / cartoon characters with consistent outfits across all scenes",
            "world_style": "Clean 2D illustrated storytelling world",
            "lighting": "Clear balanced daylight with subtle ambient depth",
            "typography": "Bold high-contrast kinetic sans-serif",
        }
        master_theme = data.get("master_theme") or default_theme

        script = Script(
            channel_id=req.channel_id,
            trend_id=req.trend_id,
            title=data.get("title", f"The Truth About {topic}"),
            alternative_titles=data.get("alternative_titles", [f"Deep Dive: {topic}", f"{topic} Explained"]),
            topic=topic,
            target_platform=req.target_platform,
            video_format=req.video_format,
            target_duration=req.target_duration,
            language=effective_language,
            tone=req.tone,
            storytelling_style=effective_storytelling_style,
            narration_perspective="Second / Third Person",
            hook_style=req.hook_style,
            call_to_action=req.call_to_action,
            opening_hook=data.get("opening_hook", f"What if everything you thought about {topic} was wrong?"),
            introduction=data.get("introduction", f"Today we analyze the reality behind {topic} and what it means for creators."),
            ending=data.get("ending", f"The era of {topic} is just beginning. Subscribe for continuous intelligence."),
            description=data.get("description", f"An in-depth breakdown of {topic}."),
            hashtags=data.get("hashtags", [f"#{topic.split()[0]}", "#CreatorStudio", "#Tech"]),
            seo_keywords=data.get("seo_keywords", [topic.lower(), "ai intelligence", "viral strategy"]),
            master_theme=master_theme,
            status="DRAFT"
        )
        db.add(script)
        db.flush()

        # Add Scenes
        raw_scenes = data.get("scenes", [])
        if not raw_scenes:
            if is_malayalam:
                raw_scenes = [
                    {
                        "scene_number": 1,
                        "narration": f"{topic} എന്ന വിഷയത്തിന് പിന്നിലെ പ്രധാന കാര്യങ്ങൾ നമുക്ക് നോക്കാം.",
                        "visual_description": f"Dramatic cinematic cold-open establishing {topic} with high contrast studio lighting.",
                        "on_screen_text": topic[:25],
                        "transition": "Cut",
                        "estimated_duration_seconds": 6.0
                    },
                    {
                        "scene_number": 2,
                        "narration": f"{topic} വിശകലനം ചെയ്യുമ്പോൾ ഏറ്റവും പ്രധാനപ്പെട്ട മാറ്റങ്ങൾ ഇവിടെ കാണാം.",
                        "visual_description": f"Dynamic motion graphic sequence showing core data and structural mechanics of {topic}.",
                        "on_screen_text": "പ്രധാന വിശകലനം",
                        "transition": "Cross Dissolve",
                        "estimated_duration_seconds": 6.0
                    },
                    {
                        "scene_number": 3,
                        "narration": f"ഇത് പ്രയോജനകരമായെങ്കിൽ ചാനൽ സബ്സ്ക്രൈബ് ചെയ്യുക.",
                        "visual_description": f"Cinematic closing perspective with studio lighting framing {topic}.",
                        "on_screen_text": "സബ്സ്ക്രൈബ് ചെയ്യുക",
                        "transition": "Fade to Black",
                        "estimated_duration_seconds": 5.0
                    }
                ]
            else:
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
                environment=sc.get("environment") or f"Consistent {master_theme.get('world_style', '2D stage')} for scene {sc.get('scene_number', 1)}",
                action=sc.get("action") or sc.get("visual_description", "Character explains key point with animated props"),
                camera_movement=sc.get("camera_movement") or "Smooth slow dolly push-in",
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
