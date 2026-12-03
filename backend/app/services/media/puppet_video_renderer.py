import asyncio
import json
import logging
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Optional, Dict, Any, Tuple
from playwright.sync_api import sync_playwright

from app.core.config import MEDIA_DIR
from app.services.media.papermorph_puppet_engine import papermorph_puppet_engine
from app.services.media.generative_scene_director import generative_scene_director
from app.services.media.stickman_scene_composer import stickman_scene_composer
from app.services.media.sound_fx_engine import sound_fx_engine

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
        self.ffprobe_path = shutil.which("ffprobe") or "ffprobe"

    def _probe_duration_sync(self, file_path: str) -> float:
        """
        Uses ffprobe to extract the exact sub-millisecond duration of an audio or video file.
        """
        cmd = [
            self.ffprobe_path,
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
        return 0.0

    async def _probe_duration(self, file_path: str) -> float:
        try:
            return await asyncio.to_thread(self._probe_duration_sync, file_path)
        except Exception:
            return 0.0

    async def render_scene_clip(
        self,
        prompt: str,
        scene_number: int = 1,
        total_scenes: int = 1,
        subtitle_text: Optional[str] = None,
        audio_path: Optional[str] = None,
        duration: float = 5.0,
        aspect_ratio: str = "16:9",
        title: str = "Video Scene",
        narration: Optional[str] = None,
        style_preset: str = "stick-explainer",
        master_theme: Optional[Dict[str, Any]] = None,
        environment: Optional[str] = None,
        action: Optional[str] = None,
        camera_movement: Optional[str] = None,
    ) -> Tuple[str, str]:
        """
        Renders an animated puppet scene to an MP4 video clip and reference thumbnail.
        Guarantees:
        1. Narration speech is NEVER cut off mid-sentence (measured via ffprobe).
        2. Natural 0.75s post-speech breathing room before transition.
        3. Buttery smooth white-light bloom dissolve with cloned edge frames.
        """
        timestamp = int(time.time() * 1000)
        is_vertical = (aspect_ratio == "9:16")
        width = 720 if is_vertical else 1280
        height = 1280 if is_vertical else 720

        # Accurately measure audio duration from disk if present
        has_audio = bool(audio_path and os.path.exists(audio_path) and os.path.getsize(audio_path) > 0)
        exact_audio_duration = 0.0
        if has_audio:
            exact_audio_duration = await self._probe_duration(str(Path(audio_path).resolve()))

        # Add 0.75s natural breathing room so narration never cuts off mid-sentence
        post_speech_padding = 0.75
        if exact_audio_duration > 0:
            speech_duration = exact_audio_duration
            actual_duration = round(exact_audio_duration + post_speech_padding, 2)
        else:
            speech_duration = max(2.5, min(120.0, float(duration)))
            actual_duration = speech_duration

        # 1. Generate bespoke animated 2D scene via LLM Director (with synchronized fallback)
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        enriched_prompt = " | ".join(
            part for part in [
                f"Environment: {environment}" if environment else "",
                f"Action: {action}" if action else "",
                f"Camera: {camera_movement}" if camera_movement else "",
                prompt,
            ] if part
        )
        html_content = await generative_scene_director.generate_scene_html(
            prompt=enriched_prompt,
            scene_number=scene_number,
            total_scenes=total_scenes,
            subtitle_text=subtitle_text,
            duration=actual_duration,
            speech_duration=speech_duration,
            aspect_ratio=aspect_ratio,
            title=title,
            narration=narration,
            style_preset=style_preset,
            master_theme=master_theme,
            environment=environment,
            action=action,
            camera_movement=camera_movement,
        )
        if not html_content:
            html_content = papermorph_puppet_engine.generate_animated_stage_html(
                prompt=enriched_prompt,
                scene_number=scene_number,
                total_scenes=total_scenes,
                subtitle_text=subtitle_text,
                duration=actual_duration,
                speech_duration=speech_duration,
                aspect_ratio=aspect_ratio,
                title=title,
                narration=narration,
                style_preset=style_preset
            )

        stage_html_path = self.temp_dir / f"stage_{timestamp}.html"
        stage_html_path.write_text(html_content, encoding="utf-8")

        # 2. Record video via Playwright Chromium
        thumb_filename = f"gen_img_scene_{scene_number}_{timestamp}.jpg"
        thumb_path = MEDIA_DIR / thumb_filename
        raw_webm_path = None

        logger.info(f"Rendering 2D Puppet Scene {scene_number} (speech={speech_duration:.2f}s, total={actual_duration:.2f}s) via Playwright...")
        t0 = time.time()

        def _record_playwright_sync() -> str:
            if sys.platform == "win32":
                asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
            with sync_playwright() as p:
                browser = p.chromium.launch(args=[
                    "--enable-gpu",
                    "--disable-web-security",
                    "--no-sandbox",
                    "--disable-dev-shm-usage"
                ])
                context = browser.new_context(
                    record_video_dir=str(self.temp_dir),
                    record_video_size={"width": width, "height": height},
                    viewport={"width": width, "height": height}
                )
                page = context.new_page()
                page.goto(stage_html_path.resolve().as_uri())

                # Capture mid-scene thumbnail for the UI preview
                page.wait_for_timeout(350)
                page.screenshot(path=str(thumb_path), type="jpeg", quality=90)

                # Record full padded duration + 0.35s safety margin
                wait_ms = int(max(1000, (actual_duration + 0.35) * 1000))
                page.wait_for_timeout(wait_ms)

                page.close()
                webm_path = page.video.path()
                context.close()
                browser.close()
                return str(webm_path)

        try:
            raw_webm_path = await asyncio.to_thread(_record_playwright_sync)
            logger.info(f"Playwright recording completed in {time.time() - t0:.2f}s: {raw_webm_path}")

        except Exception as e:
            logger.error(f"Playwright recording failed: {e}")
            if stage_html_path.exists():
                stage_html_path.unlink()
            raise

        # 3. Synthesize situation-based background soundscape & SFX
        choreography = stickman_scene_composer.infer_choreography(
            prompt=prompt,
            narration=narration or "",
            subtitle_text=subtitle_text or "",
            scene_number=scene_number,
            total_scenes=total_scenes,
            title=title,
        )
        bgm_wav_path = await sound_fx_engine.generate_scene_bgm(
            setting=choreography["setting"],
            props=choreography["props"],
            duration=actual_duration,
        )

        # 4. Transcode and mux voice + situation audio with FFmpeg into production MP4
        output_mp4_filename = f"scene_clip_{timestamp}.mp4"
        output_mp4_path = MEDIA_DIR / output_mp4_filename

        out_fade_start = max(0.1, actual_duration - 0.28)
        vf_filter = (
            f"tpad=stop_mode=clone:stop_duration=1.5,"
            f"fade=t=in:st=0:d=0.22:color=white,"
            f"fade=t=out:st={out_fade_start:.2f}:d=0.28:color=white,"
            f"format=yuv420p"
        )

        if has_audio and bgm_wav_path:
            # Mix spoken narration (100%) + situation background soundscape (18%) cleanly
            filter_complex = (
                f"[1:a]apad=pad_dur={post_speech_padding:.2f},afade=t=in:st=0:d=0.08,volume=1.0[voice];"
                f"[2:a]volume=0.18[bgm];"
                f"[voice][bgm]amix=inputs=2:duration=first:dropout_transition=0:normalize=0[aout]"
            )
            ffmpeg_cmd = [
                self.ffmpeg_path, "-y",
                "-i", str(raw_webm_path),
                "-i", str(Path(audio_path).resolve()),
                "-i", str(Path(bgm_wav_path).resolve()),
                "-t", f"{actual_duration:.2f}",
                "-vf", vf_filter,
                "-filter_complex", filter_complex,
                "-map", "0:v",
                "-map", "[aout]",
                "-c:v", "libx264",
                "-preset", "veryfast",
                "-crf", "21",
                "-pix_fmt", "yuv420p",
                "-c:a", "aac",
                "-b:a", "192k",
                str(output_mp4_path.resolve())
            ]
        elif has_audio:
            af_filter = f"apad=pad_dur={post_speech_padding:.2f},afade=t=in:st=0:d=0.08"
            ffmpeg_cmd = [
                self.ffmpeg_path, "-y",
                "-i", str(raw_webm_path),
                "-i", str(Path(audio_path).resolve()),
                "-t", f"{actual_duration:.2f}",
                "-vf", vf_filter,
                "-af", af_filter,
                "-c:v", "libx264",
                "-preset", "veryfast",
                "-crf", "21",
                "-pix_fmt", "yuv420p",
                "-c:a", "aac",
                "-b:a", "192k",
                str(output_mp4_path.resolve())
            ]
        elif bgm_wav_path:
            ffmpeg_cmd = [
                self.ffmpeg_path, "-y",
                "-i", str(raw_webm_path),
                "-i", str(Path(bgm_wav_path).resolve()),
                "-t", f"{actual_duration:.2f}",
                "-vf", vf_filter,
                "-af", "volume=0.25",
                "-c:v", "libx264",
                "-preset", "veryfast",
                "-crf", "21",
                "-pix_fmt", "yuv420p",
                "-c:a", "aac",
                str(output_mp4_path.resolve())
            ]
        else:
            af_filter = "afade=t=in:st=0:d=0.08"
            ffmpeg_cmd = [
                self.ffmpeg_path, "-y",
                "-i", str(raw_webm_path),
                "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
                "-t", f"{actual_duration:.2f}",
                "-vf", vf_filter,
                "-af", af_filter,
                "-c:v", "libx264",
                "-preset", "veryfast",
                "-crf", "21",
                "-pix_fmt", "yuv420p",
                "-c:a", "aac",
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
            if bgm_wav_path and os.path.exists(bgm_wav_path):
                os.remove(bgm_wav_path)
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

        self.temp_dir.mkdir(parents=True, exist_ok=True)
        html_content = papermorph_puppet_engine.generate_animated_stage_html(
            prompt=prompt,
            scene_number=scene_number,
            total_scenes=total_scenes,
            subtitle_text=subtitle_text,
            duration=5.0,
            aspect_ratio=aspect_ratio,
            title=title,
            narration=subtitle_text
        )

        stage_html_path = self.temp_dir / f"still_{timestamp}.html"
        stage_html_path.write_text(html_content, encoding="utf-8")

        thumb_filename = f"gen_img_scene_{scene_number}_{timestamp}.jpg"
        thumb_path = MEDIA_DIR / thumb_filename

        def _still_playwright_sync() -> None:
            if sys.platform == "win32":
                asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
            with sync_playwright() as p:
                browser = p.chromium.launch(args=[
                    "--enable-gpu",
                    "--disable-web-security",
                    "--no-sandbox"
                ])
                page = browser.new_page(viewport={"width": width, "height": height})
                page.goto(stage_html_path.resolve().as_uri())
                page.wait_for_timeout(400)
                page.screenshot(path=str(thumb_path), type="jpeg", quality=92)
                browser.close()

        try:
            await asyncio.to_thread(_still_playwright_sync)
        finally:
            if stage_html_path.exists():
                try:
                    stage_html_path.unlink()
                except Exception:
                    pass

        return str(thumb_path)

puppet_video_renderer = PuppetVideoRenderer()
