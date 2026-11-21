import math
import os
import random
import time
from pathlib import Path
from typing import Optional, Dict, Any, Tuple, List
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from app.core.config import MEDIA_DIR

class PapermorphVisualEngine:
    """
    Tactile Paper-Morph & Kinetic Visual Stage Generator.
    Transforms scene narration, prompts, and concepts into tactile paper-puppet cards,
    diagrammatic flowcharts, and educational motion-ready frames.
    """
    def __init__(self):
        self._load_fonts()

    def _load_fonts(self):
        # Gracefully load system fonts or fallback to default
        try:
            self.font_title = ImageFont.truetype("arial.ttf", 36)
            self.font_subtitle = ImageFont.truetype("segoeui.ttf", 22)
            self.font_body = ImageFont.truetype("segoeui.ttf", 18)
            self.font_badge = ImageFont.truetype("arial.ttf", 16)
            self.font_huge = ImageFont.truetype("arial.ttf", 52)
            self.font_mono = ImageFont.truetype("consola.ttf", 16)
        except Exception:
            default = ImageFont.load_default()
            self.font_title = default
            self.font_subtitle = default
            self.font_body = default
            self.font_badge = default
            self.font_huge = default
            self.font_mono = default

    def _draw_card_with_shadow(
        self,
        draw: ImageDraw.ImageDraw,
        bbox: Tuple[int, int, int, int],
        bg_color: Tuple[int, int, int],
        border_color: Optional[Tuple[int, int, int]] = None,
        radius: int = 16,
        shadow_offset: int = 6
    ):
        x1, y1, x2, y2 = bbox
        # Draw physical drop shadow (tactile cardboard elevation)
        shadow_bbox = (x1 + shadow_offset, y1 + shadow_offset, x2 + shadow_offset, y2 + shadow_offset)
        draw.rounded_rectangle(shadow_bbox, radius=radius, fill=(10, 10, 14, 180))
        # Draw physical paper card surface
        draw.rounded_rectangle(bbox, radius=radius, fill=bg_color, outline=border_color, width=2 if border_color else 0)

    def generate_scene_frame(
        self,
        prompt: str,
        scene_number: int = 1,
        total_scenes: int = 3,
        subtitle_text: Optional[str] = None,
        style_preset: str = "Educational Explainer",
        aspect_ratio: str = "16:9",
        options: Optional[Dict[str, Any]] = None
    ) -> str:
        options = options or {}
        is_vertical = (aspect_ratio == "9:16")
        width = 720 if is_vertical else 1280
        height = 1280 if is_vertical else 720

        # Base Slate / Dark Studio Palette
        canvas = Image.new("RGB", (width, height), color=(18, 20, 26))
        draw = ImageDraw.Draw(canvas)

        # 1. Subtle Paper-Fiber & Blueprint Grid Background
        grid_step = 60
        grid_color = (28, 32, 42)
        for x in range(0, width, grid_step):
            draw.line([(x, 0), (x, height)], fill=grid_color, width=1)
        for y in range(0, height, grid_step):
            draw.line([(0, y), (width, y)], fill=grid_color, width=1)

        # Subtle corner tactile stitches
        stitch_color = (255, 60, 60, 80)
        draw.line([(24, 24), (80, 24)], fill=(255, 0, 0), width=2)
        draw.line([(24, 24), (24, 80)], fill=(255, 0, 0), width=2)
        draw.line([(width - 80, 24), (width - 24, 24)], fill=(255, 0, 0), width=2)
        draw.line([(width - 24, 24), (width - 24, 80)], fill=(255, 0, 0), width=2)

        # 2. Top Header: Tactile Cardboard Badge & Chapter Marker
        header_y = 40
        badge_w, badge_h = 240, 44
        self._draw_card_with_shadow(
            draw,
            (40, header_y, 40 + badge_w, header_y + badge_h),
            bg_color=(235, 30, 30),
            radius=8,
            shadow_offset=4
        )
        draw.text((58, header_y + 12), f"ACT {scene_number:02d} // SCENE BLUEPRINT", font=self.font_badge, fill=(255, 255, 255))

        # Scene progress indicator
        prog_text = f"STEP {scene_number} OF {total_scenes}"
        draw.text((width - 180, header_y + 14), prog_text, font=self.font_badge, fill=(160, 160, 175))

        # 3. Main Central Visual Card (Educational Diagram & Paper Metaphor)
        card_margin_x = 40 if is_vertical else 60
        card_top = 110
        card_bottom = height - 130
        card_w = width - (card_margin_x * 2)
        card_h = card_bottom - card_top

        # Cardboard card body
        card_bg = (28, 32, 43)
        card_border = (50, 58, 76)
        self._draw_card_with_shadow(
            draw,
            (card_margin_x, card_top, card_margin_x + card_w, card_bottom),
            bg_color=card_bg,
            border_color=card_border,
            radius=20,
            shadow_offset=8
        )

        # Draw Tactile Papermorph Educational Concept Diagram inside the card
        cx = card_margin_x + card_w // 2
        cy = card_top + card_h // 2 - 20

        # Topic Title on Card
        clean_prompt = prompt.replace("Cinematic", "").replace("photorealistic", "").strip()
        words = clean_prompt.split()
        title_line1 = " ".join(words[:6])
        title_line2 = " ".join(words[6:12]) if len(words) > 6 else ""

        draw.text((card_margin_x + 30, card_top + 30), title_line1, font=self.font_title, fill=(255, 255, 255))
        if title_line2:
            draw.text((card_margin_x + 30, card_top + 75), title_line2, font=self.font_subtitle, fill=(200, 205, 220))

        # Flowchart / System Architecture Diagram Nodes
        node_y = cy + (20 if is_vertical else 10)
        node_w = 170 if not is_vertical else 180
        node_h = 80
        
        # 3 Linked Nodes: [INPUT] -> [PROCESS] -> [OUTPUT]
        nodes = [
            ("01. INPUT DATA", "Viral Hook / Query", (45, 55, 75), (0, 200, 255)),
            ("02. AI DIRECTOR", "Reasoning & Pacing", (60, 30, 80), (255, 80, 220)),
            ("03. KINETIC SYNTH", "4K Video Master", (75, 45, 30), (255, 70, 70)),
        ]

        if not is_vertical:
            spacing = 240
            start_x = cx - spacing
            for idx, (node_title, node_sub, node_bg, accent) in enumerate(nodes):
                nx = start_x + (idx * spacing) - (node_w // 2)
                # Draw node card
                self._draw_card_with_shadow(
                    draw,
                    (nx, node_y - node_h // 2, nx + node_w, node_y + node_h // 2),
                    bg_color=node_bg,
                    border_color=accent,
                    radius=12,
                    shadow_offset=4
                )
                # Accent indicator bar
                draw.rectangle([nx + 4, node_y - node_h // 2 + 8, nx + 8, node_y + node_h // 2 - 8], fill=accent)
                draw.text((nx + 18, node_y - 22), node_title, font=self.font_badge, fill=(255, 255, 255))
                draw.text((nx + 18, node_y + 4), node_sub, font=self.font_body, fill=(180, 190, 205))

                # Draw connecting arrow between nodes
                if idx < 2:
                    arrow_start_x = nx + node_w + 10
                    arrow_end_x = nx + spacing - 10
                    draw.line([(arrow_start_x, node_y), (arrow_end_x, node_y)], fill=(120, 130, 160), width=3)
                    draw.polygon([(arrow_end_x, node_y), (arrow_end_x - 10, node_y - 6), (arrow_end_x - 10, node_y + 6)], fill=(120, 130, 160))
        else:
            # Vertical layout: Stacked nodes
            v_start_y = card_top + 140
            v_step = 100
            for idx, (node_title, node_sub, node_bg, accent) in enumerate(nodes):
                ny = v_start_y + (idx * v_step)
                nx = cx - node_w // 2
                self._draw_card_with_shadow(
                    draw,
                    (nx, ny, nx + node_w, ny + 70),
                    bg_color=node_bg,
                    border_color=accent,
                    radius=10,
                    shadow_offset=4
                )
                draw.text((nx + 15, ny + 12), node_title, font=self.font_badge, fill=(255, 255, 255))
                draw.text((nx + 15, ny + 38), node_sub, font=self.font_body, fill=(180, 190, 205))
                if idx < 2:
                    draw.line([(cx, ny + 72), (cx, ny + v_step - 2)], fill=(120, 130, 160), width=3)

        # 4. Lower-Third Dynamic Subtitle / Narration Banner
        sub_h = 75
        sub_y = height - sub_h - 25
        self._draw_card_with_shadow(
            draw,
            (card_margin_x, sub_y, card_margin_x + card_w, sub_y + sub_h),
            bg_color=(12, 14, 18),
            border_color=(255, 0, 0),
            radius=14,
            shadow_offset=4
        )

        # Subtitle icon & text
        display_sub = subtitle_text or f"PART {scene_number}: {clean_prompt[:60]}..."
        draw.rectangle([card_margin_x + 16, sub_y + 16, card_margin_x + 20, sub_y + sub_h - 16], fill=(255, 0, 0))
        draw.text((card_margin_x + 32, sub_y + 16), "VOICEOVER // RETENTION NARRATIVE", font=self.font_badge, fill=(255, 78, 69))
        draw.text((card_margin_x + 32, sub_y + 40), display_sub[:95], font=self.font_subtitle, fill=(245, 245, 245))

        # Save to media storage
        timestamp = int(time.time() * 1000)
        filename = f"papermorph_scene_{scene_number}_{timestamp}.jpg"
        file_path = MEDIA_DIR / filename
        canvas.save(str(file_path), "JPEG", quality=95)

        return str(file_path)

papermorph_engine = PapermorphVisualEngine()
