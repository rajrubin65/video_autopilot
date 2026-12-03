import json
from pathlib import Path
from typing import Dict, Any, List, Optional

STYLES_JSON_PATH = Path(__file__).resolve().parent.parent.parent / "static" / "opuscar_styles.json"

DEFAULT_FONT_STACK = (
    '-apple-system, BlinkMacSystemFont, "Inter", "Nirmala UI", '
    '"Noto Sans Malayalam", "Kartika", "Segoe UI", Roboto, Helvetica, Arial, sans-serif'
)
MONO_FONT_STACK = (
    '"JetBrains Mono", "Fira Code", "Consolas", "Nirmala UI", "Noto Sans Malayalam", monospace'
)
SERIF_FONT_STACK = (
    '"Georgia", "Playfair Display", "Nirmala UI", "Noto Sans Malayalam", serif'
)

CATEGORY_THEMES: Dict[str, Dict[str, Any]] = {
    "Edit & Documentary": {
        "bg": "#f8fafc",
        "surface": "#ffffff",
        "border": "#e2e8f0",
        "text_primary": "#0f172a",
        "text_muted": "#475569",
        "accent": "#e11d48",
        "three_wire": "0x94a3b8",
        "three_ring": "0xe11d48",
        "three_particle": "0x64748b",
        "is_dark": False,
        "font_family": DEFAULT_FONT_STACK,
        "texture": "swiss-grid",
        "show_puppet": True,
    },
    "Painting & Illustration": {
        "bg": "#fdf8f0",
        "surface": "#fffdf9",
        "border": "#e7dcc8",
        "text_primary": "#292524",
        "text_muted": "#57534e",
        "accent": "#d97706",
        "three_wire": "0xd6d3d1",
        "three_ring": "0xd97706",
        "three_particle": "0xa8a29e",
        "is_dark": False,
        "font_family": SERIF_FONT_STACK,
        "texture": "warm-paper",
        "show_puppet": True,
    },
    "Sketch & Board": {
        "bg": "#f4f6f8",
        "surface": "#ffffff",
        "border": "#cbd5e1",
        "text_primary": "#1e293b",
        "text_muted": "#64748b",
        "accent": "#2563eb",
        "three_wire": "0x94a3b8",
        "three_ring": "0x2563eb",
        "three_particle": "0x64748b",
        "is_dark": False,
        "font_family": DEFAULT_FONT_STACK,
        "texture": "dot-grid",
        "show_puppet": True,
    },
    "Traditional Crafts": {
        "bg": "#faf6ee",
        "surface": "#fffcf5",
        "border": "#e2d5be",
        "text_primary": "#1c1917",
        "text_muted": "#57534e",
        "accent": "#b91c1c",
        "three_wire": "0xa8a29e",
        "three_ring": "0xb91c1c",
        "three_particle": "0x78716c",
        "is_dark": False,
        "font_family": SERIF_FONT_STACK,
        "texture": "warm-paper",
        "show_puppet": True,
    },
    "Print & Printmaking": {
        "bg": "#f5f2eb",
        "surface": "#fcfaf5",
        "border": "#d6d0c4",
        "text_primary": "#18181b",
        "text_muted": "#52525b",
        "accent": "#ea580c",
        "three_wire": "0xa1a1aa",
        "three_ring": "0xea580c",
        "three_particle": "0x71717a",
        "is_dark": False,
        "font_family": SERIF_FONT_STACK,
        "texture": "halftone",
        "show_puppet": True,
    },
    "Graphic & Type": {
        "bg": "#f8fafc",
        "surface": "#ffffff",
        "border": "#cbd5e1",
        "text_primary": "#09090b",
        "text_muted": "#52525b",
        "accent": "#dc2626",
        "three_wire": "0x94a3b8",
        "three_ring": "0xdc2626",
        "three_particle": "0x475569",
        "is_dark": False,
        "font_family": DEFAULT_FONT_STACK,
        "texture": "swiss-grid",
        "show_puppet": True,
    },
    "Line Diagrams": {
        "bg": "#0b2545",
        "surface": "#10315a",
        "border": "#2a5a96",
        "text_primary": "#f0f9ff",
        "text_muted": "#93c5fd",
        "accent": "#38bdf8",
        "three_wire": "0x38bdf8",
        "three_ring": "0x7dd3fc",
        "three_particle": "0xbae6fd",
        "is_dark": True,
        "font_family": MONO_FONT_STACK,
        "texture": "blueprint-grid",
        "show_puppet": False,
    },
    "Cartoons": {
        "bg": "#fffbeb",
        "surface": "#ffffff",
        "border": "#1e293b",
        "text_primary": "#0f172a",
        "text_muted": "#475569",
        "accent": "#f43f5e",
        "three_wire": "0xf59e0b",
        "three_ring": "0xf43f5e",
        "three_particle": "0x0ea5e9",
        "is_dark": False,
        "font_family": DEFAULT_FONT_STACK,
        "texture": "dot-grid",
        "show_puppet": True,
    },
    "Games": {
        "bg": "#0f172a",
        "surface": "#1e293b",
        "border": "#38bdf8",
        "text_primary": "#f8fafc",
        "text_muted": "#94a3b8",
        "accent": "#22c55e",
        "three_wire": "0x22c55e",
        "three_ring": "0x38bdf8",
        "three_particle": "0xa855f7",
        "is_dark": True,
        "font_family": MONO_FONT_STACK,
        "texture": "crt-scanlines",
        "show_puppet": True,
    },
    "Film & Tape": {
        "bg": "#141414",
        "surface": "#1f1f1f",
        "border": "#3f3f46",
        "text_primary": "#f4f4f5",
        "text_muted": "#a1a1aa",
        "accent": "#f59e0b",
        "three_wire": "0x71717a",
        "three_ring": "0xf59e0b",
        "three_particle": "0xd4d4d8",
        "is_dark": True,
        "font_family": MONO_FONT_STACK,
        "texture": "film-grain",
        "show_puppet": True,
    },
    "Screens & Interfaces": {
        "bg": "#09090b",
        "surface": "#18181b",
        "border": "#27272a",
        "text_primary": "#fafafa",
        "text_muted": "#a1a1aa",
        "accent": "#3b82f6",
        "three_wire": "0x3b82f6",
        "three_ring": "0x60a5fa",
        "three_particle": "0x93c5fd",
        "is_dark": True,
        "font_family": DEFAULT_FONT_STACK,
        "texture": "tech-grid",
        "show_puppet": True,
    },
    "Light & Lines": {
        "bg": "#050814",
        "surface": "#0b1124",
        "border": "#1e3a8a",
        "text_primary": "#f8fafc",
        "text_muted": "#93c5fd",
        "accent": "#06b6d4",
        "three_wire": "0x06b6d4",
        "three_ring": "0x8b5cf6",
        "three_particle": "0x22d3ee",
        "is_dark": True,
        "font_family": MONO_FONT_STACK,
        "texture": "tech-grid",
        "show_puppet": False,
    },
    "3D & Miniature": {
        "bg": "#f1f5f9",
        "surface": "#ffffff",
        "border": "#e2e8f0",
        "text_primary": "#0f172a",
        "text_muted": "#475569",
        "accent": "#6366f1",
        "three_wire": "0x6366f1",
        "three_ring": "0xec4899",
        "three_particle": "0x64748b",
        "is_dark": False,
        "font_family": DEFAULT_FONT_STACK,
        "texture": "swiss-grid",
        "show_puppet": True,
    },
    "Instruments & Evidence": {
        "bg": "#0c141c",
        "surface": "#13202c",
        "border": "#264057",
        "text_primary": "#ecfeff",
        "text_muted": "#94a3b8",
        "accent": "#10b981",
        "three_wire": "0x10b981",
        "three_ring": "0x34d399",
        "three_particle": "0x6ee7b7",
        "is_dark": True,
        "font_family": MONO_FONT_STACK,
        "texture": "blueprint-grid",
        "show_puppet": False,
    },
    "Data & Maps": {
        "bg": "#f8fafc",
        "surface": "#ffffff",
        "border": "#cbd5e1",
        "text_primary": "#0f172a",
        "text_muted": "#475569",
        "accent": "#0284c7",
        "three_wire": "0x0284c7",
        "three_ring": "0x0ea5e9",
        "three_particle": "0x64748b",
        "is_dark": False,
        "font_family": DEFAULT_FONT_STACK,
        "texture": "dot-grid",
        "show_puppet": True,
    },
}

# Signature style overrides for distinct iconic styles
SLUG_OVERRIDES: Dict[str, Dict[str, Any]] = {
    "chalkboard": {
        "bg": "#1b3022",
        "surface": "#233d2c",
        "border": "#4a7358",
        "text_primary": "#f8fafc",
        "text_muted": "#cbd5e1",
        "accent": "#fde047",
        "three_wire": "0xfde047",
        "three_ring": "0xfef08a",
        "three_particle": "0xe2e8f0",
        "is_dark": True,
        "texture": "dot-grid",
    },
    "ascii-crt": {
        "bg": "#031005",
        "surface": "#071a0a",
        "border": "#166534",
        "text_primary": "#4ade80",
        "text_muted": "#22c55e",
        "accent": "#4ade80",
        "three_wire": "0x22c55e",
        "three_ring": "0x4ade80",
        "three_particle": "0x86efac",
        "is_dark": True,
        "font_family": MONO_FONT_STACK,
        "texture": "crt-scanlines",
        "show_puppet": False,
    },
}


class OpuscarStyleRegistry:
    """Registry of all 99 video styles from lemomo-ai/lemo-opuscar."""

    def __init__(self) -> None:
        self._styles: List[Dict[str, Any]] = []
        self._by_slug: Dict[str, Dict[str, Any]] = {}
        self._by_name: Dict[str, Dict[str, Any]] = {}
        self._load()

    def _load(self) -> None:
        if not STYLES_JSON_PATH.exists():
            return
        raw = json.loads(STYLES_JSON_PATH.read_text(encoding="utf-8"))
        for item in raw:
            entry = {
                "slug": item.get("slug", ""),
                "num": item.get("num", ""),
                "name": item.get("en", ""),
                "category": item.get("cat_en", "Edit & Documentary"),
                "description": item.get("line", ""),
                "uses": item.get("uses", []),
                "duration_hint": item.get("dur", 60.0),
            }
            self._styles.append(entry)
            self._by_slug[entry["slug"].lower()] = entry
            self._by_name[entry["name"].lower()] = entry

    def list_styles(self) -> List[Dict[str, Any]]:
        """Returns the Top 5 curated Claude YouTube video styles with real preview stills and demo films."""
        top_5_slugs = [
            "stick-explainer",
            "rubber-hose",
            "swiss-motion",
            "blueprint",
            "chalkboard",
        ]
        selected = [self._by_slug[s] for s in top_5_slugs if s in self._by_slug]
        if not selected:
            selected = self._styles[:5]

        enriched: List[Dict[str, Any]] = []
        for s in selected:
            slug = s["slug"]
            theme = self.get_style_theme(slug)
            cat = s.get("category", "")
            if cat in ("Cartoons", "Print & Printmaking", "Games"):
                card_radius, card_border_w = "6px", "2px"
            elif cat in ("Line Diagrams", "Instruments & Evidence", "Light & Lines") or slug == "ascii-crt":
                card_radius, card_border_w = "3px", "2px"
            elif cat in ("Painting & Illustration", "Traditional Crafts"):
                card_radius, card_border_w = "10px", "2px"
            else:
                card_radius, card_border_w = "14px", "1px"

            enriched.append({
                **s,
                "preview_image_url": f"https://raw.githubusercontent.com/lemomo-ai/lemo-opuscar/main/styleboard/img/{slug}_0.jpg",
                "demo_video_url": f"https://lemomo-ai.github.io/lemo-opuscar-films/{slug}.mp4",
                "preview": {
                    "bg": theme["bg"],
                    "surface": theme["surface"],
                    "border": theme["border"],
                    "text_primary": theme["text_primary"],
                    "text_muted": theme["text_muted"],
                    "accent": theme["accent"],
                    "texture": theme.get("texture", "swiss-grid"),
                    "is_dark": theme.get("is_dark", False),
                    "show_puppet": theme.get("show_puppet", True),
                    "card_radius": card_radius,
                    "card_border_w": card_border_w,
                },
            })
        return enriched

    def get_style(self, style_key: Optional[str]) -> Dict[str, Any]:
        aliases = {
            "swiss-motion-graphics": "swiss-motion",
            "stick-figure": "stick-explainer",
            "stickman": "stick-explainer",
        }
        if style_key:
            key = aliases.get(style_key.strip().lower(), style_key.strip().lower())
            if key in self._by_slug:
                return self._by_slug[key]
            if key in self._by_name:
                return self._by_name[key]
            for s in self._styles:
                if key in s["slug"].lower() or key in s["name"].lower():
                    return s
        return self._by_slug.get("stick-explainer") or (
            self._styles[0]
            if self._styles
            else {
                "slug": "stick-explainer",
                "num": "18",
                "name": "Stick-figure Explainer",
                "category": "Sketch & Board",
                "description": "Minimalist stick-figure storytelling with clear visual props and kinetic callouts.",
                "uses": ["Explainers", "Tech", "Education"],
                "duration_hint": 60.0,
            }
        )

    def get_style_theme(self, style_key: Optional[str]) -> Dict[str, Any]:
        style = self.get_style(style_key)
        cat = style.get("category", "Edit & Documentary")
        base = dict(CATEGORY_THEMES.get(cat, CATEGORY_THEMES["Edit & Documentary"]))
        override = SLUG_OVERRIDES.get(style.get("slug", ""), {})
        base.update(override)
        base["style"] = style
        return base


opuscar_styles = OpuscarStyleRegistry()
