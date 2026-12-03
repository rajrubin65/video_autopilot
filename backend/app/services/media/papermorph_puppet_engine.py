import math
import random
import re
from pathlib import Path
from typing import Dict, Any, Optional, Tuple, List
from app.services.media.opuscar_styles import opuscar_styles
from app.services.media.stickman_scene_composer import stickman_scene_composer

# Resolve Three.js vendor bundle path
VENDOR_THREE_URI = Path("backend/app/static/vendor/three.min.js").resolve().as_uri()

class PapermorphPuppetEngine:
    """
    Action-Driven 3D Motion Graphics & Character Engine supporting all 99 Lemo-Opuscar
    video styles, Unicode/Malayalam typography, live Three.js WebGL spatial depth,
    and smooth scene transitions without any hardcoded topic leaks.
    """

    @staticmethod
    def _clean_display_text(text: str) -> str:
        # Preserve Unicode letters (including Malayalam \u0D00-\u0D7F), numbers, spaces, currency/symbols
        cleaned = re.sub(r'[^\w\s₹$%+&/-]', '', text or '', flags=re.UNICODE)
        return re.sub(r'\s+', ' ', cleaned).strip()

    def extract_audio_3d_hook(
        self,
        narration: str = "",
        subtitle_text: str = "",
        prompt: str = "",
        scene_number: int = 1,
        title: str = "Video Scene",
        style_info: Optional[Dict[str, Any]] = None
    ) -> Dict[str, str]:
        """
        Extracts punchy, scene-specific 3D keywords, kickers, and metrics
        strictly from the CURRENT video's title, narration, and subtitle_text.
        Zero hardcoded old-topic overrides.
        """
        sub = (subtitle_text or "").strip()
        narr = (narration or "").strip()
        clean_title = (title or "").replace("Video:", "").strip()
        full_lower = f"{sub} {narr} {prompt}".lower()
        style_name = (style_info or {}).get("name", "Motion Graphics")
        style_cat = (style_info or {}).get("category", "Visual Story")
        uses = (style_info or {}).get("uses", [])

        kicker = f"SCENE {scene_number:02d} // {style_cat.upper()}"
        line1 = ""
        line2 = ""
        badge_val = f"ACT {scene_number:02d}"
        badge_label = style_name.upper()[:24]
        metric_val = (uses[0].upper() if uses else "STORY FOCUS")
        metric_sub = (clean_title[:32].upper() if clean_title else "SCENE BRIEF")
        footer_pill = f"{style_name.upper()} • {style_cat.upper()}"
        icon_type = "neural_cpu"
        accent_color = "#e11d48"

        # 1. Derive headline strictly from current scene subtitle_text or narration/title
        source_phrase = ""
        if sub and not any(w in sub.lower() for w in ["cinematic", "photorealistic", "macroshot", "render", "4k"]):
            source_phrase = sub
        elif narr:
            # Take first clause/sentence of narration
            first_clause = re.split(r'[.!?।]', narr)[0].strip()
            source_phrase = first_clause
        elif clean_title:
            source_phrase = clean_title

        parts = re.split(r'[:|\-|//|—]', source_phrase)
        if len(parts) >= 2 and parts[0].strip() and parts[1].strip():
            kicker = self._clean_display_text(parts[0])[:28].upper() or kicker
            rest_words = self._clean_display_text(parts[1]).split()
            if len(rest_words) >= 4:
                line1 = " ".join(rest_words[:2])
                line2 = " ".join(rest_words[2:5])
            elif len(rest_words) >= 2:
                mid = max(1, len(rest_words) // 2)
                line1 = " ".join(rest_words[:mid])
                line2 = " ".join(rest_words[mid:])
            elif rest_words:
                line1 = rest_words[0]
                line2 = self._clean_display_text(clean_title).split()[0] if clean_title else "FOCUS"
        else:
            words = self._clean_display_text(source_phrase).split()
            if len(words) >= 5:
                line1 = " ".join(words[:2])
                line2 = " ".join(words[2:5])
            elif len(words) >= 2:
                mid = max(1, len(words) // 2)
                line1 = " ".join(words[:mid])
                line2 = " ".join(words[mid:4])
            elif words:
                line1 = words[0]
                line2 = style_name.split()[0].upper()

        if not line1:
            title_words = self._clean_display_text(clean_title).split()
            line1 = " ".join(title_words[:2]) if title_words else f"SCENE {scene_number:02d}"
        if not line2:
            line2 = style_name.split()[0].upper()

        # Extract any numeric highlight from narration/subtitle for metric_val if present
        num_match = re.search(r'(?:₹|\$)?\d[\d,\.]*(?:\s?(?:%|x|K|M|B|Cr|Crore|Million|Billion))?', source_phrase, re.IGNORECASE)
        if num_match:
            metric_val = num_match.group(0).strip().upper()

        # 2. Select purely visual icon & accent based on generic topic cues (never overwrite text)
        if any(k in full_lower for k in ["security", "privacy", "lock", "shield", "protect", "safe"]):
            icon_type = "shield_lock"
            accent_color = "#dc2626"
        elif any(k in full_lower for k in ["law", "legal", "court", "justice", "rule", "policy"]):
            icon_type = "legal_scales"
            accent_color = "#d97706"
        elif any(k in full_lower for k in ["check", "verify", "consent", "approve", "choice"]):
            icon_type = "consent_checkbox"
            accent_color = "#059669"
        elif any(k in full_lower for k in ["database", "server", "storage", "sql", "cloud"]):
            icon_type = "database_code"
            accent_color = "#0284c7"
        elif any(k in full_lower for k in ["stream", "pipeline", "network", "flow", "signal"]):
            icon_type = "kafka_stream"
            accent_color = "#059669"
        elif any(k in full_lower for k in ["subscribe", "follow", "like", "channel", "comment"]):
            icon_type = "subscribe_bell"
            accent_color = "#e11d48"
        elif any(k in full_lower for k in ["warning", "alert", "breach", "hack", "danger", "risk"]):
            icon_type = "cyber_leak"
            accent_color = "#e11d48"
        else:
            icon_type = "neural_cpu"
            accent_color = "#4f46e5"

        return {
            "kicker": kicker,
            "line1": line1.upper(),
            "line2": line2.upper(),
            "badge_val": badge_val,
            "badge_label": badge_label,
            "metric_val": metric_val,
            "metric_sub": metric_sub,
            "footer_pill": footer_pill,
            "icon_type": icon_type,
            "accent_color": accent_color,
        }

    def _render_puppet_svg(self, coat_color: str = "#1e293b", tie_color: str = "#dc2626") -> str:
        """
        Renders an articulated presenter puppet with right arm holding a pointer stylus
        and mouth 100% locked inside <g id="puppet-head"> at (0, -152).
        """
        return f"""
        <g id="puppet-actor" class="puppet-actor">
          <ellipse cx="0" cy="18" rx="68" ry="14" fill="rgba(15, 23, 42, 0.08)" />
          <g id="puppet-legs">
            <rect x="-24" y="-30" width="18" height="46" rx="8" fill="#0f172a" />
            <rect x="6" y="-30" width="18" height="46" rx="8" fill="#0f172a" />
            <ellipse cx="-15" cy="16" rx="14" ry="7" fill="#020617" />
            <ellipse cx="15" cy="16" rx="14" ry="7" fill="#020617" />
          </g>
          <g id="puppet-torso">
            <path d="M -44 -120 L 44 -120 L 34 -24 L -34 -24 Z" fill="{coat_color}" />
            <polygon points="0,-120 -14,-120 0,-70 14,-120" fill="#ffffff" />
            <polygon points="0,-115 -5,-115 -2,-55 0,-48 2,-55 5,-115" fill="{tie_color}" />
          </g>
          <g class="arm-left">
            <path d="M -44 -115 C -65 -80 -60 -40 -45 -18" stroke="{coat_color}" stroke-width="16" stroke-linecap="round" fill="none" />
            <circle cx="-45" cy="-15" r="10" fill="#fed7aa" />
          </g>
          <g class="arm-right">
            <path d="M 44 -115 C 68 -75 72 -35 55 -5" stroke="{coat_color}" stroke-width="16" stroke-linecap="round" fill="none" />
            <circle cx="55" cy="-2" r="10" fill="#fed7aa" />
            <line x1="55" y1="-2" x2="88" y2="-48" stroke="{tie_color}" stroke-width="4.5" stroke-linecap="round" />
            <circle cx="88" cy="-48" r="4.5" fill="#ffffff" stroke="{tie_color}" stroke-width="2"/>
          </g>
          <g class="puppet-head">
            <ellipse cx="0" cy="-178" rx="50" ry="48" fill="#fed7aa" />
            <path d="M -50 -185 C -50 -230 50 -230 50 -185 C 50 -170 42 -165 42 -165 C 38 -205 -38 -205 -42 -165 Z" fill="#0f172a" />
            <g class="puppet-glasses" transform="translate(0, -176)">
              <rect x="-30" y="-8" width="24" height="18" rx="4" fill="none" stroke="#0f172a" stroke-width="2.5" />
              <rect x="6" y="-8" width="24" height="18" rx="4" fill="none" stroke="#0f172a" stroke-width="2.5" />
              <line x1="-6" y1="0" x2="6" y2="0" stroke="#0f172a" stroke-width="2.5" />
            </g>
            <g class="puppet-brows">
              <path d="M -26 -190 Q -16 -194 -8 -190" stroke="#0f172a" stroke-width="3.5" stroke-linecap="round" fill="none" />
              <path d="M 8 -190 Q 16 -194 26 -190" stroke="#0f172a" stroke-width="3.5" stroke-linecap="round" fill="none" />
            </g>
            <g class="puppet-eyes">
              <circle cx="-16" cy="-176" r="5" fill="#0f172a" />
              <circle cx="16" cy="-176" r="5" fill="#0f172a" />
            </g>
            <!-- 100% Locked Mouth Anchor at (0, -152) -->
            <g class="puppet-mouth" transform="translate(0, -152)">
              <ellipse cx="0" cy="1" rx="8" ry="6" fill="#881337" />
              <path d="M -6 -1 Q 0 2 6 -1" stroke="#ffffff" stroke-width="2" fill="none" />
            </g>
          </g>
        </g>
        """

    def _render_3d_icon_svg(self, icon_type: str, accent: str) -> str:
        """
        Renders rich, tactile 3D vector icons tailored for each specific scene.
        """
        if icon_type == "shield_lock":
            return f"""
            <svg class="prop-3d-icon" viewBox="0 0 100 120" fill="none">
              <path d="M50 5 L90 22 V60 C90 90 50 115 50 115 C50 115 10 90 10 60 V22 Z" fill="#ffffff" stroke="{accent}" stroke-width="4" />
              <path d="M50 15 L80 28 V58 C80 82 50 102 50 102 C50 102 20 82 20 58 V28 Z" fill="rgba(225, 29, 72, 0.08)" />
              <rect x="42" y="52" width="16" height="20" rx="3" fill="{accent}"/>
              <path d="M46 52 V44 A4 4 0 0 1 54 44 V52" stroke="{accent}" stroke-width="3" fill="none"/>
            </svg>
            """
        elif icon_type == "legal_scales":
            return f"""
            <svg class="prop-3d-icon" viewBox="0 0 120 120" fill="none">
              <circle cx="60" cy="60" r="54" fill="rgba(220, 38, 38, 0.06)" stroke="{accent}" stroke-width="3"/>
              <line x1="60" y1="25" x2="60" y2="95" stroke="#0f172a" stroke-width="4"/>
              <line x1="30" y1="40" x2="90" y2="40" stroke="#0f172a" stroke-width="4"/>
              <path d="M22 65 Q30 78 38 65 Z" fill="{accent}"/>
              <path d="M82 65 Q90 78 98 65 Z" fill="{accent}"/>
              <line x1="30" y1="40" x2="22" y2="65" stroke="#64748b" stroke-width="1.5"/>
              <line x1="30" y1="40" x2="38" y2="65" stroke="#64748b" stroke-width="1.5"/>
              <line x1="90" y1="40" x2="82" y2="65" stroke="#64748b" stroke-width="1.5"/>
              <line x1="90" y1="40" x2="98" y2="65" stroke="#64748b" stroke-width="1.5"/>
            </svg>
            """
        elif icon_type == "consent_checkbox":
            return f"""
            <svg class="prop-3d-icon" viewBox="0 0 100 100" fill="none">
              <rect x="15" y="15" width="70" height="70" rx="18" fill="rgba(225, 29, 72, 0.08)" stroke="{accent}" stroke-width="4" />
              <path d="M32 50 L45 64 L70 34" stroke="{accent}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round" />
            </svg>
            """
        elif icon_type == "database_code":
            return f"""
            <svg class="prop-3d-icon" viewBox="0 0 120 120" fill="none">
              <rect x="25" y="20" width="70" height="80" rx="14" fill="#ffffff" stroke="{accent}" stroke-width="3.5"/>
              <line x1="38" y1="42" x2="82" y2="42" stroke="#64748b" stroke-width="3" stroke-linecap="round"/>
              <line x1="38" y1="58" x2="72" y2="58" stroke="{accent}" stroke-width="3" stroke-linecap="round"/>
              <line x1="38" y1="74" x2="64" y2="74" stroke="#64748b" stroke-width="3" stroke-linecap="round"/>
              <circle cx="84" cy="74" r="5" fill="{accent}"/>
            </svg>
            """
        elif icon_type == "kafka_stream":
            return f"""
            <svg class="prop-3d-icon" viewBox="0 0 120 120" fill="none">
              <circle cx="35" cy="60" r="16" fill="#ffffff" stroke="{accent}" stroke-width="3"/>
              <circle cx="85" cy="35" r="14" fill="rgba(5, 150, 105, 0.1)" stroke="{accent}" stroke-width="3"/>
              <circle cx="85" cy="85" r="14" fill="rgba(5, 150, 105, 0.1)" stroke="{accent}" stroke-width="3"/>
              <line x1="49" y1="52" x2="72" y2="40" stroke="{accent}" stroke-width="3" stroke-dasharray="4 3"/>
              <line x1="49" y1="68" x2="72" y2="80" stroke="{accent}" stroke-width="3" stroke-dasharray="4 3"/>
            </svg>
            """
        elif icon_type == "child_shield":
            return f"""
            <svg class="prop-3d-icon" viewBox="0 0 120 120" fill="none">
              <circle cx="60" cy="45" r="18" fill="rgba(225, 29, 72, 0.08)" stroke="{accent}" stroke-width="3.5"/>
              <path d="M35 95 C35 75 85 75 85 95 Z" fill="rgba(225, 29, 72, 0.08)" stroke="{accent}" stroke-width="3.5"/>
              <path d="M50 20 L60 10 L70 20" stroke="{accent}" stroke-width="3" stroke-linecap="round"/>
            </svg>
            """
        elif icon_type == "subscribe_bell":
            return f"""
            <svg class="prop-3d-icon" viewBox="0 0 120 120" fill="none">
              <path d="M60 20 C42 20 38 48 35 68 L25 78 H95 L85 68 C82 48 78 20 60 20 Z" fill="rgba(225, 29, 72, 0.08)" stroke="{accent}" stroke-width="4" stroke-linejoin="round"/>
              <circle cx="60" cy="94" r="8" fill="{accent}"/>
            </svg>
            """
        elif icon_type == "cyber_leak":
            return f"""
            <svg class="prop-3d-icon" viewBox="0 0 120 120" fill="none">
              <circle cx="60" cy="60" r="50" fill="rgba(225, 29, 72, 0.06)" stroke="{accent}" stroke-width="3"/>
              <line x1="10" y1="60" x2="110" y2="60" stroke="{accent}" stroke-width="1.5" stroke-dasharray="4 4" opacity="0.6"/>
              <circle cx="60" cy="60" r="28" fill="none" stroke="{accent}" stroke-width="2" stroke-dasharray="6 4"/>
              <circle cx="60" cy="60" r="8" fill="{accent}"/>
            </svg>
            """
        else: # neural_cpu
            return f"""
            <svg class="prop-3d-icon" viewBox="0 0 120 120" fill="none">
              <rect x="25" y="25" width="70" height="70" rx="16" fill="#ffffff" stroke="{accent}" stroke-width="4"/>
              <rect x="42" y="42" width="36" height="36" rx="8" fill="rgba(79, 70, 229, 0.08)" stroke="{accent}" stroke-width="2"/>
              <circle cx="60" cy="60" r="7" fill="{accent}"/>
              <line x1="12" y1="45" x2="25" y2="45" stroke="#64748b" stroke-width="3"/>
              <line x1="12" y1="75" x2="25" y2="75" stroke="#64748b" stroke-width="3"/>
              <line x1="95" y1="45" x2="108" y2="45" stroke="#64748b" stroke-width="3"/>
              <line x1="95" y1="75" x2="108" y2="75" stroke="#64748b" stroke-width="3"/>
            </svg>
            """

    def _render_full_bleed_2d_cartoon_stage(
        self,
        prompt: str,
        narration: str,
        subtitle_text: str,
        width: int,
        height: int,
        actual_duration: float,
        speech_time_ms: int,
        theme: Dict[str, Any],
        style_info: Dict[str, Any],
    ) -> str:
        """
        Renders a full-bleed 1280x720 (or 720x1280) 2D cartoon / comic-explainer scene
        with painted scenery, props, and two expressive interacting characters
        (bold ink outlines, animated faces, arms, fire/smoke, clouds) — no UI card clutter.
        """
        text = f"{prompt} {narration}".lower()
        accent = theme["accent"]

        # Choose scenic environment based on script/visual_prompt
        is_cave_ancient = any(k in text for k in ["cave", "ancient", "stone", "gate", "fence", "fire", "primitive", "village", "camp", "early", "human"])
        is_tech_lab = any(k in text for k in ["robot", "lab", "computer", "code", "server", "ai", "tech", "circuit", "chip", "keyboard", "machine"])

        if is_tech_lab:
            bg_svg = f"""
              <defs>
                <linearGradient id="skyGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stop-color="#dbeafe"/>
                  <stop offset="100%" stop-color="#eff6ff"/>
                </linearGradient>
              </defs>
              <rect width="1280" height="720" fill="url(#skyGrad)"/>
              <!-- Studio/Lab Wall & Window -->
              <rect x="0" y="470" width="1280" height="250" fill="#cbd5e1" stroke="#1e293b" stroke-width="4"/>
              <rect x="110" y="90" width="440" height="250" rx="12" fill="#e0f2fe" stroke="#1e293b" stroke-width="5"/>
              <line x1="330" y1="90" x2="330" y2="340" stroke="#1e293b" stroke-width="4"/>
              <line x1="110" y1="215" x2="550" y2="215" stroke="#1e293b" stroke-width="4"/>
              <!-- Workbench & Monitor -->
              <rect x="460" y="390" width="360" height="140" rx="8" fill="#94a3b8" stroke="#1e293b" stroke-width="4"/>
              <rect x="540" y="250" width="200" height="135" rx="10" fill="#0f172a" stroke="#1e293b" stroke-width="5"/>
              <path d="M565 335 L605 295 L645 320 L705 275" fill="none" stroke="{accent}" stroke-width="5" stroke-linecap="round"/>
              <rect x="625" y="385" width="30" height="20" fill="#334155" stroke="#1e293b" stroke-width="3"/>
              <!-- Spinning Gear Prop -->
              <g transform="translate(960, 210)" style="animation: spinSlow 10s linear infinite;">
                <circle cx="0" cy="0" r="46" fill="{accent}" fill-opacity="0.2" stroke="#1e293b" stroke-width="4" stroke-dasharray="16 10"/>
                <circle cx="0" cy="0" r="18" fill="#ffffff" stroke="#1e293b" stroke-width="4"/>
              </g>
            """
            outfit_left = "#2563eb"
            outfit_right = "#e11d48"
        elif is_cave_ancient:
            bg_svg = f"""
              <defs>
                <linearGradient id="skyGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stop-color="#60a5fa"/>
                  <stop offset="65%" stop-color="#bae6fd"/>
                  <stop offset="100%" stop-color="#fef3c7"/>
                </linearGradient>
              </defs>
              <rect width="1280" height="720" fill="url(#skyGrad)"/>
              <!-- Drifting Clouds -->
              <g style="animation: cloudDrift 12s ease-in-out infinite alternate;">
                <path d="M880 120 Q910 80 960 95 Q1000 65 1045 100 Q1080 105 1070 135 L890 135 Z" fill="#ffffff" stroke="#1e293b" stroke-width="3.5"/>
              </g>
              <!-- Distant Savanna Hills & Acacia Trees -->
              <path d="M560 440 Q820 385 1280 420 L1280 500 L560 500 Z" fill="#a3e635" opacity="0.45"/>
              <rect x="0" y="455" width="1280" height="265" fill="#eab308" fill-opacity="0.45" stroke="#1e293b" stroke-width="4"/>
              <!-- Savanna Tree -->
              <path d="M770 460 Q765 360 790 290" fill="none" stroke="#78350f" stroke-width="16" stroke-linecap="round"/>
              <ellipse cx="785" cy="275" rx="125" ry="38" fill="#65a30d" stroke="#1e293b" stroke-width="4"/>
              <ellipse cx="735" cy="295" rx="75" ry="26" fill="#84cc16" stroke="#1e293b" stroke-width="3.5"/>
              <!-- Rocky Cave -->
              <path d="M-20 510 L-20 60 Q280 -10 520 120 Q690 230 740 480 L-20 480 Z" fill="#a8a29e" stroke="#1e293b" stroke-width="5"/>
              <path d="M60 485 Q95 160 310 140 Q510 145 555 485 Z" fill="#292524" stroke="#1e293b" stroke-width="5"/>
              <!-- Wooden Stick Gate / Fence -->
              <g stroke="#1e293b" stroke-width="3.5">
                <rect x="465" y="320" width="16" height="240" rx="4" fill="#a16207"/>
                <rect x="520" y="345" width="14" height="215" rx="4" fill="#a16207"/>
                <rect x="575" y="345" width="14" height="215" rx="4" fill="#a16207"/>
                <rect x="630" y="345" width="14" height="215" rx="4" fill="#a16207"/>
                <rect x="685" y="315" width="16" height="245" rx="4" fill="#a16207"/>
                <rect x="445" y="360" width="280" height="14" rx="4" fill="#ca8a04"/>
                <rect x="445" y="425" width="280" height="14" rx="4" fill="#ca8a04"/>
                <line x1="485" y1="540" x2="680" y2="370" stroke="#a16207" stroke-width="11" stroke-linecap="round"/>
              </g>
              <!-- Campfire & Smoke -->
              <g transform="translate(860, 505)">
                <ellipse cx="-20" cy="12" rx="14" ry="8" fill="#78716c" stroke="#1e293b" stroke-width="3"/>
                <ellipse cx="0" cy="15" rx="16" ry="8" fill="#78716c" stroke="#1e293b" stroke-width="3"/>
                <ellipse cx="22" cy="12" rx="14" ry="8" fill="#78716c" stroke="#1e293b" stroke-width="3"/>
                <path d="M-12 6 Q-6 -26 4 -6 Q12 -32 16 6 Z" fill="#f97316" stroke="#1e293b" stroke-width="3" style="animation: fireFlicker 0.6s ease-in-out infinite alternate;"/>
                <path d="M0 -30 Q-14 -65 6 -95" fill="none" stroke="#e2e8f0" stroke-width="8" stroke-linecap="round" opacity="0.6" style="animation: smokeRise 2.4s ease-in-out infinite;"/>
              </g>
            """
            outfit_left = "#b45309"
            outfit_right = "#b45309"
        else:
            bg_svg = f"""
              <defs>
                <linearGradient id="skyGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stop-color="#7dd3fc"/>
                  <stop offset="70%" stop-color="#e0f2fe"/>
                  <stop offset="100%" stop-color="#fef9c3"/>
                </linearGradient>
              </defs>
              <rect width="1280" height="720" fill="url(#skyGrad)"/>
              <circle cx="1090" cy="115" r="56" fill="#facc15" stroke="#1e293b" stroke-width="4" style="animation: fireFlicker 2.8s infinite alternate;"/>
              <g style="animation: cloudDrift 10s ease-in-out infinite alternate;">
                <path d="M180 120 Q210 80 260 95 Q300 65 345 100 Q380 105 370 135 L190 135 Z" fill="#ffffff" stroke="#1e293b" stroke-width="3.5"/>
                <path d="M740 140 Q765 105 805 118 Q840 95 875 122 Q900 126 892 150 L748 150 Z" fill="#ffffff" stroke="#1e293b" stroke-width="3.5"/>
              </g>
              <!-- Scenic Hills & Forest -->
              <path d="M-20 480 Q320 360 660 450 Q980 350 1300 460 L1300 720 L-20 720 Z" fill="#86efac" stroke="#1e293b" stroke-width="4"/>
              <path d="M-20 535 Q420 475 860 525 Q1100 495 1300 535 L1300 720 L-20 720 Z" fill="#4ade80" stroke="#1e293b" stroke-width="4"/>
              <!-- Tree -->
              <rect x="145" y="290" width="34" height="195" rx="6" fill="#92400e" stroke="#1e293b" stroke-width="4"/>
              <circle cx="162" cy="245" r="78" fill="#22c55e" stroke="#1e293b" stroke-width="4"/>
              <circle cx="110" cy="275" r="52" fill="#16a34a" stroke="#1e293b" stroke-width="4"/>
              <circle cx="215" cy="275" r="50" fill="#16a34a" stroke="#1e293b" stroke-width="4"/>
              <!-- Soaring Bird -->
              <g transform="translate(620, 165)" style="animation: birdFly 3s ease-in-out infinite alternate;">
                <path d="M-45 5 Q-20 -30 0 -5 Q20 -30 45 5 Q18 -10 0 8 Q-18 -10 -45 5 Z" fill="#1e293b"/>
              </g>
            """
            outfit_left = accent
            outfit_right = "#0284c7"

        clean_sub = (subtitle_text or narration or prompt or "").strip()
        if len(clean_sub) > 130:
            clean_sub = clean_sub[:126] + "..."

        return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>2D Cartoon Story Stage</title>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; user-select: none; }}
    body, html {{
      width: 100%; height: 100%; overflow: hidden;
      background: #e0f2fe;
      font-family: -apple-system, BlinkMacSystemFont, "Inter", "Nirmala UI", "Noto Sans Malayalam", sans-serif;
    }}
    #camera-rig {{
      width: {width}px; height: {height}px; position: relative; overflow: hidden;
      animation: camZoom {actual_duration:.1f}s ease-out forwards;
    }}
    @keyframes camZoom {{ 0% {{ transform: scale(1); }} 100% {{ transform: scale(1.04); }} }}
    @keyframes cloudDrift {{ 0% {{ transform: translateX(0); }} 100% {{ transform: translateX(45px); }} }}
    @keyframes fireFlicker {{ 0% {{ transform: scaleY(1); }} 100% {{ transform: scaleY(1.16) scaleX(0.95); }} }}
    @keyframes smokeRise {{ 0% {{ transform: translateY(0); opacity: 0.6; }} 100% {{ transform: translateY(-45px); opacity: 0; }} }}
    @keyframes birdFly {{ 0% {{ transform: translate(620px, 165px) rotate(-4deg); }} 100% {{ transform: translate(655px, 145px) rotate(4deg); }} }}
    @keyframes spinSlow {{ 0% {{ transform: rotate(0deg); }} 100% {{ transform: rotate(360deg); }} }}
    @keyframes charBob {{ 0% {{ transform: translateY(0); }} 100% {{ transform: translateY(-6px); }} }}
    @keyframes armWave {{ 0% {{ transform: rotate(0deg); }} 100% {{ transform: rotate(-18deg); }} }}
    @keyframes mouthTalk {{ 0%, 100% {{ transform: scaleY(0.35); }} 50% {{ transform: scaleY(1.25); }} }}
    .char-left {{ animation: charBob 2.2s ease-in-out infinite alternate; transform-origin: bottom center; transform-box: fill-box; }}
    .char-right {{ animation: charBob 2.6s ease-in-out infinite alternate-reverse; transform-origin: bottom center; transform-box: fill-box; }}
    .char-arm {{ animation: armWave 1.6s ease-in-out infinite alternate; transform-origin: 0px 0px; }}
    .puppet-mouth {{ animation: mouthTalk 0.28s infinite ease-in-out; transform-origin: center; transform-box: fill-box; }}
    .subtitle-bar {{
      position: absolute; bottom: 26px; left: 50%; transform: translateX(-50%);
      max-width: 90%; background: rgba(15, 23, 42, 0.88);
      border: 2px solid rgba(255, 255, 255, 0.25); border-radius: 9999px;
      padding: 12px 30px; color: #ffffff; font-size: 20px; font-weight: 700;
      text-align: center; box-shadow: 0 12px 30px rgba(0,0,0,0.28); z-index: 20;
    }}
  </style>
</head>
<body>
  <div id="camera-rig">
    <svg width="{width}" height="{height}" viewBox="0 0 1280 720" preserveAspectRatio="xMidYMid slice">
      {bg_svg}

      <!-- Left Expressive Cartoon Character (Explaining / Smiling) -->
      <g transform="translate(275, 420)"><g class="char-left">
        <!-- Legs -->
        <line x1="-18" y1="90" x2="-24" y2="165" stroke="#1e293b" stroke-width="9" stroke-linecap="round"/>
        <line x1="18" y1="90" x2="26" y2="165" stroke="#1e293b" stroke-width="9" stroke-linecap="round"/>
        <!-- Body / Tunic -->
        <path d="M-38 -10 L38 -10 L52 105 L32 92 L16 108 L0 90 L-18 108 L-34 92 L-50 105 Z" fill="{outfit_left}" stroke="#1e293b" stroke-width="4"/>
        <!-- Arms -->
        <path d="M-36 10 Q-72 45 -32 82" fill="none" stroke="#1e293b" stroke-width="8" stroke-linecap="round"/>
        <g transform="translate(36, 12)"><g class="char-arm">
          <path d="M0 0 Q70 -20 135 -45" fill="none" stroke="#1e293b" stroke-width="8" stroke-linecap="round"/>
          <circle cx="138" cy="-46" r="9" fill="#1e293b"/>
        </g></g>
        <!-- Head & Messy Hair -->
        <circle cx="0" cy="-78" r="70" fill="#ffffff" stroke="#1e293b" stroke-width="4.5"/>
        <path d="M-72 -90 Q-82 -140 -40 -145 Q-18 -170 8 -148 Q45 -168 62 -136 Q86 -125 72 -82 Q55 -105 28 -112 Q0 -122 -30 -110 Q-58 -105 -72 -90 Z" fill="#78350f" stroke="#1e293b" stroke-width="4.5"/>
        <!-- Eyes, Brows & Talking Smile -->
        <path d="M-34 -96 Q-22 -106 -10 -98" fill="none" stroke="#1e293b" stroke-width="4" stroke-linecap="round"/>
        <path d="M12 -98 Q24 -106 36 -96" fill="none" stroke="#1e293b" stroke-width="4" stroke-linecap="round"/>
        <circle cx="-22" cy="-78" r="7" fill="#1e293b"/>
        <circle cx="24" cy="-78" r="7" fill="#1e293b"/>
        <g transform="translate(2, -48)">
          <path d="M-24 -2 Q0 16 24 -2" fill="#e11d48" stroke="#1e293b" stroke-width="4" stroke-linecap="round" class="puppet-mouth"/>
        </g>
      </g></g>

      <!-- Right Expressive Cartoon Character (Reacting / Thinking) -->
      <g transform="translate(1030, 445)"><g class="char-right">
        <!-- Legs -->
        <line x1="-16" y1="85" x2="-22" y2="155" stroke="#1e293b" stroke-width="8" stroke-linecap="round"/>
        <line x1="16" y1="85" x2="24" y2="155" stroke="#1e293b" stroke-width="8" stroke-linecap="round"/>
        <!-- Body / Tunic -->
        <path d="M-34 -10 L34 -10 L46 95 L26 84 L12 98 L0 82 L-16 98 L-30 84 L-44 95 Z" fill="{outfit_right}" stroke="#1e293b" stroke-width="4"/>
        <!-- Scratching Head Arm + Relaxed Arm -->
        <path d="M-32 8 Q-95 -40 -52 -105" fill="none" stroke="#1e293b" stroke-width="8" stroke-linecap="round"/>
        <path d="M32 8 Q58 52 46 95" fill="none" stroke="#1e293b" stroke-width="8" stroke-linecap="round"/>
        <!-- Head & Hair -->
        <circle cx="0" cy="-72" r="62" fill="#ffffff" stroke="#1e293b" stroke-width="4.5"/>
        <path d="M-64 -84 Q-72 -128 -32 -134 Q-12 -156 12 -136 Q46 -152 56 -124 Q78 -112 64 -76 Q46 -98 22 -104 Q-4 -114 -30 -102 Q-52 -96 -64 -84 Z" fill="#78350f" stroke="#1e293b" stroke-width="4.5"/>
        <!-- Surprised / Thinking Face -->
        <path d="M-30 -88 Q-18 -96 -8 -86" fill="none" stroke="#1e293b" stroke-width="4" stroke-linecap="round"/>
        <path d="M10 -86 Q22 -96 32 -88" fill="none" stroke="#1e293b" stroke-width="4" stroke-linecap="round"/>
        <circle cx="-18" cy="-70" r="6.5" fill="#1e293b"/>
        <circle cx="20" cy="-70" r="6.5" fill="#1e293b"/>
        <ellipse cx="2" cy="-44" rx="16" ry="8" fill="#1e293b"/>
      </g></g>
    </svg>

    <div class="subtitle-bar">{clean_sub}</div>
  </div>
  <script>
    setTimeout(() => {{
      const mouth = document.querySelector('.puppet-mouth');
      if (mouth) {{
        mouth.style.animation = 'none';
        mouth.style.transform = 'scaleY(0.35)';
      }}
    }}, {speech_time_ms});
  </script>
</body>
</html>"""

    def _render_scene_2d_illustration(
        self,
        prompt: str,
        narration: str,
        accent: str,
        theme: Dict[str, Any],
        category: str,
        slug: str,
    ) -> str:
        """
        Procedural 2D SVG scene illustration (fallback when LLM HTML generation is unavailable).
        Draws actual animated 2D environments, characters, and objects matched to script + style.
        """
        text = f"{prompt} {narration}".lower()
        stroke = theme["text_primary"]
        surf = theme["surface"]

        # 1. Exploded / Hardware / Mechanical / Line Diagrams
        if category == "Line Diagrams" or any(k in text for k in ["keyboard", "teardown", "exploded", "chip", "hardware", "machine", "gear", "vault", "lock", "key"]):
            return f"""
            <svg viewBox="0 0 640 420" style="width:100%;height:100%;overflow:visible;">
              <g style="animation: floatLayerTop 3.2s ease-in-out infinite alternate;">
                <polygon points="120,75 460,75 510,125 170,125" fill="{surf}" stroke="{accent}" stroke-width="3"/>
                <rect x="190" y="88" width="40" height="22" rx="3" fill="{accent}" opacity="0.8"/>
                <rect x="242" y="88" width="40" height="22" rx="3" fill="{accent}" opacity="0.8"/>
                <rect x="294" y="88" width="40" height="22" rx="3" fill="{accent}" opacity="0.8"/>
                <rect x="346" y="88" width="80" height="22" rx="3" fill="{accent}" opacity="0.95"/>
                <line x1="510" y1="100" x2="545" y2="100" stroke="{accent}" stroke-width="2" stroke-dasharray="4 3"/>
                <circle cx="562" cy="100" r="15" fill="{accent}"/><text x="562" y="105" text-anchor="middle" fill="#fff" font-size="13" font-weight="bold">01</text>
              </g>
              <line x1="170" y1="125" x2="170" y2="320" stroke="{stroke}" stroke-width="1.5" stroke-dasharray="5 5" opacity="0.45"/>
              <line x1="510" y1="125" x2="510" y2="320" stroke="{stroke}" stroke-width="1.5" stroke-dasharray="5 5" opacity="0.45"/>
              <g style="animation: floatLayerMid 3.2s ease-in-out infinite alternate;">
                <polygon points="120,175 460,175 510,225 170,225" fill="{surf}" stroke="{stroke}" stroke-width="2.5"/>
                <rect x="260" y="186" width="90" height="28" rx="4" fill="{accent}" opacity="0.25" stroke="{accent}" stroke-width="2"/>
                <line x1="85" y1="200" x2="145" y2="200" stroke="{stroke}" stroke-width="2" stroke-dasharray="4 3"/>
                <circle cx="68" cy="200" r="15" fill="{stroke}"/><text x="68" y="205" text-anchor="middle" fill="{surf}" font-size="13" font-weight="bold">02</text>
              </g>
              <g style="animation: floatLayerBot 3.2s ease-in-out infinite alternate;">
                <polygon points="120,275 460,275 510,325 170,325" fill="{surf}" stroke="{stroke}" stroke-width="3"/>
                <line x1="510" y1="300" x2="545" y2="300" stroke="{stroke}" stroke-width="2" stroke-dasharray="4 3"/>
                <circle cx="562" cy="300" r="15" fill="{stroke}"/><text x="562" y="305" text-anchor="middle" fill="{surf}" font-size="13" font-weight="bold">03</text>
              </g>
            </svg>
            """

        # 2. Nature / Animals / Kids Story / Forest / Eagle / Squirrel / Bear
        if any(k in text for k in ["story", "kids", "forest", "tree", "bird", "eagle", "bear", "animal", "squirrel", "കഥ", "മൃഗം", "കാട്", "കഴുകൻ", "അണ്ണാൻ", "കരടി"]):
            return f"""
            <svg viewBox="0 0 640 420" style="width:100%;height:100%;overflow:visible;">
              <circle cx="540" cy="70" r="38" fill="{accent}" opacity="0.85" style="animation: pulseGlow 2.8s infinite alternate;"/>
              <g style="animation: floatLayerMid 6s ease-in-out infinite alternate;">
                <path d="M60 90 Q82 60 115 74 Q142 52 168 78 Q190 80 182 102 L68 102 Z" fill="{surf}" stroke="{stroke}" stroke-width="2.5"/>
                <path d="M310 65 Q328 45 352 55 Q372 40 390 58 Q406 60 400 76 L316 76 Z" fill="{surf}" stroke="{stroke}" stroke-width="2" opacity="0.85"/>
              </g>
              <path d="M0 340 Q170 245 340 315 Q490 250 640 325 L640 400 L0 400 Z" fill="{accent}" opacity="0.16"/>
              <path d="M0 365 Q220 305 430 355 Q550 320 640 360 L640 400 L0 400 Z" fill="{accent}" opacity="0.28"/>
              <rect x="105" y="210" width="24" height="125" rx="6" fill="{stroke}" opacity="0.85"/>
              <path d="M129 245 L175 215" stroke="{stroke}" stroke-width="10" stroke-linecap="round" opacity="0.85"/>
              <circle cx="117" cy="175" r="54" fill="{accent}" opacity="0.88"/>
              <circle cx="82" cy="198" r="36" fill="{accent}" opacity="0.72"/>
              <circle cx="152" cy="198" r="34" fill="{accent}" opacity="0.78"/>
              <g transform="translate(365, 130)" style="animation: floatLayerTop 2.4s ease-in-out infinite alternate;">
                <path d="M-55 5 Q-25 -38 0 -6 Q25 -38 55 5 Q22 -12 0 10 Q-22 -12 -55 5 Z" fill="{stroke}"/>
                <circle cx="0" cy="-2" r="10" fill="{surf}" stroke="{stroke}" stroke-width="2.5"/>
                <polygon points="8,-2 20,2 8,5" fill="{accent}"/>
              </g>
              <g transform="translate(425, 295)" style="animation: puppetBreath 2.2s ease-in-out infinite alternate;">
                <ellipse cx="0" cy="44" rx="48" ry="11" fill="rgba(0,0,0,0.14)"/>
                <path d="M28 18 Q72 -18 52 -46 Q26 -54 22 -14 Z" fill="{accent}" stroke="{stroke}" stroke-width="3"/>
                <ellipse cx="0" cy="14" rx="30" ry="26" fill="{surf}" stroke="{stroke}" stroke-width="3"/>
                <circle cx="-4" cy="-22" r="28" fill="{surf}" stroke="{stroke}" stroke-width="3"/>
                <ellipse cx="-20" cy="-48" rx="8" ry="14" fill="{surf}" stroke="{stroke}" stroke-width="3"/>
                <ellipse cx="12" cy="-48" rx="8" ry="14" fill="{surf}" stroke="{stroke}" stroke-width="3"/>
                <circle cx="-14" cy="-25" r="4" fill="{stroke}"/>
                <circle cx="4" cy="-25" r="4" fill="{stroke}"/>
                <path d="M-12 -10 Q-4 -2 4 -10" fill="none" stroke="{accent}" stroke-width="3" stroke-linecap="round"/>
                <path d="M-26 6 Q-48 -10 -42 -26" fill="none" stroke="{stroke}" stroke-width="6" stroke-linecap="round" style="animation: armGesture 1.8s ease-in-out infinite alternate;"/>
              </g>
            </svg>
            """

        # 3. Default Animated 2D Scene Stage (Robots / Rockets / Science / City / Data)
        return f"""
        <svg viewBox="0 0 640 420" style="width:100%;height:100%;overflow:visible;">
          <g transform="translate(320, 200)" style="animation: floatLayerMid 3s ease-in-out infinite alternate;">
            <circle cx="0" cy="0" r="145" fill="none" stroke="{accent}" stroke-width="2.5" stroke-dasharray="14 8" opacity="0.45"/>
            <circle cx="0" cy="0" r="105" fill="{surf}" stroke="{stroke}" stroke-width="3"/>
            <rect x="-48" y="-38" width="96" height="68" rx="14" fill="{accent}" fill-opacity="0.16" stroke="{accent}" stroke-width="3"/>
            <line x1="0" y1="-38" x2="0" y2="-62" stroke="{stroke}" stroke-width="3"/>
            <circle cx="0" cy="-66" r="8" fill="{accent}" style="animation: pulseGlow 1.5s infinite alternate;"/>
            <circle cx="-18" cy="-8" r="7" fill="{accent}"/>
            <circle cx="18" cy="-8" r="7" fill="{accent}"/>
            <path d="M-18 14 L18 14" stroke="{stroke}" stroke-width="3.5" stroke-linecap="round"/>
            <circle cx="145" cy="0" r="12" fill="{accent}"/>
            <circle cx="-145" cy="0" r="12" fill="{stroke}"/>
            <rect x="-12" y="133" width="24" height="24" rx="5" fill="{surf}" stroke="{accent}" stroke-width="2.5"/>
          </g>
        </svg>
        """

    def generate_animated_stage_html(
        self,
        prompt: str,
        scene_number: int = 1,
        total_scenes: int = 1,
        subtitle_text: Optional[str] = None,
        duration: float = 5.0,
        speech_duration: Optional[float] = None,
        aspect_ratio: str = "16:9",
        title: str = "Video Scene",
        narration: Optional[str] = None,
        style_preset: str = "swiss-motion-graphics"
    ) -> str:
        """
        Generates the Action-Driven 3D Kinetic Motion Stage HTML styled by any of the
        99 Lemo-Opuscar styles, with Unicode/Malayalam support and zero old-context leaks.
        """
        is_vertical = (aspect_ratio == "9:16")
        width = 720 if is_vertical else 1280
        height = 1280 if is_vertical else 720
        actual_duration = max(2.5, min(120.0, float(duration)))
        speech_time = float(speech_duration) if speech_duration is not None else actual_duration
        speech_time_ms = int(speech_time * 1000)

        theme = opuscar_styles.get_style_theme(style_preset)
        style_info = theme["style"]
        accent = theme["accent"]

        # Dynamic title for topic capsule
        clean_topic = title.replace("Video:", "").strip().upper()
        if not clean_topic or clean_topic == "VIDEO SCENE":
            clean_topic = style_info.get("name", "CREATOR STUDIO").upper()
        if len(clean_topic) > 34:
            clean_topic = clean_topic[:32] + "..."

        spoken_narration = narration or subtitle_text or prompt

        # Use full-bleed 2D cartoon storytelling stage for cartoon/illustration/story styles
        cat_lower = style_info.get("category", "")
        story_cues = any(
            k in f"{prompt} {spoken_narration}".lower()
            for k in ["story", "kids", "cartoon", "cave", "ancient", "forest", "bird", "animal", "കഥ", "മൃഗം"]
        )
        if cat_lower in ("Cartoons", "Sketch & Board", "Painting & Illustration", "Traditional Crafts", "Print & Printmaking", "Edit & Documentary") or story_cues:
            return stickman_scene_composer.compose_scene_html(
                prompt=prompt,
                narration=spoken_narration,
                subtitle_text=subtitle_text or spoken_narration,
                scene_number=scene_number,
                total_scenes=total_scenes,
                width=width,
                height=height,
                actual_duration=actual_duration,
                speech_time_ms=speech_time_ms,
                title=title,
                theme=theme,
                style_info=style_info,
            )

        hook = self.extract_audio_3d_hook(
            spoken_narration,
            subtitle_text or "",
            prompt,
            scene_number,
            title=title,
            style_info=style_info,
        )
        hook["accent_color"] = accent

        puppet_svg = self._render_puppet_svg(coat_color="#1e293b", tie_color=accent)
        scene_2d_svg = self._render_scene_2d_illustration(
            prompt=prompt,
            narration=spoken_narration,
            accent=accent,
            theme=theme,
            category=style_info.get("category", ""),
            slug=style_info.get("slug", ""),
        )

        # Format clean subtitle text and highlight the core keyword
        clean_sub = spoken_narration.replace("Cinematic shot", "").replace("photorealistic", "").strip()
        if len(clean_sub) > 130:
            clean_sub = clean_sub[:126] + "..."

        highlight_target = hook["line1"].split()[0] if hook["line1"] else ""
        if highlight_target and len(highlight_target) > 2 and highlight_target.lower() in clean_sub.lower():
            pattern = re.compile(re.escape(highlight_target), re.IGNORECASE)
            formatted_sub = pattern.sub(f'<span class="highlight-word">{highlight_target}</span>', clean_sub, count=1)
        else:
            formatted_sub = clean_sub

        texture_name = theme.get("texture", "swiss-grid")
        texture_css = ""
        if texture_name == "blueprint-grid":
            texture_css = "background-image: linear-gradient(rgba(56,189,248,0.12) 1px, transparent 1px), linear-gradient(90deg, rgba(56,189,248,0.12) 1px, transparent 1px); background-size: 40px 40px;"
        elif texture_name in ("dot-grid", "halftone"):
            texture_css = "background-image: radial-gradient(rgba(148,163,184,0.28) 1.2px, transparent 1.2px); background-size: 24px 24px;"
        elif texture_name == "crt-scanlines":
            texture_css = "background-image: repeating-linear-gradient(0deg, rgba(0,0,0,0.25) 0px, rgba(0,0,0,0.25) 1px, transparent 1px, transparent 3px);"
        elif texture_name in ("swiss-grid", "tech-grid"):
            texture_css = "background-image: linear-gradient(rgba(148,163,184,0.10) 1px, transparent 1px), linear-gradient(90deg, rgba(148,163,184,0.10) 1px, transparent 1px); background-size: 64px 64px;"

        is_dark = theme.get("is_dark", False)
        cat_name = style_info.get("category", "")
        pill_bg = "rgba(15, 23, 42, 0.88)" if is_dark else "rgba(255, 255, 255, 0.94)"
        text_shadow_3d = (
            f"0 4px 20px rgba(0,0,0,0.6), 2px 2px 0px {theme['border']}"
            if is_dark
            else "1px 1px 0px #cbd5e1, 3px 3px 0px #94a3b8, 5px 5px 0px #64748b, 0 15px 30px rgba(15, 23, 42, 0.12)"
        )
        puppet_display = "block" if theme.get("show_puppet", True) else "none"

        # Distinct style card & frame geometry per Lemo-Opuscar category
        if cat_name in ("Cartoons", "Print & Printmaking", "Games"):
            card_radius = "8px"
            card_border_w = "3px"
            card_shadow = f"10px 10px 0px {theme['border']}"
        elif cat_name in ("Line Diagrams", "Instruments & Evidence", "Light & Lines") or style_info.get("slug") == "ascii-crt":
            card_radius = "4px"
            card_border_w = "2px"
            card_shadow = f"0 0 32px rgba(56, 189, 248, 0.18), inset 0 0 18px rgba(56, 189, 248, 0.06)"
        elif cat_name in ("Painting & Illustration", "Traditional Crafts"):
            card_radius = "16px"
            card_border_w = "2px"
            card_shadow = f"0 18px 40px -10px rgba(120, 53, 15, 0.16)"
        else:
            card_radius = "26px"
            card_border_w = "1px"
            card_shadow = "0 25px 65px -15px rgba(15, 23, 42, 0.14), 0 10px 25px -5px rgba(15, 23, 42, 0.06)"

        return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{clean_topic}</title>
  <style>
    * {{
      box-sizing: border-box;
      margin: 0;
      padding: 0;
      user-select: none;
    }}

    body, html {{
      width: 100%;
      height: 100%;
      overflow: hidden;
      background: {theme["bg"]};
      font-family: {theme["font_family"]};
      color: {theme["text_primary"]};
    }}

    /* Cinematic Camera Dolly Push-in */
    #camera-rig {{
      width: {width}px;
      height: {height}px;
      overflow: hidden;
      position: relative;
      background-color: {theme["bg"]};
      {texture_css}
      animation: cameraPush {actual_duration:.1f}s cubic-bezier(0.25, 1, 0.5, 1) forwards;
      transform-origin: center center;
    }}

    @keyframes cameraPush {{
      0% {{ transform: scale(1.0); }}
      100% {{ transform: scale(1.045); }}
    }}

    #three-canvas {{
      position: absolute;
      top: 0;
      left: 0;
      width: {width}px;
      height: {height}px;
      z-index: 1;
      pointer-events: none;
      opacity: 0.85;
    }}

    #stage {{
      position: absolute;
      top: 0;
      left: 0;
      width: {width}px;
      height: {height}px;
      overflow: hidden;
      z-index: 5;
      perspective: 1200px;
    }}

    /* Top Navigation Capsule */
    .top-badge-container {{
      position: absolute;
      top: 34px;
      left: 60px;
      right: 60px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      z-index: 30;
      animation: fadeInDown 0.6s cubic-bezier(0.16, 1, 0.3, 1) forwards;
    }}

    .topic-pill {{
      display: inline-flex;
      align-items: center;
      gap: 10px;
      background: {pill_bg};
      backdrop-filter: blur(8px);
      border: 1px solid {theme["border"]};
      border-radius: 9999px;
      padding: 8px 20px;
      box-shadow: 0 4px 18px rgba(15, 23, 42, 0.08);
      font-size: 11px;
      font-weight: 800;
      letter-spacing: 0.15em;
      text-transform: uppercase;
      color: {theme["text_primary"]};
    }}

    .topic-pill .dot {{
      width: 9px;
      height: 9px;
      border-radius: 50%;
      background: {hook["accent_color"]};
      box-shadow: 0 0 12px {hook["accent_color"]};
      animation: pulseGlow 1.8s infinite alternate;
    }}

    @keyframes pulseGlow {{
      0% {{ transform: scale(1); opacity: 1; }}
      100% {{ transform: scale(1.2); opacity: 0.6; }}
    }}

    .scene-counter {{
      background: {pill_bg};
      backdrop-filter: blur(8px);
      border: 1px solid {theme["border"]};
      border-radius: 9999px;
      padding: 8px 18px;
      box-shadow: 0 4px 18px rgba(15, 23, 42, 0.08);
      font-size: 11px;
      font-weight: 700;
      letter-spacing: 0.1em;
      color: {theme["text_muted"]};
    }}

    /* ================= 3D KINETIC TYPOGRAPHY HERO ================= */
    .hero-3d-wrapper {{
      position: absolute;
      top: 105px;
      left: 70px;
      z-index: 25;
      transform-style: preserve-3d;
      animation: heroFloat 4.5s ease-in-out infinite alternate;
    }}

    @keyframes heroFloat {{
      0% {{ transform: translateY(0px) rotateX(10deg) rotateY(-5deg); }}
      100% {{ transform: translateY(-10px) rotateX(12deg) rotateY(-2deg); }}
    }}

    .kicker-tag {{
      font-size: 13px;
      font-weight: 800;
      letter-spacing: 0.22em;
      text-transform: uppercase;
      color: {hook["accent_color"]};
      margin-bottom: 8px;
      display: inline-block;
      text-shadow: 0 2px 8px rgba(225, 29, 72, 0.2);
    }}

    .text-3d-main {{
      font-size: 52px;
      font-weight: 900;
      line-height: 1.08;
      letter-spacing: -0.03em;
      text-transform: uppercase;
      color: {theme["text_primary"]};
      transform-style: preserve-3d;
      text-shadow: {text_shadow_3d};
      animation: text3dEntrance 0.8s cubic-bezier(0.16, 1, 0.3, 1) forwards;
    }}

    .text-3d-accent {{
      color: {hook["accent_color"]};
      text-shadow: 0 6px 24px rgba(15, 23, 42, 0.2);
    }}

    @keyframes text3dEntrance {{
      0% {{
        opacity: 0;
        transform: translateZ(-100px) rotateX(-25deg) scale(0.85);
      }}
      100% {{
        opacity: 1;
        transform: translateZ(40px) rotateX(0deg) scale(1);
      }}
    }}

    .stat-badge-3d {{
      margin-top: 16px;
      display: inline-flex;
      align-items: center;
      gap: 12px;
      background: {pill_bg};
      backdrop-filter: blur(12px);
      border: 1px solid {theme["border"]};
      border-radius: 12px;
      padding: 10px 22px;
      box-shadow: 0 10px 25px rgba(15, 23, 42, 0.08);
      transform: translateZ(25px);
    }}

    .stat-badge-value {{
      font-size: 19px;
      font-weight: 900;
      color: {theme["text_primary"]};
    }}

    .stat-badge-label {{
      font-size: 11px;
      font-weight: 700;
      color: {theme["text_muted"]};
      letter-spacing: 0.12em;
      text-transform: uppercase;
    }}

    /* ================= 2D ILLUSTRATED STAGE ================= */
    .center-stage-prop {{
      position: absolute;
      top: 105px;
      right: 55px;
      width: 640px;
      height: 440px;
      z-index: 15;
      transform-style: preserve-3d;
      animation: propCardEntrance 1s cubic-bezier(0.16, 1, 0.3, 1) forwards;
    }}

    @keyframes propCardEntrance {{
      0% {{
        opacity: 0;
        transform: perspective(1000px) rotateY(-28deg) rotateX(18deg) translateY(50px) scale(0.9);
      }}
      100% {{
        opacity: 1;
        transform: perspective(1000px) rotateY(-12deg) rotateX(6deg) translateY(0) scale(1);
      }}
    }}

    .tactile-card {{
      width: 100%;
      height: 100%;
      background: {theme["surface"]};
      border: {card_border_w} solid {theme["border"]};
      border-radius: {card_radius};
      box-shadow: {card_shadow};
      padding: 34px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      position: relative;
      overflow: hidden;
    }}

    .card-ambient-glow {{
      position: absolute;
      top: -40px;
      right: -40px;
      width: 180px;
      height: 180px;
      background: radial-gradient(circle, rgba(225, 29, 72, 0.12) 0%, transparent 70%);
      border-radius: 50%;
      pointer-events: none;
    }}

    .prop-visual-hero {{
      flex: 1;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      gap: 16px;
    }}

    .prop-3d-icon {{
      width: 110px;
      height: 110px;
      filter: drop-shadow(0 16px 26px rgba(225, 29, 72, 0.25));
      animation: iconAction 3.2s ease-in-out infinite alternate;
    }}

    @keyframes iconAction {{
      0% {{ transform: scale(1) translateY(0) rotate(0deg); }}
      50% {{ transform: scale(1.06) translateY(-8px) rotate(2deg); }}
      100% {{ transform: scale(1) translateY(0) rotate(0deg); }}
    }}

    @keyframes floatLayerTop {{
      0% {{ transform: translateY(0px); }}
      100% {{ transform: translateY(-16px); }}
    }}
    @keyframes floatLayerMid {{
      0% {{ transform: translateY(0px); }}
      100% {{ transform: translateY(-6px); }}
    }}
    @keyframes floatLayerBot {{
      0% {{ transform: translateY(0px); }}
      100% {{ transform: translateY(8px); }}
    }}

    .prop-main-metric {{
      font-size: 38px;
      font-weight: 900;
      letter-spacing: -0.03em;
      color: {theme["text_primary"]};
      text-align: center;
    }}

    .prop-sub-label {{
      font-size: 13px;
      font-weight: 700;
      letter-spacing: 0.1em;
      color: {theme["text_muted"]};
      text-transform: uppercase;
      text-align: center;
    }}

    .card-footer-pill {{
      align-self: center;
      background: {theme["bg"]};
      border: 1px solid {theme["border"]};
      border-radius: 9999px;
      padding: 8px 22px;
      font-size: 11px;
      font-weight: 800;
      color: {hook["accent_color"]};
      letter-spacing: 0.1em;
      text-transform: uppercase;
    }}

    /* ================= CHARACTER PRESENTER ================= */
    #puppet-container {{
      position: absolute;
      bottom: -25px;
      left: 120px;
      z-index: 20;
      filter: drop-shadow(0 20px 28px rgba(15, 23, 42, 0.14));
    }}

    .puppet-actor {{
      animation: puppetBreath 3.2s ease-in-out infinite alternate;
      transform-origin: bottom center;
    }}

    @keyframes puppetBreath {{
      0% {{ transform: translateY(0) scale(1); }}
      50% {{ transform: translateY(-5px) scale(1.008); }}
      100% {{ transform: translateY(0) scale(1); }}
    }}

    .puppet-eyes {{
      animation: eyeBlink 3.8s infinite;
      transform-origin: center;
    }}

    @keyframes eyeBlink {{
      0%, 94%, 98%, 100% {{ transform: scaleY(1); }}
      96% {{ transform: scaleY(0.08); }}
    }}

    .puppet-mouth {{
      animation: mouthTalk 0.28s infinite ease-in-out;
      transform-origin: center top;
    }}

    @keyframes mouthTalk {{
      0%, 100% {{ transform: translate(0, -152px) scaleY(0.35); }}
      50% {{ transform: translate(0, -152px) scaleY(1.3); }}
    }}

    .arm-right {{
      animation: armGesture 2.6s ease-in-out infinite alternate;
      transform-origin: 32px -124px;
    }}

    @keyframes armGesture {{
      0% {{ transform: rotate(0deg); }}
      50% {{ transform: rotate(-26deg); }}
      100% {{ transform: rotate(-10deg); }}
    }}

    .puppet-head {{
      animation: headTilt 4s ease-in-out infinite alternate;
      transform-origin: 0 -130px;
    }}

    @keyframes headTilt {{
      0% {{ transform: rotate(-2deg); }}
      50% {{ transform: rotate(2.5deg); }}
      100% {{ transform: rotate(-1deg); }}
    }}

    /* ================= CLEAN FLOATING SUBTITLE PILL ================= */
    .bottom-subtitle-pill {{
      position: absolute;
      bottom: 34px;
      left: 50%;
      transform: translateX(-50%);
      width: 90%;
      max-width: 980px;
      background: {pill_bg};
      backdrop-filter: blur(16px);
      border: 1px solid {theme["border"]};
      border-radius: 9999px;
      padding: 16px 36px;
      box-shadow: 
        0 20px 40px -10px rgba(15, 23, 42, 0.12),
        0 1px 3px rgba(15, 23, 42, 0.06);
      z-index: 35;
      display: flex;
      align-items: center;
      justify-content: center;
      text-align: center;
    }}

    .subtitle-text {{
      font-size: 19px;
      font-weight: 700;
      line-height: 1.45;
      color: {theme["text_primary"]};
      letter-spacing: -0.01em;
    }}

    .highlight-word {{
      color: {hook["accent_color"]};
      background: rgba(225, 29, 72, 0.08);
      padding: 2px 8px;
      border-radius: 6px;
      margin: 0 4px;
      font-weight: 800;
    }}

    .scene-bloom-overlay {{
      position: absolute;
      top: 0;
      left: 0;
      width: 100%;
      height: 100%;
      background: #ffffff;
      pointer-events: none;
      z-index: 50;
      animation: sceneBloom 0.4s ease-out forwards;
    }}

    @keyframes sceneBloom {{
      0% {{ opacity: 0.95; }}
      100% {{ opacity: 0; }}
    }}
  </style>
  <script src="{VENDOR_THREE_URI}"></script>
</head>
<body>
  <div id="camera-rig">
    <div class="scene-bloom-overlay"></div>
    <canvas id="three-canvas"></canvas>

    <div id="stage">
      <div class="top-badge-container">
        <div class="topic-pill">
          <span class="dot"></span>
          <span>{clean_topic}</span>
        </div>
        <div class="scene-counter">ACT {scene_number:02d} OF {total_scenes:02d}</div>
      </div>

      <div class="hero-3d-wrapper">
        <span class="kicker-tag">{hook["kicker"]}</span>
        <h1 class="text-3d-main">
          {hook["line1"]}<br>
          <span class="text-3d-accent">{hook["line2"]}</span>
        </h1>
        <div class="stat-badge-3d">
          <span class="stat-badge-value">{hook["badge_val"]}</span>
          <span class="stat-badge-label">{hook["badge_label"]}</span>
        </div>
      </div>

      <div class="center-stage-prop">
        <div class="tactile-card">
          <div class="card-ambient-glow"></div>
          <div class="prop-visual-hero" style="width:100%;height:100%;">
            {scene_2d_svg}
          </div>
          <div class="card-footer-pill">
            {hook["footer_pill"]}
          </div>
        </div>
      </div>

      <div id="puppet-container" style="display: {puppet_display};">
        <svg width="270" height="340" viewBox="-120 -280 240 320">
          {puppet_svg}
        </svg>
      </div>

      <div class="bottom-subtitle-pill">
        <p class="subtitle-text">
          {formatted_sub}
        </p>
      </div>
    </div>
  </div>

  <script>
    if (typeof THREE !== 'undefined') {{
      const canvas = document.getElementById('three-canvas');
      const scene = new THREE.Scene();
      const camera = new THREE.PerspectiveCamera(60, {width} / {height}, 0.1, 1000);
      const renderer = new THREE.WebGLRenderer({{ canvas: canvas, alpha: true, antialias: true }});
      renderer.setSize({width}, {height});
      renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));

      // Floating 3D Geometric Polyhedron
      const geom = new THREE.IcosahedronGeometry(2.4, 0);
      const wireMat = new THREE.MeshBasicMaterial({{
        color: {theme["three_wire"]},
        wireframe: true,
        transparent: true,
        opacity: 0.28
      }});
      const mesh = new THREE.Mesh(geom, wireMat);
      mesh.position.set(3.8, 1.2, -4);
      scene.add(mesh);

      // Orbiting 3D Ring
      const ringGeom = new THREE.TorusGeometry(3.6, 0.04, 16, 64);
      const ringMat = new THREE.MeshBasicMaterial({{
        color: {theme["three_ring"]},
        transparent: true,
        opacity: 0.24
      }});
      const ring = new THREE.Mesh(ringGeom, ringMat);
      ring.position.set(3.8, 1.2, -4);
      ring.rotation.x = 1.2;
      scene.add(ring);

      // 3D Particle Constellation
      const pCount = 35;
      const pGeom = new THREE.BufferGeometry();
      const positions = new Float32Array(pCount * 3);
      for (let i = 0; i < pCount * 3; i += 3) {{
        positions[i] = (Math.random() - 0.5) * 18;
        positions[i + 1] = (Math.random() - 0.5) * 10;
        positions[i + 2] = (Math.random() - 0.5) * 8 - 3;
      }}
      pGeom.setAttribute('position', new THREE.BufferAttribute(positions, 3));
      const pMat = new THREE.PointsMaterial({{
        color: 0x64748b,
        size: 0.12,
        transparent: true,
        opacity: 0.35
      }});
      const particles = new THREE.Points(pGeom, pMat);
      scene.add(particles);

      camera.position.z = 6;

      function animate() {{
        requestAnimationFrame(animate);
        mesh.rotation.x += 0.004;
        mesh.rotation.y += 0.006;
        ring.rotation.z += 0.005;
        renderer.render(scene, camera);
      }}
      animate();
    }}

    // Stop mouth talking naturally when speech narration ends
    setTimeout(() => {{
      const mouth = document.querySelector('.puppet-mouth');
      if (mouth) {{
        mouth.style.animation = 'none';
        mouth.style.transform = 'translate(0, -152px) scaleY(0.35)';
      }}
    }}, {speech_time_ms});
  </script>
</body>
</html>
"""

papermorph_puppet_engine = PapermorphPuppetEngine()
