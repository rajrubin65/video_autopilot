import logging
from typing import Any, Dict, List, Optional
from sqlalchemy.orm import Session
from app.models.entities import PromptProfile

logger = logging.getLogger("creator_studio.prompt_registry")


DEFAULT_PROMPTS: List[Dict[str, Any]] = [
    # 1. Presentation Styles
    {
        "prompt_key": "presentation_youtube_longform",
        "name": "YouTube Long-Form Presentation (16:9)",
        "category": "Presentation Styles",
        "description": "Controls how full-length 16:9 YouTube videos are structured, paced, and presented.",
        "variables": ["topic", "target_duration"],
        "template": (
            "# YouTube Long-Form Presentation Format (16:9)\n\n"
            "- **Topic**: {topic}\n"
            "- **Target Duration**: {target_duration}\n\n"
            "## Presentation Rules\n"
            "1. **Chaptered Flow**: Organize into Hook -> Context/Stakes -> Deep Breakdown Chapters -> Proof/Examples -> Verdict.\n"
            "2. **Retention Resets**: Every 45-60 seconds, introduce a visual shift, new data point, or open question.\n"
            "3. **Visual Anchors**: Pair spoken explanations with clear on-screen callouts, comparisons, and diagram cues.\n"
            "4. **Zero Fluff**: Avoid generic filler; use concrete names, numbers, and real-world implications."
        ),
    },
    {
        "prompt_key": "presentation_shorts_reels",
        "name": "Shorts & Reels Presentation (9:16)",
        "category": "Presentation Styles",
        "description": "Vertical 9:16 short-form presentation style for YouTube Shorts and Instagram Reels.",
        "variables": ["topic", "target_duration"],
        "template": (
            "# Shorts & Reels Presentation Format (9:16)\n\n"
            "- **Topic**: {topic}\n"
            "- **Target Duration**: {target_duration}\n\n"
            "## Presentation Rules\n"
            "1. **3-Second Hook**: Open immediately with a bold visual or contrarian claim—no slow intro.\n"
            "2. **Punchy Cadence**: Keep sentences short, active, and high-energy with 2-4 second visual beat changes.\n"
            "3. **On-Screen Text**: Use 2-5 word high-contrast captions per beat.\n"
            "4. **Loopable Ending**: End with a sharp takeaway that loops cleanly back to the opening hook."
        ),
    },
    {
        "prompt_key": "presentation_ai_daily_news",
        "name": "AI Daily News & Open-Source Briefing",
        "category": "Presentation Styles",
        "description": "Presentation blueprint for daily AI news roundups and open-source tool spotlights.",
        "variables": ["topic"],
        "template": (
            "# AI Daily News & Open-Source Briefing\n\n"
            "- **Briefing Focus**: {topic}\n\n"
            "## Presentation Rules\n"
            "1. **Headline First**: State the exact news event or tool name in the first sentence of each segment.\n"
            "2. **Concrete Details**: Explicitly mention repository names, capabilities, benchmarks, or real-world use cases.\n"
            "3. **Why It Matters**: End each item with a 1-sentence practical takeaway for builders and creators."
        ),
    },

    # 2. Hook Making
    {
        "prompt_key": "hook_curiosity_gap",
        "name": "Curiosity Gap Hook",
        "category": "Hook Making",
        "description": "Withholds the key reveal while raising high stakes in the first 3-5 seconds.",
        "variables": ["topic"],
        "template": (
            "# Hook Style: Curiosity Gap\n\n"
            "Craft an opening hook for **{topic}** that:\n"
            "- Opens an irresistible information gap in the very first sentence.\n"
            "- Hints at a surprising consequence or hidden mechanism without spoiling the payoff.\n"
            "- Pairs with a high-contrast visual frame and short on-screen text."
        ),
    },
    {
        "prompt_key": "hook_pattern_interrupt",
        "name": "Pattern Interrupt Hook",
        "category": "Hook Making",
        "description": "Breaks viewer scroll with a contrarian statement, bold stat, or visual shock.",
        "variables": ["topic"],
        "template": (
            "# Hook Style: Pattern Interrupt\n\n"
            "Craft an opening hook for **{topic}** that:\n"
            "- Challenges a common assumption with a sharp contrarian claim or surprising number.\n"
            "- Uses immediate camera movement and kinetic on-screen text in the first 2 seconds."
        ),
    },
    {
        "prompt_key": "hook_story_cold_open",
        "name": "In-Media-Res Story Cold Open",
        "category": "Hook Making",
        "description": "Drops the viewer straight into the middle of a tense scene or turning point.",
        "variables": ["topic"],
        "template": (
            "# Hook Style: Story Cold Open\n\n"
            "Craft an opening hook for **{topic}** that:\n"
            "- Starts right at a dramatic moment, mistake, or breakthrough.\n"
            "- Introduces the protagonist and immediate problem before rewinding to explain how it happened."
        ),
    },

    # 3. Tone & Story Modes
    {
        "prompt_key": "tone_story_mode",
        "name": "Story Mode (Narrative Arc)",
        "category": "Tone & Story Modes",
        "description": "Character-driven storytelling with setup, rising conflict, climax, and resolution.",
        "variables": ["topic"],
        "template": (
            "# Tone & Story Mode: Story Mode\n\n"
            "Write **{topic}** as a compelling, character-driven narrative story rather than a generic explainer:\n"
            "1. **Setup**: Introduce a relatable protagonist in a vivid environment.\n"
            "2. **Inciting Incident**: Present the core problem or discovery.\n"
            "3. **Rising Conflict**: Escalate stakes, obstacles, and tension across middle scenes.\n"
            "4. **Climax & Resolution**: Deliver a clear turning point and memorable takeaway.\n"
            "5. **Action & Camera**: Specify expressive character actions and dynamic camera movements per scene."
        ),
    },
    {
        "prompt_key": "tone_clone",
        "name": "Clone Mode (Mirror Source Tone & Presentation)",
        "category": "Tone & Story Modes",
        "description": "Clones the exact hook pattern, cadence, storytelling technique, and framing of a source video.",
        "variables": ["source_title", "source_channel", "cloned_blueprint"],
        "template": (
            "# Tone & Story Mode: Clone\n\n"
            "Mirror the **exact** tone, pacing, sentence cadence, hook structure, visual framing, and presentation style of:\n"
            "- **Source Video**: {source_title} ({source_channel})\n\n"
            "## Cloned Blueprint\n"
            "{cloned_blueprint}"
        ),
    },
    {
        "prompt_key": "tone_cinematic",
        "name": "Cinematic & Authoritative",
        "category": "Tone & Story Modes",
        "description": "High-conviction editorial voice with dramatic pacing and studio framing.",
        "variables": ["topic"],
        "template": (
            "# Tone: Cinematic & Authoritative\n\n"
            "Deliver **{topic}** with composed authority, vivid imagery, measured dramatic pauses, and crisp, high-conviction phrasing."
        ),
    },
    {
        "prompt_key": "tone_high_energy",
        "name": "High-Energy Fast Paced",
        "category": "Tone & Story Modes",
        "description": "Rapid, punchy, high-retention delivery suited for viral explainers and Shorts.",
        "variables": ["topic"],
        "template": (
            "# Tone: High-Energy Fast Paced\n\n"
            "Deliver **{topic}** with brisk momentum, short punchy sentences, active verbs, and rapid visual transitions."
        ),
    },
    {
        "prompt_key": "tone_documentary",
        "name": "Documentary Explainer",
        "category": "Tone & Story Modes",
        "description": "Investigative, evidence-backed storytelling that connects cause and effect.",
        "variables": ["topic"],
        "template": (
            "# Tone: Documentary Explainer\n\n"
            "Deliver **{topic}** like an investigative mini-documentary: ground every claim in evidence, timeline context, and clear cause-and-effect."
        ),
    },
    {
        "prompt_key": "tone_technical",
        "name": "Technical Deep-Dive",
        "category": "Tone & Story Modes",
        "description": "Architecture-first breakdown for engineers, builders, and power users.",
        "variables": ["topic"],
        "template": (
            "# Tone: Technical Deep-Dive\n\n"
            "Deliver **{topic}** with technical rigor: explain underlying mechanisms, trade-offs, benchmarks, and concrete implementation details."
        ),
    },

    # 4. Script Generation
    {
        "prompt_key": "script_master_system",
        "name": "Master Multi-Scene Script Generator",
        "category": "Script Generation",
        "description": "Primary Markdown prompt controlling JSON script output, scene count, duration pacing, and theme consistency.",
        "variables": [
            "topic", "target_platform", "video_format", "target_duration", "target_secs",
            "language_instruction", "tone", "storytelling_style", "hook_style",
            "call_to_action", "channel_context", "trend_context", "presentation_block",
            "hook_block", "tone_directive", "custom_instructions", "recommended_scenes", "words_per_scene"
        ],
        "template": (
            "# Master Video Script Director\n\n"
            "You are a professional video director and scriptwriter. Write a complete, high-retention video script.\n\n"
            "## Project Specifications\n"
            "- **Topic**: {topic}\n"
            "- **Target Platform**: {target_platform}\n"
            "- **Format**: {video_format}\n"
            "- **Target Duration**: {target_duration} (~{target_secs} seconds total)\n"
            "- **Language**: {language_instruction}\n"
            "- **Tone**: {tone}\n"
            "- **Storytelling Style**: {storytelling_style}\n"
            "- **Hook Style**: {hook_style}\n"
            "- **Call to Action**: {call_to_action}\n"
            "{channel_context}\n"
            "{trend_context}\n\n"
            "{presentation_block}\n\n"
            "{hook_block}\n\n"
            "{tone_directive}\n\n"
            "## Additional Instructions & Verified Source Items\n"
            "{custom_instructions}\n\n"
            "## CRITICAL OUTPUT REQUIREMENTS\n"
            "1. Output **ONLY** a valid JSON object with keys: `title`, `alternative_titles`, `opening_hook`, `introduction`, `ending`, `description`, `hashtags`, `seo_keywords`, `master_theme`, `scenes`.\n"
            "2. Generate **{recommended_scenes}** detailed scenes. Each scene MUST have **{words_per_scene}** of spoken narration so the full video matches `{target_duration}`.\n"
            "3. If verified news items, tools, or repositories are listed above, explicitly name and explain each real news story/tool in `narration` and `on_screen_text` — NEVER use generic placeholder filler.\n"
            "4. `master_theme` must be an object shared across ALL scenes with: `palette`, `character_design`, `world_style`, `lighting`, `typography`.\n"
            "5. Each scene in `scenes` must have: `scene_number`, `narration`, `environment`, `action`, `camera_movement`, `visual_description`, `on_screen_text`, `transition`, `estimated_duration_seconds`.\n"
            "6. Ensure ALL scenes strictly follow the exact same `master_theme` while varying `environment`, `action`, and `camera_movement` per scene."
        ),
    },

    # 5. Visual & Scene Direction
    {
        "prompt_key": "scene_html_director",
        "name": "2D Motion Graphics & HTML5 Scene Director",
        "category": "Visual & Scene Direction",
        "description": "Directs bespoke HTML5 Canvas/SVG 2D character and motion graphics animations per scene.",
        "variables": [
            "scene_number", "total_scenes", "clean_title", "duration", "width", "height",
            "environment", "action", "camera_movement", "spoken", "clean_sub",
            "style_name", "style_category", "style_description", "theme_block", "style_spec_block"
        ],
        "template": (
            "# 2D Motion Graphics & HTML5 Scene Director\n\n"
            "You are an expert 2D Motion Graphics & HTML5 Canvas/SVG Animator.\n"
            "Write a SINGLE self-contained HTML5 file (`<!DOCTYPE html>...</html>`) for **Scene {scene_number} of {total_scenes}**.\n\n"
            "## Scene Choreography\n"
            "- **Video Title**: {clean_title}\n"
            "- **Duration**: {duration}s | **Viewport**: EXACTLY {width}px x {height}px (`overflow: hidden`)\n"
            "- **Environment**: {environment}\n"
            "- **Action**: {action}\n"
            "- **Camera Movement**: {camera_movement}\n"
            "- **Spoken Narration**: {spoken}\n"
            "- **Subtitle Text**: {clean_sub}\n\n"
            "## Chosen Video Style: {style_name} ({style_category})\n"
            "{style_description}\n\n"
            "{theme_block}\n"
            "{style_spec_block}\n\n"
            "## Critical Animation Rules\n"
            "1. Use HTML5 `<canvas>` + `requestAnimationFrame(render)` (and/or inline animated `<svg>`) to draw bespoke 2D characters, props, and the full Environment performing the exact Action.\n"
            "2. Implement smooth `camera_movement` (`ctx.translate` / `ctx.scale` easing) and multi-layer parallax.\n"
            "3. Zero external URLs or CDN scripts.\n"
            "4. Include a clean high-contrast bottom subtitle pill showing `Subtitle Text`.\n"
            "5. Output **ONLY** raw HTML (`<!DOCTYPE html>...</html>`)."
        ),
    },
    {
        "prompt_key": "video_prompt_refinement",
        "name": "Cinematic Visual Prompt Refiner",
        "category": "Visual & Scene Direction",
        "description": "Refines raw visual prompts with camera movement, lighting, and color palette details.",
        "variables": ["prompt", "style_preset", "aspect_ratio", "mood", "camera_movement"],
        "template": (
            "# Cinematic Visual Prompt Refiner\n\n"
            "Refine the visual prompt below with specific camera movement, lighting, color palette, and motion parameters:\n"
            "- **Original Prompt**: {prompt}\n"
            "- **Style Preset**: {style_preset}\n"
            "- **Aspect Ratio**: {aspect_ratio}\n"
            "- **Mood**: {mood}\n"
            "- **Camera Movement**: {camera_movement}"
        ),
    },
    {
        "prompt_key": "video_scene_decomposition",
        "name": "Prompt-to-Video Scene Decomposer",
        "category": "Visual & Scene Direction",
        "description": "Breaks a single raw concept into synchronized multi-scene narration and visual choreography.",
        "variables": ["title", "refined_prompt", "style_preset", "aspect_ratio"],
        "template": (
            "# Prompt-to-Video Scene Decomposer\n\n"
            "Decompose this video concept into 3 to 5 cohesive animated scenes sharing one identical `master_theme`:\n"
            "- **Title**: {title}\n"
            "- **Refined Prompt**: {refined_prompt}\n"
            "- **Style Preset**: {style_preset}\n"
            "- **Aspect Ratio**: {aspect_ratio}\n\n"
            "Return JSON with `master_theme` and `scenes` (`scene_number`, `narration`, `environment`, `action`, `camera_movement`, `visual_prompt`, `subtitle_text`, `duration_seconds`, `transition`)."
        ),
    },

    # 6. Trend & Idea Intelligence
    {
        "prompt_key": "trend_viral_analysis",
        "name": "Viral Trend & Hook Deconstructor",
        "category": "Trend & Idea Intelligence",
        "description": "Analyzes a trending YouTube video for opening hook, structure, storytelling, and creator recommendations.",
        "variables": ["title", "channel_title", "view_count", "category", "format"],
        "template": (
            "# Viral Trend & Hook Deconstructor\n\n"
            "Analyze the viral strategy for this real YouTube video:\n"
            "- **Title**: {title}\n"
            "- **Channel**: {channel_title}\n"
            "- **Views**: {view_count}\n"
            "- **Category**: {category}\n"
            "- **Format**: {format}\n\n"
            "Return an in-depth JSON breakdown of `hook_analysis`, `content_structure`, `storytelling_technique`, `visual_style`, `narration_style`, `emotional_triggers`, `engagement_strategy`, `actionable_recommendations`, and `suggested_video_angles`."
        ),
    },
    {
        "prompt_key": "idea_from_trends",
        "name": "Viral Video Idea Generator",
        "category": "Trend & Idea Intelligence",
        "description": "Generates original high-CTR video titles, hooks, and tags from trending videos.",
        "variables": ["title", "channel_title", "view_count", "category"],
        "template": (
            "# Viral Video Idea Generator\n\n"
            "Generate an original, high-retention video concept inspired by this trending video:\n"
            "- **Source Title**: {title}\n"
            "- **Channel**: {channel_title}\n"
            "- **Views**: {view_count}\n"
            "- **Category**: {category}\n\n"
            "Provide an original `title`, a high-stakes `hook`, and 3 keyword `tags`."
        ),
    },
]


class _SafeDict(dict):
    def __missing__(self, key: str) -> str:
        return "{" + key + "}"


class PromptRegistry:
    """Manages built-in and user-customized Markdown prompts in SQLite."""

    def sync_defaults(self, db: Session) -> List[PromptProfile]:
        existing_by_key = {
            p.prompt_key: p
            for p in db.query(PromptProfile).filter(PromptProfile.prompt_key.isnot(None)).all()
        }
        changed = False
        for item in DEFAULT_PROMPTS:
            key = item["prompt_key"]
            if key not in existing_by_key:
                # Check if an older seed row with same name exists
                by_name = db.query(PromptProfile).filter(PromptProfile.name == item["name"]).first()
                if by_name:
                    by_name.prompt_key = key
                    by_name.category = item["category"]
                    by_name.description = item["description"]
                    by_name.default_template = item["template"]
                    by_name.variables = item["variables"]
                    by_name.is_default = True
                    by_name.is_active = True
                else:
                    db.add(PromptProfile(
                        prompt_key=key,
                        name=item["name"],
                        category=item["category"],
                        description=item["description"],
                        template=item["template"],
                        default_template=item["template"],
                        variables=item["variables"],
                        is_default=True,
                        is_active=True,
                    ))
                changed = True
            else:
                prof = existing_by_key[key]
                if not prof.default_template:
                    prof.default_template = item["template"]
                    changed = True
                if not prof.description:
                    prof.description = item["description"]
                    changed = True
        if changed:
            db.commit()
        return db.query(PromptProfile).order_by(PromptProfile.category, PromptProfile.name).all()

    def get_template(self, db: Session, prompt_key: str) -> Optional[str]:
        prof = (
            db.query(PromptProfile)
            .filter(PromptProfile.prompt_key == prompt_key, PromptProfile.is_active == True)
            .first()
        )
        if prof and prof.template:
            return prof.template
        for item in DEFAULT_PROMPTS:
            if item["prompt_key"] == prompt_key:
                return item["template"]
        return None

    def render_prompt(
        self,
        db: Optional[Session],
        prompt_key: str,
        variables: Dict[str, Any],
        fallback: str = "",
    ) -> str:
        tmpl = self.get_template(db, prompt_key) if db is not None else None
        if not tmpl:
            for item in DEFAULT_PROMPTS:
                if item["prompt_key"] == prompt_key:
                    tmpl = item["template"]
                    break
        if not tmpl:
            return fallback
        try:
            return tmpl.format_map(_SafeDict({k: ("" if v is None else v) for k, v in variables.items()}))
        except Exception as e:
            logger.warning(f"Failed rendering prompt '{prompt_key}': {e}")
            return fallback or tmpl


prompt_registry = PromptRegistry()
