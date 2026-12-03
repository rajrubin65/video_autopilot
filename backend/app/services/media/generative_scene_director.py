import logging
import re
import urllib.request
from pathlib import Path
from typing import Optional, Dict, Any

from app.services.ai_gateway.router import ai_router
from app.services.media.opuscar_styles import opuscar_styles

logger = logging.getLogger("creator_studio.generative_scene_director")

STYLE_DOCS_DIR = Path(__file__).resolve().parent.parent.parent / "static" / "style_docs"


class GenerativeSceneDirector:
    """
    Generates custom, self-contained animated 2D HTML5/SVG/Canvas scenes
    for every script scene using the active LLM and Lemo-Opuscar style rules.
    Draws actual characters, animals, objects, props, and environments
    matching the scene's visual_prompt and narration.
    """

    def _get_style_spec_excerpt(self, slug: str) -> str:
        """Fetches & caches the Lemo-Opuscar STYLE.md excerpt for the given slug if available."""
        if not slug:
            return ""
        STYLE_DOCS_DIR.mkdir(parents=True, exist_ok=True)
        cache_file = STYLE_DOCS_DIR / f"{slug}.md"
        if cache_file.exists():
            return cache_file.read_text(encoding="utf-8")[:1500]
        try:
            url = f"https://raw.githubusercontent.com/lemomo-ai/lemo-opuscar/main/styles/{slug}/STYLE.md"
            req = urllib.request.Request(url, headers={"User-Agent": "CreatorStudio/1.0"})
            with urllib.request.urlopen(req, timeout=3.0) as resp:
                text = resp.read().decode("utf-8", errors="replace")
                cache_file.write_text(text, encoding="utf-8")
                return text[:1500]
        except Exception:
            return ""

    @staticmethod
    def _extract_html(raw: str) -> Optional[str]:
        if not raw:
            return None
        # Strip markdown ```html ... ``` fences if present
        fenced = re.findall(r"```(?:html)?\s*([\s\S]*?)\s*```", raw, re.IGNORECASE)
        candidate = fenced[0].strip() if fenced else raw.strip()
        if "<html" not in candidate.lower():
            idx = candidate.lower().find("<!doctype")
            if idx != -1:
                candidate = candidate[idx:]
        lower = candidate.lower()
        if ("<html" in lower or "<!doctype" in lower) and ("<svg" in lower or "<canvas" in lower):
            # Reject if it relies on external http images that could fail offline
            if re.search(r'<img[^>]+src=["\']https?://', lower):
                return None
            return candidate
        return None

    async def generate_scene_html(
        self,
        prompt: str,
        scene_number: int,
        total_scenes: int,
        subtitle_text: Optional[str],
        duration: float,
        speech_duration: float,
        aspect_ratio: str,
        title: str,
        narration: Optional[str],
        style_preset: str,
        master_theme: Optional[Dict[str, Any]] = None,
        environment: Optional[str] = None,
        action: Optional[str] = None,
        camera_movement: Optional[str] = None,
    ) -> Optional[str]:
        """
        Uses the active LLM to write a bespoke animated 2D HTML5 Canvas/SVG scene
        (Claude/Lemo-Opuscar render(t) style) synchronized to master_theme and
        depicting the scene's exact environment, action, and camera_movement.
        """
        is_vertical = aspect_ratio == "9:16"
        width = 720 if is_vertical else 1280
        height = 1280 if is_vertical else 720

        theme = opuscar_styles.get_style_theme(style_preset)
        style_info = theme["style"]
        slug = style_info.get("slug", "stick-explainer")
        style_spec = self._get_style_spec_excerpt(slug)

        spoken = (narration or subtitle_text or prompt or "").strip()
        clean_sub = spoken.replace("Cinematic shot", "").replace("photorealistic", "").strip()
        if len(clean_sub) > 140:
            clean_sub = clean_sub[:136] + "..."

        clean_title = (title or "").replace("Video:", "").strip()
        theme_block = (
            f"Master Theme (MUST BE IDENTICAL ACROSS ALL SCENES):\n"
            f"- Palette: {master_theme.get('palette', theme['bg'])}\n"
            f"- Character Design: {master_theme.get('character_design', 'Consistent 2D characters')}\n"
            f"- World Style: {master_theme.get('world_style', style_info.get('name'))}\n"
            f"- Lighting: {master_theme.get('lighting', 'Clean balanced studio daylight')}\n"
            f"- Typography: {master_theme.get('typography', 'Bold clean sans-serif')}\n\n"
            if master_theme
            else f"Theme Palette: bg={theme['bg']}, surface={theme['surface']}, accent={theme['accent']}, text={theme['text_primary']}\n\n"
        )

        from app.core.database import SessionLocal
        from app.services.prompt_registry import prompt_registry

        db_sess = SessionLocal()
        try:
            director_prompt = prompt_registry.render_prompt(
                db_sess,
                "scene_html_director",
                {
                    "scene_number": scene_number,
                    "total_scenes": total_scenes,
                    "clean_title": clean_title,
                    "duration": f"{duration:.1f}",
                    "width": width,
                    "height": height,
                    "environment": environment or prompt,
                    "action": action or prompt,
                    "camera_movement": camera_movement or "Smooth continuous push-in and subtle parallax",
                    "spoken": spoken,
                    "clean_sub": clean_sub,
                    "style_name": style_info.get("name"),
                    "style_category": style_info.get("category"),
                    "style_description": style_info.get("description"),
                    "theme_block": theme_block,
                    "style_spec_block": f"Style Reference Rules:\n{style_spec}" if style_spec else "",
                },
            )
        finally:
            db_sess.close()

        try:
            if ai_router.active_llm_provider == "mock":
                return None
            resp = await ai_router.route_llm(
                director_prompt,
                task="scene_html_generation",
                options={"timeout": 120.0},
            )
            # If failover hit mock_adapter, let our upgraded procedural 2D composer handle it
            if resp.provider == "mock":
                return None
            html = self._extract_html(resp.content)
            if html:
                logger.info(
                    f"GenerativeSceneDirector produced bespoke 2D HTML scene ({len(html)} bytes, style='{slug}', provider='{resp.provider}')"
                )
                return html
            logger.warning("LLM response did not contain valid self-contained HTML; using procedural 2D scene composer.")
            return None
        except Exception as e:
            logger.warning(f"GenerativeSceneDirector failed ({e}); using procedural 2D scene composer.")
            return None


generative_scene_director = GenerativeSceneDirector()
