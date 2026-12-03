import html as html_lib
import re
from typing import Any, Dict, List, Optional


SETTINGS_CYCLE = [
    "stage_podium",
    "office_desk",
    "laboratory",
    "city_street",
    "classroom",
    "mountain_peak",
    "home_living",
    "forest",
]

CAMERA_CYCLE = [
    "zoom_in",
    "pan_right",
    "dolly_slow",
    "pan_left",
    "zoom_out",
    "shake_impact",
]


class StickmanSceneComposer:
    """
    Context-driven 2D Stickman & Scene Choreography Engine.
    Builds unique 1280x720 / 720x1280 animated 2D scenes per script scene by
    combining 12 environments, 10 character poses, 6 expressions, 20+ animated props,
    and 6 camera actions matched to the scene's prompt & narration.
    """

    def infer_choreography(
        self,
        prompt: str,
        narration: str,
        subtitle_text: str,
        scene_number: int,
        total_scenes: int,
        title: str,
        style_info: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        text = f"{prompt} {narration} {subtitle_text} {title}".lower()

        # 1. Infer Setting from scene semantics (with scene_number rotation if generic)
        if any(k in text for k in ["space", "rocket", "planet", "orbit", "star", "moon", "galaxy", "ബഹിരാകാശം"]):
            setting, time_of_day = "space", "night"
        elif any(k in text for k in ["cave", "caveman", "primitive", "stone age", "campfire", "ഗുഹ"]):
            setting, time_of_day = "cave", "day"
        elif any(k in text for k in ["forest", "tree", "jungle", "bird", "eagle", "squirrel", "bear", "animal", "കാട്", "കഴുകൻ", "അണ്ണാൻ", "കരടി"]):
            setting, time_of_day = "forest", "day"
        elif any(k in text for k in ["lab", "science", "microscope", "experiment", "dna", "chemical", "research", "ശാസ്ത്രം"]):
            setting, time_of_day = "laboratory", "day"
        elif any(k in text for k in ["school", "class", "teach", "learn", "study", "chalkboard", "whiteboard", "lesson", "പഠനം", "ക്ലാസ്"]):
            setting, time_of_day = "classroom", "day"
        elif any(k in text for k in ["court", "law", "legal", "judge", "justice", "crime", "rule", "നിയമം"]):
            setting, time_of_day = "courtroom", "day"
        elif any(k in text for k in ["market", "shop", "buy", "sell", "store", "price", "money", "business", "കട", "വിപണി"]):
            setting, time_of_day = "market", "day"
        elif any(k in text for k in ["city", "street", "road", "car", "traffic", "building", "skyline", "നഗരം"]):
            setting, time_of_day = "city_street", "sunset" if scene_number % 2 == 0 else "day"
        elif any(k in text for k in ["office", "desk", "laptop", "code", "coding", "work", "startup", "software", "meeting"]):
            setting, time_of_day = "office_desk", "day"
        elif any(k in text for k in ["mountain", "climb", "peak", "summit", "journey", "goal", "മല"]):
            setting, time_of_day = "mountain_peak", "sunset"
        elif any(k in text for k in ["home", "house", "room", "family", "sleep", "morning", "വീട്"]):
            setting, time_of_day = "home_living", "day"
        else:
            setting = SETTINGS_CYCLE[(scene_number - 1) % len(SETTINGS_CYCLE)]
            time_of_day = "sunset" if scene_number == total_scenes else "day"

        # 2. Infer Props (up to 2-3 distinct props matching narration/prompt)
        props: List[str] = []
        prop_rules = [
            (["whiteboard", "explain", "diagram", "board", "teach", "plan", "strategy"], "whiteboard"),
            (["laptop", "code", "coding", "software", "app", "computer", "ai", "web"], "laptop"),
            (["rocket", "launch", "space", "fast", "skyrocket"], "rocket"),
            (["money", "cost", "rich", "profit", "crore", "dollar", "₹", "$", "pay", "price"], "money_bag"),
            (["vault", "lock", "secret", "privacy", "security", "password", "safe"], "lock_vault"),
            (["fire", "camp", "warm", "burn"], "campfire"),
            (["gate", "fence", "wall", "barrier"], "wooden_gate"),
            (["book", "story", "read", "history", "study", "കഥ"], "books_stack"),
            (["microscope", "cell", "biology", "science", "research"], "microscope"),
            (["gear", "machine", "engine", "system", "automate", "mechanism"], "gear_machine"),
            (["growth", "rise", "up", "boost", "viral", "increase", "win", "success"], "chart_rising"),
            (["drop", "fall", "crash", "fail", "loss", "mistake", "problem"], "chart_falling"),
            (["announce", "news", "loud", "viral", "share", "subscribe"], "megaphone"),
            (["idea", "aha", "discover", "think", "smart", "clever", "ബുദ്ധി"], "lightbulb_idea"),
            (["time", "hour", "wait", "year", "minute", "clock", "fast"], "clock"),
            (["phone", "mobile", "app", "social", "scroll"], "smartphone"),
            (["win", "award", "best", "champion", "top", "trophy"], "trophy"),
            (["protect", "shield", "safe", "guard"], "shield"),
            (["search", "find", "clue", "investigate", "look", "analyze"], "magnifying_glass"),
        ]
        for keys, prop_name in prop_rules:
            if any(k in text for k in keys) and prop_name not in props:
                props.append(prop_name)
            if len(props) >= 3:
                break
        if not props:
            fallback_props = ["whiteboard", "lightbulb_idea", "chart_rising", "gear_machine", "books_stack", "trophy"]
            props.append(fallback_props[(scene_number - 1) % len(fallback_props)])

        # 3. Infer Characters (1-3 characters with distinct roles, poses & expressions)
        is_caveman = setting == "cave"
        is_science = setting == "laboratory"
        is_school = setting == "classroom"
        is_tech = "laptop" in props or "gear_machine" in props

        base_role = (
            "caveman" if is_caveman
            else "scientist" if is_science
            else "teacher" if is_school
            else "creator" if is_tech
            else "stickman_classic"
        )

        # Vary pose & expression by scene narrative arc
        if scene_number == 1:
            pose1, expr1 = "shocked_hands_up" if any(k in text for k in ["shock", "secret", "warning", "stop", "mistake", "problem"]) else "pointing_prop", "talking"
            pose2, expr2 = "thinking_scratch_head", "confused"
            callout = "!" if "shock" in pose1 else "?"
        elif scene_number == total_scenes:
            pose1, expr1 = "celebrating_arms_up", "happy"
            pose2, expr2 = "standing_explain", "happy"
            callout = "★"
        elif any(k in text for k in ["idea", "discover", "solution", "aha", "smart", "clever"]):
            pose1, expr1 = "pointing_prop", "happy"
            pose2, expr2 = "celebrating_arms_up", "happy"
            callout = "💡"
        elif any(k in text for k in ["walk", "journey", "move", "go", "run", "travel"]):
            pose1, expr1 = "walking", "determined"
            pose2, expr2 = "running", "happy"
            callout = "→"
        elif setting in ("office_desk", "laboratory"):
            pose1, expr1 = "sitting_desk", "talking"
            pose2, expr2 = "pointing_prop", "determined"
            callout = ""
        else:
            poses_cycle = ["standing_explain", "pointing_prop", "walking", "thinking_scratch_head", "celebrating_arms_up"]
            pose1 = poses_cycle[(scene_number - 1) % len(poses_cycle)]
            expr1 = "talking"
            pose2 = poses_cycle[(scene_number + 1) % len(poses_cycle)]
            expr2 = "confused" if scene_number % 2 == 0 else "happy"
            callout = ""

        characters = [
            {"role": base_role, "pose": pose1, "expression": expr1, "position": "left", "callout": callout},
        ]
        # Add 2nd interacting character for dialogue/story/contrast scenes
        if scene_number % 2 == 1 or any(k in text for k in ["two", "they", "friend", "people", "user", "team", "vs", "story", "kids", "കഥ", "കൂട്ടുകാർ"]):
            role2 = "robot" if ("robot" in text or "ai" in text) else ("woodland_animal" if setting == "forest" else base_role)
            characters.append({"role": role2, "pose": pose2, "expression": expr2, "position": "right", "callout": ""})

        # Add flying bird in forest/mountain sky
        if setting in ("forest", "mountain_peak") and any(k in text for k in ["bird", "eagle", "fly", "sky", "കഴുകൻ"]):
            characters.append({"role": "bird_eagle", "pose": "flying", "expression": "determined", "position": "sky", "callout": ""})

        camera_action = CAMERA_CYCLE[(scene_number - 1) % len(CAMERA_CYCLE)]

        # Short board text for whiteboard prop (preserve Malayalam combining marks)
        board_words = re.sub(r"[^\w\s\u0D00-\u0D7F]", "", subtitle_text or title or "KEY IDEA", flags=re.UNICODE).split()
        board_label = " ".join(board_words[:2]).upper() if board_words else f"SCENE {scene_number:02d}"

        return {
            "setting": setting,
            "time_of_day": time_of_day,
            "characters": characters,
            "props": props,
            "camera_action": camera_action,
            "board_label": board_label,
        }

    def _render_environment(self, setting: str, time_of_day: str, accent: str) -> str:
        if time_of_day == "night":
            sky_top, sky_bot, ground = "#0f172a", "#1e293b", "#334155"
        elif time_of_day == "sunset":
            sky_top, sky_bot, ground = "#fb923c", "#fde68a", "#a3e635"
        else:
            sky_top, sky_bot, ground = "#60a5fa", "#e0f2fe", "#fde68a"

        stars = (
            '<circle cx="160" cy="80" r="3" fill="#fff"/><circle cx="380" cy="120" r="2.5" fill="#fff"/>'
            '<circle cx="720" cy="65" r="3.5" fill="#fff"/><circle cx="1040" cy="110" r="3" fill="#fff"/>'
            '<circle cx="1180" cy="70" r="2" fill="#fff"/>'
            if time_of_day == "night"
            else '<g style="animation: cloudDrift 12s ease-in-out infinite alternate;"><path d="M880 110 Q910 70 960 85 Q1000 55 1045 90 Q1080 95 1070 125 L890 125 Z" fill="#fff" stroke="#1e293b" stroke-width="3.5"/></g>'
        )

        if setting == "space":
            return f"""
              <rect width="1280" height="720" fill="#090d1a"/>
              {stars}
              <circle cx="980" cy="190" r="95" fill="{accent}" opacity="0.85" stroke="#1e293b" stroke-width="4"/>
              <ellipse cx="980" cy="190" rx="150" ry="26" fill="none" stroke="#fde047" stroke-width="6" transform="rotate(-18 980 190)"/>
              <path d="M0 540 Q320 490 640 535 Q960 495 1280 540 L1280 720 L0 720 Z" fill="#334155" stroke="#1e293b" stroke-width="4"/>
            """
        if setting == "cave":
            return f"""
              <defs><linearGradient id="sG" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="{sky_top}"/><stop offset="100%" stop-color="{sky_bot}"/></linearGradient></defs>
              <rect width="1280" height="720" fill="url(#sG)"/>{stars}
              <rect x="0" y="465" width="1280" height="255" fill="#eab308" fill-opacity="0.4" stroke="#1e293b" stroke-width="4"/>
              <path d="M-20 500 L-20 55 Q270 -10 505 115 Q680 230 730 475 L-20 475 Z" fill="#a8a29e" stroke="#1e293b" stroke-width="5"/>
              <path d="M60 475 Q95 160 305 140 Q495 145 545 475 Z" fill="#292524" stroke="#1e293b" stroke-width="5"/>
            """
        if setting == "forest":
            return f"""
              <defs><linearGradient id="sG" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="{sky_top}"/><stop offset="100%" stop-color="{sky_bot}"/></linearGradient></defs>
              <rect width="1280" height="720" fill="url(#sG)"/>{stars}
              <circle cx="1100" cy="110" r="52" fill="#facc15" stroke="#1e293b" stroke-width="4"/>
              <path d="M-20 470 Q320 365 660 445 Q980 355 1300 455 L1300 720 L-20 720 Z" fill="#86efac" stroke="#1e293b" stroke-width="4"/>
              <path d="M-20 530 Q420 475 860 520 Q1100 490 1300 530 L1300 720 L-20 720 Z" fill="#4ade80" stroke="#1e293b" stroke-width="4"/>
              <rect x="115" y="290" width="34" height="190" rx="6" fill="#78350f" stroke="#1e293b" stroke-width="4"/>
              <circle cx="132" cy="245" r="76" fill="#22c55e" stroke="#1e293b" stroke-width="4"/>
              <circle cx="1090" cy="270" r="64" fill="#16a34a" stroke="#1e293b" stroke-width="4"/>
              <rect x="1076" y="325" width="28" height="150" rx="6" fill="#78350f" stroke="#1e293b" stroke-width="4"/>
            """
        if setting == "city_street":
            return f"""
              <defs><linearGradient id="sG" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="{sky_top}"/><stop offset="100%" stop-color="{sky_bot}"/></linearGradient></defs>
              <rect width="1280" height="720" fill="url(#sG)"/>{stars}
              <rect x="70" y="180" width="170" height="300" fill="#64748b" stroke="#1e293b" stroke-width="4"/>
              <rect x="260" y="120" width="190" height="360" fill="#94a3b8" stroke="#1e293b" stroke-width="4"/>
              <rect x="860" y="150" width="200" height="330" fill="#64748b" stroke="#1e293b" stroke-width="4"/>
              <rect x="1080" y="210" width="150" height="270" fill="#94a3b8" stroke="#1e293b" stroke-width="4"/>
              <rect x="0" y="480" width="1280" height="240" fill="#475569" stroke="#1e293b" stroke-width="4"/>
              <line x1="0" y1="590" x2="1280" y2="590" stroke="#fde047" stroke-width="6" stroke-dasharray="45 35"/>
            """
        if setting == "classroom":
            return f"""
              <rect width="1280" height="720" fill="#fef3c7"/>
              <rect x="0" y="490" width="1280" height="230" fill="#d97706" fill-opacity="0.35" stroke="#1e293b" stroke-width="4"/>
              <rect x="330" y="85" width="620" height="310" rx="10" fill="#1b3022" stroke="#78350f" stroke-width="12"/>
              <text x="640" y="150" text-anchor="middle" fill="#fde047" font-size="26" font-weight="800" font-family="monospace">KEY CONCEPT</text>
              <line x1="410" y1="180" x2="870" y2="180" stroke="#4a7358" stroke-width="3"/>
            """
        if setting == "laboratory":
            return f"""
              <rect width="1280" height="720" fill="#e0f2fe"/>
              <rect x="0" y="485" width="1280" height="235" fill="#cbd5e1" stroke="#1e293b" stroke-width="4"/>
              <rect x="90" y="85" width="320" height="210" rx="8" fill="#bae6fd" stroke="#1e293b" stroke-width="4"/>
              <rect x="440" y="385" width="420" height="110" rx="8" fill="#94a3b8" stroke="#1e293b" stroke-width="4"/>
            """
        if setting == "office_desk":
            return f"""
              <rect width="1280" height="720" fill="#f1f5f9"/>
              <rect x="110" y="80" width="420" height="240" rx="10" fill="#dbeafe" stroke="#1e293b" stroke-width="4"/>
              <rect x="0" y="485" width="1280" height="235" fill="#e2e8f0" stroke="#1e293b" stroke-width="4"/>
              <rect x="410" y="390" width="460" height="105" rx="8" fill="#b45309" stroke="#1e293b" stroke-width="4"/>
            """
        if setting == "mountain_peak":
            return f"""
              <defs><linearGradient id="sG" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="{sky_top}"/><stop offset="100%" stop-color="{sky_bot}"/></linearGradient></defs>
              <rect width="1280" height="720" fill="url(#sG)"/>{stars}
              <polygon points="80,560 390,170 700,560" fill="#94a3b8" stroke="#1e293b" stroke-width="4"/>
              <polygon points="315,265 390,170 465,265 425,250 390,280 355,250" fill="#ffffff" stroke="#1e293b" stroke-width="3"/>
              <polygon points="540,560 880,140 1220,560" fill="#64748b" stroke="#1e293b" stroke-width="4"/>
              <polygon points="800,240 880,140 960,240 915,225 880,255 845,225" fill="#ffffff" stroke="#1e293b" stroke-width="3"/>
              <rect x="0" y="510" width="1280" height="210" fill="{ground}" stroke="#1e293b" stroke-width="4"/>
            """
        # Default clean editorial stage / podium / home / market
        return f"""
          <defs><linearGradient id="sG" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#f8fafc"/><stop offset="100%" stop-color="#e2e8f0"/></linearGradient></defs>
          <rect width="1280" height="720" fill="url(#sG)"/>
          <rect x="0" y="495" width="1280" height="225" fill="{accent}" fill-opacity="0.14" stroke="#1e293b" stroke-width="4"/>
          <circle cx="640" cy="280" r="220" fill="{accent}" fill-opacity="0.08"/>
        """

    def _render_prop(self, prop: str, x: int, y: int, accent: str, board_label: str) -> str:
        safe_label = html_lib.escape(board_label[:18])
        if prop == "whiteboard":
            return f"""
            <g transform="translate({x}, {y})">
              <rect x="-120" y="-150" width="240" height="150" rx="8" fill="#ffffff" stroke="#1e293b" stroke-width="4.5"/>
              <line x1="-80" y1="0" x2="-100" y2="65" stroke="#1e293b" stroke-width="6" stroke-linecap="round"/>
              <line x1="80" y1="0" x2="100" y2="65" stroke="#1e293b" stroke-width="6" stroke-linecap="round"/>
              <text x="0" y="-95" text-anchor="middle" fill="{accent}" font-size="18" font-weight="900">{safe_label}</text>
              <path d="M-80 -40 L-30 -65 L20 -45 L75 -80" fill="none" stroke="#1e293b" stroke-width="4" stroke-linecap="round"/>
            </g>"""
        if prop == "chart_rising":
            return f"""
            <g transform="translate({x}, {y})">
              <rect x="-105" y="-130" width="210" height="140" rx="10" fill="#ffffff" stroke="#1e293b" stroke-width="4"/>
              <rect x="-75" y="-50" width="26" height="40" fill="#94a3b8" stroke="#1e293b" stroke-width="2.5"/>
              <rect x="-32" y="-75" width="26" height="65" fill="#38bdf8" stroke="#1e293b" stroke-width="2.5"/>
              <rect x="11" y="-105" width="26" height="95" fill="{accent}" stroke="#1e293b" stroke-width="2.5"/>
              <path d="M-75 -65 L-20 -90 L45 -118" fill="none" stroke="#16a34a" stroke-width="5" stroke-linecap="round"/>
            </g>"""
        if prop == "chart_falling":
            return f"""
            <g transform="translate({x}, {y})">
              <rect x="-105" y="-130" width="210" height="140" rx="10" fill="#ffffff" stroke="#1e293b" stroke-width="4"/>
              <path d="M-75 -105 L-20 -75 L20 -85 L70 -30" fill="none" stroke="#dc2626" stroke-width="6" stroke-linecap="round"/>
              <circle cx="70" cy="-30" r="8" fill="#dc2626"/>
            </g>"""
        if prop == "laptop":
            return f"""
            <g transform="translate({x}, {y})">
              <rect x="-65" y="-85" width="130" height="82" rx="6" fill="#0f172a" stroke="#1e293b" stroke-width="4"/>
              <path d="M-40 -55 L-15 -42 L-40 -28 M-5 -28 L25 -28" fill="none" stroke="#4ade80" stroke-width="4" stroke-linecap="round"/>
              <polygon points="-85,0 85,0 100,18 -100,18" fill="#cbd5e1" stroke="#1e293b" stroke-width="3.5"/>
            </g>"""
        if prop == "rocket":
            return f"""
            <g transform="translate({x}, {y - 40})"><g style="animation: floatBob 2s ease-in-out infinite alternate;">
              <path d="M0 -85 Q32 -35 28 35 L-28 35 Q-32 -35 0 -85 Z" fill="#ffffff" stroke="#1e293b" stroke-width="4"/>
              <circle cx="0" cy="-22" r="14" fill="#38bdf8" stroke="#1e293b" stroke-width="3.5"/>
              <polygon points="-28,15 -50,45 -22,35" fill="{accent}" stroke="#1e293b" stroke-width="3.5"/>
              <polygon points="28,15 50,45 22,35" fill="{accent}" stroke="#1e293b" stroke-width="3.5"/>
              <path d="M-14 35 Q0 82 14 35 Z" fill="#f97316" stroke="#1e293b" stroke-width="3"/>
            </g></g>"""
        if prop == "lightbulb_idea":
            return f"""
            <g transform="translate({x}, {y - 70})"><g style="animation: floatBob 1.8s ease-in-out infinite alternate;">
              <circle cx="0" cy="-20" r="36" fill="#fde047" stroke="#1e293b" stroke-width="4"/>
              <rect x="-14" y="12" width="28" height="18" rx="4" fill="#94a3b8" stroke="#1e293b" stroke-width="3.5"/>
              <line x1="0" y1="-72" x2="0" y2="-88" stroke="#f59e0b" stroke-width="5" stroke-linecap="round"/>
              <line x1="48" y1="-35" x2="62" y2="-45" stroke="#f59e0b" stroke-width="5" stroke-linecap="round"/>
              <line x1="-48" y1="-35" x2="-62" y2="-45" stroke="#f59e0b" stroke-width="5" stroke-linecap="round"/>
            </g></g>"""
        if prop == "money_bag":
            return f"""
            <g transform="translate({x}, {y})">
              <path d="M-24 -65 L24 -65 L14 -40 Q52 -10 42 40 L-42 40 Q-52 -10 -14 -40 Z" fill="#fbbf24" stroke="#1e293b" stroke-width="4"/>
              <text x="0" y="14" text-anchor="middle" fill="#1e293b" font-size="34" font-weight="900">₹</text>
            </g>"""
        if prop == "lock_vault":
            return f"""
            <g transform="translate({x}, {y})">
              <path d="M-30 -40 L-30 -70 A30 30 0 0 1 30 -70 L30 -40" fill="none" stroke="#64748b" stroke-width="10"/>
              <rect x="-48" y="-42" width="96" height="82" rx="12" fill="{accent}" stroke="#1e293b" stroke-width="4"/>
              <circle cx="0" cy="-5" r="12" fill="#ffffff" stroke="#1e293b" stroke-width="3"/>
            </g>"""
        if prop == "campfire":
            return f"""
            <g transform="translate({x}, {y + 20})">
              <ellipse cx="-18" cy="10" rx="16" ry="8" fill="#78716c" stroke="#1e293b" stroke-width="3"/>
              <ellipse cx="18" cy="10" rx="16" ry="8" fill="#78716c" stroke="#1e293b" stroke-width="3"/>
              <path d="M-16 4 Q-6 -36 4 -8 Q14 -40 18 4 Z" fill="#f97316" stroke="#1e293b" stroke-width="3" style="animation: fireFlicker 0.6s ease-in-out infinite alternate;"/>
            </g>"""
        if prop == "wooden_gate":
            return f"""
            <g transform="translate({x}, {y})" stroke="#1e293b" stroke-width="3.5">
              <rect x="-95" y="-120" width="16" height="170" rx="4" fill="#a16207"/>
              <rect x="-45" y="-100" width="14" height="150" rx="4" fill="#a16207"/>
              <rect x="5" y="-100" width="14" height="150" rx="4" fill="#a16207"/>
              <rect x="55" y="-120" width="16" height="170" rx="4" fill="#a16207"/>
              <rect x="-110" y="-85" width="195" height="14" rx="4" fill="#ca8a04"/>
              <rect x="-110" y="-30" width="195" height="14" rx="4" fill="#ca8a04"/>
            </g>"""
        if prop == "gear_machine":
            return f"""
            <g transform="translate({x}, {y - 40})" style="animation: spinSlow 8s linear infinite;">
              <circle cx="0" cy="0" r="48" fill="{accent}" fill-opacity="0.25" stroke="#1e293b" stroke-width="4" stroke-dasharray="16 10"/>
              <circle cx="0" cy="0" r="20" fill="#ffffff" stroke="#1e293b" stroke-width="4"/>
            </g>"""
        if prop == "microscope":
            return f"""
            <g transform="translate({x}, {y})">
              <rect x="-45" y="18" width="90" height="18" rx="5" fill="#475569" stroke="#1e293b" stroke-width="3.5"/>
              <path d="M18 18 Q40 -40 8 -85" fill="none" stroke="#334155" stroke-width="12" stroke-linecap="round"/>
              <rect x="-12" y="-95" width="24" height="65" rx="4" fill="#ffffff" stroke="#1e293b" stroke-width="3.5" transform="rotate(20)"/>
            </g>"""
        if prop == "trophy":
            return f"""
            <g transform="translate({x}, {y - 25})" style="animation: floatBob 2s ease-in-out infinite alternate;">
              <path d="M-36 -55 L36 -55 L24 0 Q0 18 -24 0 Z" fill="#facc15" stroke="#1e293b" stroke-width="4"/>
              <rect x="-10" y="10" width="20" height="24" fill="#facc15" stroke="#1e293b" stroke-width="3.5"/>
              <rect x="-28" y="34" width="56" height="14" rx="4" fill="#78350f" stroke="#1e293b" stroke-width="3.5"/>
            </g>"""
        # books_stack / magnifying_glass / shield / fallback
        return f"""
        <g transform="translate({x}, {y})">
          <rect x="-55" y="-22" width="110" height="24" rx="4" fill="{accent}" stroke="#1e293b" stroke-width="3.5"/>
          <rect x="-48" y="-48" width="96" height="24" rx="4" fill="#38bdf8" stroke="#1e293b" stroke-width="3.5"/>
          <rect x="-40" y="-74" width="80" height="24" rx="4" fill="#facc15" stroke="#1e293b" stroke-width="3.5"/>
        </g>"""

    def _render_character(self, char: Dict[str, Any], accent: str) -> str:
        role = char["role"]
        pose = char["pose"]
        expr = char["expression"]
        pos = char["position"]
        callout = char.get("callout", "")

        if role == "bird_eagle":
            return f"""
            <g transform="translate(620, 150)"><g style="animation: birdFly 2.8s ease-in-out infinite alternate;">
              <path d="M-55 5 Q-25 -38 0 -6 Q25 -38 55 5 Q22 -12 0 10 Q-22 -12 -55 5 Z" fill="#1e293b"/>
              <polygon points="6,-2 20,2 6,6" fill="{accent}"/>
            </g></g>"""

        x = 260 if pos == "left" else (990 if pos == "right" else 640)
        y = 435

        # Pose-specific arm & leg paths
        if pose == "celebrating_arms_up":
            arms = '<path d="M-32 8 Q-68 -45 -52 -95" fill="none" stroke="#1e293b" stroke-width="8" stroke-linecap="round"/><path d="M32 8 Q68 -45 52 -95" fill="none" stroke="#1e293b" stroke-width="8" stroke-linecap="round"/>'
            legs = '<line x1="-18" y1="88" x2="-30" y2="160" stroke="#1e293b" stroke-width="9" stroke-linecap="round"/><line x1="18" y1="88" x2="30" y2="160" stroke="#1e293b" stroke-width="9" stroke-linecap="round"/>'
        elif pose == "pointing_prop":
            dir_x = 120 if pos == "left" else -120
            arms = f'<path d="M-28 12 Q-60 40 -26 75" fill="none" stroke="#1e293b" stroke-width="8" stroke-linecap="round"/><g transform="translate(28, 10)"><g class="char-arm"><path d="M0 0 Q{dir_x//2} -18 {dir_x} -38" fill="none" stroke="#1e293b" stroke-width="8" stroke-linecap="round"/><circle cx="{dir_x}" cy="-38" r="8" fill="#1e293b"/></g></g>'
            legs = '<line x1="-16" y1="88" x2="-22" y2="162" stroke="#1e293b" stroke-width="9" stroke-linecap="round"/><line x1="16" y1="88" x2="24" y2="162" stroke="#1e293b" stroke-width="9" stroke-linecap="round"/>'
        elif pose == "thinking_scratch_head":
            arms = '<path d="M-30 10 Q-85 -35 -48 -98" fill="none" stroke="#1e293b" stroke-width="8" stroke-linecap="round"/><path d="M30 10 Q52 48 40 85" fill="none" stroke="#1e293b" stroke-width="8" stroke-linecap="round"/>'
            legs = '<line x1="-16" y1="88" x2="-20" y2="160" stroke="#1e293b" stroke-width="9" stroke-linecap="round"/><line x1="16" y1="88" x2="20" y2="160" stroke="#1e293b" stroke-width="9" stroke-linecap="round"/>'
        elif pose == "shocked_hands_up":
            arms = '<path d="M-30 10 Q-75 -30 -58 -75" fill="none" stroke="#1e293b" stroke-width="8" stroke-linecap="round"/><path d="M30 10 Q75 -30 58 -75" fill="none" stroke="#1e293b" stroke-width="8" stroke-linecap="round"/>'
            legs = '<line x1="-18" y1="88" x2="-34" y2="160" stroke="#1e293b" stroke-width="9" stroke-linecap="round"/><line x1="18" y1="88" x2="34" y2="160" stroke="#1e293b" stroke-width="9" stroke-linecap="round"/>'
        elif pose in ("walking", "running"):
            arms = '<path d="M-26 12 L-64 46" fill="none" stroke="#1e293b" stroke-width="8" stroke-linecap="round"/><path d="M26 12 L68 -18" fill="none" stroke="#1e293b" stroke-width="8" stroke-linecap="round"/>'
            legs = '<line x1="-10" y1="88" x2="-46" y2="158" stroke="#1e293b" stroke-width="9" stroke-linecap="round"/><line x1="10" y1="88" x2="48" y2="150" stroke="#1e293b" stroke-width="9" stroke-linecap="round"/>'
        else:
            arms = '<path d="M-30 12 Q-58 45 -30 82" fill="none" stroke="#1e293b" stroke-width="8" stroke-linecap="round"/><g transform="translate(30, 12)"><g class="char-arm"><path d="M0 0 Q55 -16 95 -36" fill="none" stroke="#1e293b" stroke-width="8" stroke-linecap="round"/></g></g>'
            legs = '<line x1="-16" y1="88" x2="-22" y2="162" stroke="#1e293b" stroke-width="9" stroke-linecap="round"/><line x1="16" y1="88" x2="24" y2="162" stroke="#1e293b" stroke-width="9" stroke-linecap="round"/>'

        # Role Outfit / Head styling
        if role == "caveman":
            torso = '<path d="M-36 -10 L36 -10 L48 98 L28 86 L12 100 L0 84 L-16 100 L-32 86 L-46 98 Z" fill="#b45309" stroke="#1e293b" stroke-width="4"/>'
            hair = '<path d="M-66 -86 Q-76 -134 -36 -138 Q-14 -162 10 -140 Q42 -158 58 -128 Q80 -116 66 -78 Q48 -100 22 -106 Q-4 -116 -30 -104 Q-54 -98 -66 -86 Z" fill="#78350f" stroke="#1e293b" stroke-width="4"/>'
        elif role == "scientist":
            torso = '<path d="M-32 -10 L32 -10 L38 98 L-38 98 Z" fill="#ffffff" stroke="#1e293b" stroke-width="4"/><line x1="0" y1="-10" x2="0" y2="98" stroke="#94a3b8" stroke-width="3"/>'
            hair = '<circle cx="-18" cy="-74" r="14" fill="none" stroke="#1e293b" stroke-width="3.5"/><circle cx="20" cy="-74" r="14" fill="none" stroke="#1e293b" stroke-width="3.5"/><line x1="-4" y1="-74" x2="6" y2="-74" stroke="#1e293b" stroke-width="3.5"/>'
        elif role == "robot":
            torso = f'<rect x="-36" y="-12" width="72" height="96" rx="12" fill="{accent}" stroke="#1e293b" stroke-width="4"/><circle cx="0" cy="36" r="16" fill="#fde047" stroke="#1e293b" stroke-width="3"/>'
            hair = '<line x1="0" y1="-138" x2="0" y2="-165" stroke="#1e293b" stroke-width="4"/><circle cx="0" cy="-168" r="8" fill="#ef4444" stroke="#1e293b" stroke-width="3"/>'
        elif role == "creator":
            torso = f'<rect x="-32" y="-12" width="64" height="98" rx="14" fill="{accent}" stroke="#1e293b" stroke-width="4"/>'
            hair = '<path d="M-56 -112 Q0 -158 56 -112" fill="none" stroke="#1e293b" stroke-width="10" stroke-linecap="round"/>'
        else:
            torso = '<line x1="0" y1="-12" x2="0" y2="90" stroke="#1e293b" stroke-width="10" stroke-linecap="round"/>'
            hair = ''

        # Expressions
        if expr == "talking":
            mouth = '<g transform="translate(0, -48)"><ellipse cx="0" cy="0" rx="18" ry="10" fill="#e11d48" stroke="#1e293b" stroke-width="3.5" class="puppet-mouth"/></g>'
            brows = '<path d="M-30 -96 Q-18 -104 -8 -96" fill="none" stroke="#1e293b" stroke-width="3.5" stroke-linecap="round"/><path d="M10 -96 Q22 -104 32 -96" fill="none" stroke="#1e293b" stroke-width="3.5" stroke-linecap="round"/>'
        elif expr in ("confused", "shocked"):
            mouth = '<ellipse cx="0" cy="-46" rx="14" ry="9" fill="#1e293b"/>'
            brows = '<path d="M-30 -92 L-10 -100" stroke="#1e293b" stroke-width="4" stroke-linecap="round"/><path d="M10 -100 L30 -92" stroke="#1e293b" stroke-width="4" stroke-linecap="round"/>'
        else:
            mouth = '<path d="M-20 -52 Q0 -34 20 -52" fill="none" stroke="#1e293b" stroke-width="4" stroke-linecap="round"/>'
            brows = '<path d="M-30 -96 Q-18 -104 -8 -96" fill="none" stroke="#1e293b" stroke-width="3.5" stroke-linecap="round"/><path d="M10 -96 Q22 -104 32 -96" fill="none" stroke="#1e293b" stroke-width="3.5" stroke-linecap="round"/>'

        callout_svg = ""
        if callout:
            safe_c = html_lib.escape(callout)
            callout_svg = f'<g transform="translate(68, -145)"><circle cx="0" cy="0" r="22" fill="#ffffff" stroke="#1e293b" stroke-width="3.5"/><text x="0" y="7" text-anchor="middle" fill="{accent}" font-size="22" font-weight="900">{safe_c}</text></g>'

        anim_cls = "char-left" if pos == "left" else "char-right"
        return f"""
        <g transform="translate({x}, {y})"><g class="{anim_cls}">
          {legs}{torso}{arms}
          <circle cx="0" cy="-76" r="64" fill="#ffffff" stroke="#1e293b" stroke-width="4.5"/>
          {hair}{brows}
          <circle cx="-18" cy="-76" r="6.5" fill="#1e293b"/>
          <circle cx="20" cy="-76" r="6.5" fill="#1e293b"/>
          {mouth}{callout_svg}
        </g></g>"""

    def _render_ambient_particles(self, setting: str, accent: str) -> str:
        """Generates subtle animated particles (fireflies, stars, embers, data sparks)."""
        if setting == "cave":
            coords = [(830, 470, 3.2), (865, 445, 2.5), (890, 480, 3.0), (845, 420, 2.2)]
            color = "#fb923c"
        elif setting == "space":
            coords = [(210, 140, 2.5), (520, 95, 3.5), (820, 175, 2.8), (1120, 130, 3.0), (390, 240, 2.0)]
            color = "#fde047"
        elif setting in ("forest", "mountain_peak"):
            coords = [(190, 260, 4.0), (420, 190, 3.5), (760, 240, 4.0), (980, 310, 3.2), (610, 160, 3.0)]
            color = "#fef08a"
        else:
            coords = [(180, 170, 3.5), (540, 130, 3.0), (890, 190, 3.5), (1090, 260, 3.0)]
            color = accent

        particles = []
        for idx, (cx, cy, r) in enumerate(coords):
            dur = 2.4 + (idx % 3) * 0.7
            particles.append(
                f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}" opacity="0.75" '
                f'style="animation: floatBob {dur:.1f}s ease-in-out infinite alternate;"/>'
            )
        return "".join(particles)

    def compose_scene_html(
        self,
        prompt: str,
        narration: str,
        subtitle_text: str,
        scene_number: int,
        total_scenes: int,
        width: int,
        height: int,
        actual_duration: float,
        speech_time_ms: int,
        title: str,
        theme: Dict[str, Any],
        style_info: Dict[str, Any],
        choreography: Optional[Dict[str, Any]] = None,
    ) -> str:
        spec = choreography or self.infer_choreography(
            prompt=prompt,
            narration=narration,
            subtitle_text=subtitle_text,
            scene_number=scene_number,
            total_scenes=total_scenes,
            title=title,
            style_info=style_info,
        )
        accent = theme["accent"]
        env_svg = self._render_environment(spec["setting"], spec["time_of_day"], accent)
        particles_svg = self._render_ambient_particles(spec["setting"], accent)

        # Place props cleanly in center / midground
        prop_coords = [(640, 445), (475, 455), (805, 455)]
        props_svg = "".join(
            self._render_prop(p, prop_coords[idx][0], prop_coords[idx][1], accent, spec["board_label"])
            for idx, p in enumerate(spec["props"][:3])
        )
        chars_svg = "".join(self._render_character(c, accent) for c in spec["characters"])

        cam = spec["camera_action"]
        if cam == "pan_right":
            cam_kf = "0% { transform: scale(1.06) translateX(-18px); } 100% { transform: scale(1.06) translateX(18px); }"
        elif cam == "pan_left":
            cam_kf = "0% { transform: scale(1.06) translateX(18px); } 100% { transform: scale(1.06) translateX(-18px); }"
        elif cam == "zoom_out":
            cam_kf = "0% { transform: scale(1.08); } 100% { transform: scale(1.0); }"
        elif cam == "shake_impact":
            cam_kf = "0% { transform: scale(1.02) translate(0,0); } 8% { transform: scale(1.03) translate(-6px,4px); } 16% { transform: scale(1.03) translate(5px,-4px); } 100% { transform: scale(1.05) translate(0,0); }"
        else:
            cam_kf = "0% { transform: scale(1.0); } 100% { transform: scale(1.05); }"

        raw_sub = (subtitle_text or narration or prompt or "").strip()[:135]
        clean_sub = html_lib.escape(raw_sub)

        # Kinetic Callout Banner (2-4 punchy words from current scene)
        callout_text = html_lib.escape(spec["board_label"])
        style_name = html_lib.escape(style_info.get("name", "2D Story"))

        # Highlight a focal word in the subtitle bar
        words = raw_sub.split()
        focus_word = next((w for w in words if len(w) >= 4), "")
        if focus_word:
            esc_focus = html_lib.escape(focus_word)
            formatted_sub = clean_sub.replace(esc_focus, f'<span class="sub-highlight">{esc_focus}</span>', 1)
        else:
            formatted_sub = clean_sub

        return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>2D Stickman Story Stage</title>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; user-select: none; }}
    body, html {{
      width: 100%; height: 100%; overflow: hidden; background: #0f172a;
      font-family: -apple-system, BlinkMacSystemFont, "Inter", "Nirmala UI", "Noto Sans Malayalam", sans-serif;
    }}
    #camera-rig {{
      width: {width}px; height: {height}px; position: relative; overflow: hidden;
      animation: camMove {actual_duration:.1f}s ease-out forwards;
    }}
    @keyframes camMove {{ {cam_kf} }}
    @keyframes cloudDrift {{ 0% {{ transform: translateX(0); }} 100% {{ transform: translateX(45px); }} }}
    @keyframes fireFlicker {{ 0% {{ transform: scaleY(1); }} 100% {{ transform: scaleY(1.16) scaleX(0.95); }} }}
    @keyframes birdFly {{ 0% {{ transform: translate(-25px, 10px) rotate(-4deg); }} 100% {{ transform: translate(35px, -12px) rotate(4deg); }} }}
    @keyframes floatBob {{ 0% {{ transform: translateY(0px); }} 100% {{ transform: translateY(-14px); }} }}
    @keyframes spinSlow {{ 0% {{ transform: rotate(0deg); }} 100% {{ transform: rotate(360deg); }} }}
    @keyframes charBob {{ 0% {{ transform: translateY(0); }} 100% {{ transform: translateY(-6px); }} }}
    @keyframes armWave {{ 0% {{ transform: rotate(0deg); }} 100% {{ transform: rotate(-18deg); }} }}
    @keyframes mouthTalk {{ 0%, 100% {{ transform: scaleY(0.35); }} 50% {{ transform: scaleY(1.25); }} }}
    @keyframes popBanner {{
      0% {{ opacity: 0; transform: translateY(-18px) scale(0.86); }}
      70% {{ opacity: 1; transform: translateY(3px) scale(1.03); }}
      100% {{ opacity: 1; transform: translateY(0) scale(1); }}
    }}
    .char-left {{ animation: charBob 2.2s ease-in-out infinite alternate; transform-origin: bottom center; transform-box: fill-box; }}
    .char-right {{ animation: charBob 2.6s ease-in-out infinite alternate-reverse; transform-origin: bottom center; transform-box: fill-box; }}
    .char-arm {{ animation: armWave 1.6s ease-in-out infinite alternate; transform-origin: 0px 0px; }}
    .puppet-mouth {{ animation: mouthTalk 0.28s infinite ease-in-out; transform-origin: center; transform-box: fill-box; }}
    .kinetic-hud {{
      position: absolute; top: 24px; left: 32px; right: 32px;
      display: flex; justify-content: space-between; align-items: flex-start;
      z-index: 25; pointer-events: none;
    }}
    .kinetic-callout {{
      background: rgba(15, 23, 42, 0.88);
      border: 2.5px solid {accent};
      border-radius: 16px;
      padding: 10px 22px;
      box-shadow: 0 10px 28px rgba(0,0,0,0.32);
      animation: popBanner 0.65s cubic-bezier(0.16, 1, 0.3, 1) forwards;
    }}
    .kinetic-kicker {{
      font-size: 10px; font-weight: 800; letter-spacing: 0.16em;
      text-transform: uppercase; color: {accent}; margin-bottom: 2px;
    }}
    .kinetic-title {{
      font-size: 24px; font-weight: 900; letter-spacing: -0.02em;
      color: #ffffff; text-shadow: 0 2px 8px rgba(0,0,0,0.4);
    }}
    .scene-pill {{
      background: rgba(15, 23, 42, 0.85); color: #e2e8f0;
      border: 1.5px solid rgba(255,255,255,0.22); border-radius: 9999px;
      padding: 7px 16px; font-size: 11px; font-weight: 800; letter-spacing: 0.12em;
    }}
    .subtitle-bar {{
      position: absolute; bottom: 26px; left: 50%; transform: translateX(-50%);
      max-width: 90%; background: rgba(15, 23, 42, 0.9);
      border: 2px solid rgba(255, 255, 255, 0.25); border-radius: 9999px;
      padding: 12px 30px; color: #ffffff; font-size: 20px; font-weight: 700;
      text-align: center; box-shadow: 0 12px 30px rgba(0,0,0,0.28); z-index: 20;
    }}
    .sub-highlight {{
      color: #fde047;
      text-decoration: underline;
      text-decoration-color: {accent};
      text-underline-offset: 4px;
    }}
  </style>
</head>
<body>
  <div id="camera-rig">
    <div class="kinetic-hud">
      <div class="kinetic-callout">
        <div class="kinetic-kicker">SCENE {scene_number:02d} • {style_name}</div>
        <div class="kinetic-title">{callout_text}</div>
      </div>
      <div class="scene-pill">{scene_number:02d} / {total_scenes:02d}</div>
    </div>

    <svg width="{width}" height="{height}" viewBox="0 0 1280 720" preserveAspectRatio="xMidYMid slice">
      {env_svg}
      {particles_svg}
      {props_svg}
      {chars_svg}
    </svg>
    <div class="subtitle-bar">{formatted_sub}</div>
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


stickman_scene_composer = StickmanSceneComposer()
