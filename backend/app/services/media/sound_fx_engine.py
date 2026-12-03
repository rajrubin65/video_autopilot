import asyncio
import logging
import os
import shutil
import subprocess
import time
from pathlib import Path
from typing import List, Optional

from app.core.config import MEDIA_DIR

logger = logging.getLogger("creator_studio.sound_fx_engine")


class SoundFXEngine:
    """
    Synthesizes situation-aware ambient background soundscapes and action SFX
    (whooshes, chimes, impacts, nature breeze, campfire crackle, space drone,
    tech ticks, editorial pads) using FFmpeg lavfi filters with zero external assets.
    """

    def __init__(self) -> None:
        self.temp_dir = MEDIA_DIR / "temp_recordings"
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        self.ffmpeg_path = shutil.which("ffmpeg") or "ffmpeg"

    def _build_situation_filter(self, setting: str, props: List[str], duration: float) -> str:
        dur = max(2.5, float(duration))
        props_set = set(props or [])

        # 1. Ambient bed based on scene setting / situation
        if setting in ("forest", "mountain_peak"):
            # Soft wind breeze (filtered pink noise with slow tremolo) + gentle nature tone
            bed = (
                f"anoisesrc=d={dur:.2f}:c=pink:r=44100:a=0.16,"
                f"bandpass=f=480:w=360,tremolo=f=0.35:d=0.65[bed]"
            )
        elif setting == "cave":
            # Deep cavern wind + warm low campfire crackle
            bed = (
                f"anoisesrc=d={dur:.2f}:c=brown:r=44100:a=0.22,"
                f"lowpass=f=320,tremolo=f=2.4:d=0.45[bed]"
            )
        elif setting == "space":
            # Deep cosmic drone pad (two detuned sine harmonics)
            bed = (
                f"sine=f=65:d={dur:.2f}:r=44100,volume=0.14[s1];"
                f"sine=f=97.5:d={dur:.2f}:r=44100,volume=0.09[s2];"
                f"[s1][s2]amix=inputs=2:duration=shortest,lowpass=f=420[bed]"
            )
        elif setting in ("laboratory", "office_desk"):
            # Subtle modern studio hum + rhythmic soft tech pulse
            bed = (
                f"sine=f=110:d={dur:.2f}:r=44100,volume=0.08,tremolo=f=2.0:d=0.5[s1];"
                f"anoisesrc=d={dur:.2f}:c=pink:r=44100:a=0.05,lowpass=f=600[s2];"
                f"[s1][s2]amix=inputs=2:duration=shortest[bed]"
            )
        elif setting in ("city_street", "market"):
            # Warm urban ambience + gentle pulse
            bed = (
                f"anoisesrc=d={dur:.2f}:c=brown:r=44100:a=0.18,"
                f"bandpass=f=240:w=220,tremolo=f=0.8:d=0.3[bed]"
            )
        else:
            # Warm editorial harmonic pad (classroom, stage_podium, home_living, courtroom)
            bed = (
                f"sine=f=130.81:d={dur:.2f}:r=44100,volume=0.07[s1];"
                f"sine=f=196.00:d={dur:.2f}:r=44100,volume=0.05[s2];"
                f"[s1][s2]amix=inputs=2:duration=shortest,lowpass=f=500[bed]"
            )

        # 2. Opening transition whoosh (0.0s - 0.35s)
        whoosh = (
            f"anoisesrc=d=0.35:c=pink:r=44100:a=0.28,"
            f"bandpass=f=900:w=700,afade=t=in:st=0:d=0.12,afade=t=out:st=0.18:d=0.17[whoosh]"
        )

        # 3. Situational accent SFX (chime for idea/growth/trophy, or impact thud)
        if any(p in props_set for p in ("lightbulb_idea", "chart_rising", "trophy", "rocket")):
            sfx = (
                f"sine=f=880:d=0.45:r=44100,afade=t=in:st=0:d=0.02,afade=t=out:st=0.08:d=0.37,"
                f"adelay=550|550,volume=0.16[sfx]"
            )
        elif any(p in props_set for p in ("chart_falling", "lock_vault", "gear_machine")):
            sfx = (
                f"sine=f=95:d=0.30:r=44100,afade=t=in:st=0:d=0.01,afade=t=out:st=0.06:d=0.24,"
                f"adelay=450|450,volume=0.22[sfx]"
            )
        else:
            sfx = (
                f"sine=f=587.33:d=0.35:r=44100,afade=t=in:st=0:d=0.02,afade=t=out:st=0.08:d=0.27,"
                f"adelay=500|500,volume=0.10[sfx]"
            )

        return (
            f"{bed};{whoosh};{sfx};"
            f"[bed][whoosh][sfx]amix=inputs=3:duration=first:normalize=0,"
            f"afade=t=in:st=0:d=0.15,afade=t=out:st={max(0.2, dur - 0.35):.2f}:d=0.35[out]"
        )

    def _generate_sync(self, setting: str, props: List[str], duration: float) -> Optional[str]:
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        out_path = self.temp_dir / f"sfx_bed_{int(time.time() * 1000)}.wav"
        filter_complex = self._build_situation_filter(setting, props, duration)
        cmd = [
            self.ffmpeg_path, "-y",
            "-filter_complex", filter_complex,
            "-map", "[out]",
            "-t", f"{max(2.5, duration):.2f}",
            "-ac", "2",
            "-ar", "44100",
            str(out_path.resolve()),
        ]
        creationflags = 0x08000000 if os.name == "nt" else 0
        res = subprocess.run(
            cmd,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            timeout=15,
            creationflags=creationflags,
        )
        if res.returncode == 0 and out_path.exists() and out_path.stat().st_size > 0:
            return str(out_path)
        logger.warning(f"SoundFXEngine synthesis warning: {res.stderr.decode('utf-8', 'ignore')[:200]}")
        return None

    async def generate_scene_bgm(self, setting: str, props: List[str], duration: float) -> Optional[str]:
        try:
            return await asyncio.to_thread(self._generate_sync, setting, props, duration)
        except Exception as e:
            logger.warning(f"Failed to synthesize situation audio: {e}")
            return None


sound_fx_engine = SoundFXEngine()
