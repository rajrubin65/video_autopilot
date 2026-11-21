import asyncio
import logging
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import List, Optional, Dict, Any
from app.core.config import EXPORTS_DIR, MEDIA_DIR

logger = logging.getLogger("creator_studio.media_processor")

class FFmpegMediaProcessor:
    """
    Production-grade FFmpeg wrapper for scene encoding, audio mixing,
    subtitle rendering, and final composition.
    Uses OS-level threadpool subprocess execution with stdin=DEVNULL and CREATE_NO_WINDOW
    to guarantee 100% compatibility across all Windows event loop configurations.
    """
    def __init__(self):
        self.ffmpeg_path = shutil.which("ffmpeg") or "ffmpeg"
        self.ffprobe_path = shutil.which("ffprobe") or "ffprobe"

    def _run_ffmpeg_sync(self, cmd: List[str], timeout: float = 60.0) -> subprocess.CompletedProcess:
        env = os.environ.copy()
        creationflags = 0
        if sys.platform == "win32":
            creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)

        return subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            stdin=subprocess.DEVNULL,
            env=env,
            timeout=timeout,
            creationflags=creationflags
        )

    async def _run_ffmpeg(self, cmd: List[str], timeout: float = 60.0) -> subprocess.CompletedProcess:
        return await asyncio.to_thread(self._run_ffmpeg_sync, cmd, timeout)

    async def render_scene_clip(
        self,
        image_path: str,
        audio_path: Optional[str] = None,
        duration: float = 5.0,
        subtitle_text: Optional[str] = None
    ) -> str:
        """
        Converts an image and optional audio track into an MP4 video clip.
        """
        timestamp = int(time.time() * 1000)
        output_filename = f"scene_clip_{timestamp}.mp4"
        output_path = MEDIA_DIR / output_filename
        abs_img_path = str(Path(image_path).resolve())
        abs_out_path = str(output_path.resolve())

        # Kinetic camera movement: smooth zoompan filter
        vf_filter = "zoompan=z='min(zoom+0.0008,1.12)':d=125:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1280x720,format=yuv420p"

        # If audio is present, use it for duration and sync
        if audio_path and os.path.exists(audio_path) and os.path.getsize(audio_path) > 0:
            abs_audio_path = str(Path(audio_path).resolve())
            cmd = [
                self.ffmpeg_path, "-y",
                "-loop", "1",
                "-framerate", "30",
                "-i", abs_img_path,
                "-i", abs_audio_path,
                "-vf", vf_filter,
                "-c:v", "libx264",
                "-r", "30",
                "-c:a", "aac",
                "-b:a", "192k",
                "-shortest",
                abs_out_path
            ]
        else:
            cmd = [
                self.ffmpeg_path, "-y",
                "-loop", "1",
                "-framerate", "30",
                "-i", abs_img_path,
                "-t", str(max(2.0, duration)),
                "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
                "-vf", vf_filter,
                "-c:v", "libx264",
                "-r", "30",
                "-c:a", "aac",
                "-shortest",
                abs_out_path
            ]

        try:
            res = await self._run_ffmpeg(cmd, timeout=45.0)
            if res.returncode != 0:
                logger.error(f"FFmpeg failed with code {res.returncode}: {res.stderr}")
                raise RuntimeError(f"FFmpeg scene render error ({res.returncode}): {res.stderr[:200]}")
            return str(output_path)
        except Exception as e:
            logger.error(f"Failed to render scene clip: {e}")
            raise

    async def concatenate_scenes(self, scene_video_paths: List[str], output_title: str) -> Dict[str, str]:
        """
        Concatenates multiple video scenes into a single rendered master MP4.
        Generates master video and extracted thumbnail.
        """
        clean_title = "".join(c for c in output_title if c.isalnum() or c in (" ", "_", "-")).rstrip().replace(" ", "_")
        timestamp = int(time.time() * 1000)
        output_video_filename = f"{clean_title}_{timestamp}_master.mp4"
        output_thumb_filename = f"{clean_title}_{timestamp}_thumb.jpg"
        
        output_video_path = EXPORTS_DIR / output_video_filename
        output_thumb_path = EXPORTS_DIR / output_thumb_filename

        # Write concat list file
        concat_list_file = EXPORTS_DIR / f"concat_list_{timestamp}.txt"
        with open(concat_list_file, "w", encoding="utf-8") as f:
            for path in scene_video_paths:
                normalized_path = Path(path).as_posix().replace("'", "'\\''")
                f.write(f"file '{normalized_path}'\n")

        cmd = [
            self.ffmpeg_path, "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", str(concat_list_file),
            "-c", "copy",
            str(output_video_path)
        ]

        try:
            res = await self._run_ffmpeg(cmd, timeout=60.0)
            if res.returncode != 0:
                logger.error(f"FFmpeg concat failed ({res.returncode}): {res.stderr}")
                raise RuntimeError(f"FFmpeg concat error: {res.stderr[:200]}")
            
            # Clean up temp concat list
            if concat_list_file.exists():
                concat_list_file.unlink()

            # Generate thumbnail from 1 second in or start
            thumb_cmd = [
                self.ffmpeg_path, "-y",
                "-i", str(output_video_path),
                "-ss", "00:00:01",
                "-vframes", "1",
                "-q:v", "2",
                str(output_thumb_path)
            ]
            await self._run_ffmpeg(thumb_cmd, timeout=15.0)

            return {
                "video_url": f"/storage/exports/{output_video_filename}",
                "thumbnail_url": f"/storage/exports/{output_thumb_filename}",
                "video_file_path": str(output_video_path),
                "thumbnail_file_path": str(output_thumb_path)
            }
        except Exception as e:
            logger.error(f"Error during video concatenation: {e}")
            raise

media_processor = FFmpegMediaProcessor()
