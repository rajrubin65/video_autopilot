import asyncio
import logging
import os
import shutil
import subprocess
import time
from pathlib import Path
from typing import Optional, Dict, Any, Tuple
from playwright.async_api import async_playwright

from app.core.config import MEDIA_DIR
from app.services.media.papermorph_puppet_engine import papermorph_puppet_engine

logger = logging.getLogger("creator_studio.puppet_video_renderer")

class PuppetVideoRenderer:
    """
    Renders high-framerate, production-grade 2D animated videos with characters,
    tactile paper-craft sets, and kinetic props using Playwright headless Chromium.
    """

    def __init__(self):
        self.temp_dir = MEDIA_DIR / "temp_recordings"
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        self.ffmpeg_path = shutil.which("ffmpeg") or "ffmpeg"

    async def render_scene_clip(
        self,
        prompt: str,
        scene_number: int = 1,
        total_scenes: int = 1,
        subtitle_text: Optional[str] = None,
        audio_path: Optional[str] = None,
        duration: float = 5.0,
        aspect_ratio: str = "16:9",
        title: str = "Video Scene"
    ) -> Tuple[str, str]:
        """
        Renders an animated puppet scene to an MP4 video clip and reference thumbnail.
        Returns (mp4_path, thumbnail_image_path).
        """
        timestamp = int(time.time() * 1000)
        is_vertical = (aspect_ratio == "9:16")
        width = 720 if is_vertical else 1280
        height = 1280 if is_vertical else 720
        actual_duration = max(2.5, min(30.0, float(duration)))

        # 1. Generate custom HTML stage
        html_content = papermorph_puppet_engine.generate_animated_stage_html(
            prompt=prompt,
            scene_number=scene_number,
            total_scenes=total_scenes,
            subtitle_text=subtitle_text,
            duration=actual_duration,
            aspect_ratio=aspect_ratio,
            title=title
        )

        stage_html_path = self.temp_dir / f"stage_{timestamp}.html"
        stage_html_path.write_text(html_content, encoding="utf-8")

        # 2. Record video via Playwright Chromium
        thumb_filename = f"gen_img_scene_{scene_number}_{timestamp}.jpg"
        thumb_path = MEDIA_DIR / thumb_filename
        raw_webm_path = None

        logger.info(f"Rendering 2D Puppet Scene {scene_number} ({actual_duration:.1f}s) via Playwright...")
        t0 = time.time()

        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch(args=[
                    "--enable-gpu",
                    "--disable-web-security",
                    "--no-sandbox",
                    "--disable-dev-shm-usage"
                ])
                context = await browser.new_context(
                    record_video_dir=str(self.temp_dir),
                    record_video_size={"width": width, "height": height},
                    viewport={"width": width, "height": height}
                )
                page = await context.new_page()
                await page.goto(stage_html_path.resolve().as_uri())

                # Capture mid-scene thumbnail for the UI preview
                await page.wait_for_timeout(350)
                await page.screenshot(path=str(thumb_path), type="jpeg", quality=90)

                # Play remaining duration for recording
                wait_ms = int(max(1000, (actual_duration - 0.35) * 1000))
                await page.wait_for_timeout(wait_ms)

                await page.close()
                raw_webm_path = await page.video.path()
                await context.close()
                await browser.close()

            logger.info(f"Playwright recording completed in {time.time() - t0:.2f}s: {raw_webm_path}")

        except Exception as e:
            logger.error(f"Playwright recording failed: {e}")
            if stage_html_path.exists():
                stage_html_path.unlink()
            raise

        # 3. Transcode and mux audio with FFmpeg into production MP4
        output_mp4_filename = f"scene_clip_{timestamp}.mp4"
        output_mp4_path = MEDIA_DIR / output_mp4_filename

        has_audio = audio_path and os.path.exists(audio_path) and os.path.getsize(audio_path) > 0

        if has_audio:
            ffmpeg_cmd = [
                self.ffmpeg_path, "-y",
                "-i", str(raw_webm_path),
                "-i", str(Path(audio_path).resolve()),
                "-c:v", "libx264",
                "-preset", "veryfast",
                "-crf", "21",
                "-pix_fmt", "yuv420p",
                "-c:a", "aac",
                "-b:a", "192k",
                "-shortest",
                str(output_mp4_path.resolve())
            ]
        else:
            ffmpeg_cmd = [
                self.ffmpeg_path, "-y",
                "-i", str(raw_webm_path),
                "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
                "-t", str(actual_duration),
                "-c:v", "libx264",
                "-preset", "veryfast",
                "-crf", "21",
                "-pix_fmt", "yuv420p",
                "-c:a", "aac",
                "-shortest",
                str(output_mp4_path.resolve())
            ]

        creationflags = 0x08000000 if os.name == 'nt' else 0
        res = await asyncio.to_thread(
            subprocess.run,
            ffmpeg_cmd,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            creationflags=creationflags
        )

        if res.returncode != 0:
            logger.error(f"FFmpeg muxing failed ({res.returncode}): {res.stderr.decode('utf-8', 'ignore')[:300]}")
            raise RuntimeError(f"FFmpeg render error code {res.returncode}")

        # Cleanup temporary files
        try:
            if stage_html_path.exists():
                stage_html_path.unlink()
            if raw_webm_path and os.path.exists(raw_webm_path):
                os.remove(raw_webm_path)
        except Exception:
            pass

        logger.info(f"Successfully generated 2D character scene video: {output_mp4_path.name} ({output_mp4_path.stat().st_size} bytes)")
        return str(output_mp4_path), str(thumb_path)

    async def render_scene_still(
        self,
        prompt: str,
        scene_number: int = 1,
        total_scenes: int = 1,
        subtitle_text: Optional[str] = None,
        aspect_ratio: str = "16:9",
        title: str = "Video Scene"
    ) -> str:
        """
        Renders a single high-quality still frame (JPEG) of the 2D animated puppet stage.
        """
        timestamp = int(time.time() * 1000)
        is_vertical = (aspect_ratio == "9:16")
        width = 720 if is_vertical else 1280
        height = 1280 if is_vertical else 720

        html_content = papermorph_puppet_engine.generate_animated_stage_html(
            prompt=prompt,
            scene_number=scene_number,
            total_scenes=total_scenes,
            subtitle_text=subtitle_text,
            duration=5.0,
            aspect_ratio=aspect_ratio,
            title=title
        )

        stage_html_path = self.temp_dir / f"still_{timestamp}.html"
        stage_html_path.write_text(html_content, encoding="utf-8")

        thumb_filename = f"gen_img_scene_{scene_number}_{timestamp}.jpg"
        thumb_path = MEDIA_DIR / thumb_filename

        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch(args=[
                    "--enable-gpu",
                    "--disable-web-security",
                    "--no-sandbox"
                ])
                page = await browser.new_page(viewport={"width": width, "height": height})
                await page.goto(stage_html_path.resolve().as_uri())
                await page.wait_for_timeout(400)
                await page.screenshot(path=str(thumb_path), type="jpeg", quality=92)
                await browser.close()
        finally:
            if stage_html_path.exists():
                try:
                    stage_html_path.unlink()
                except Exception:
                    pass

        return str(thumb_path)

puppet_video_renderer = PuppetVideoRenderer()
