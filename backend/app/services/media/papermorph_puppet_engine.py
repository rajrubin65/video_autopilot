import math
import random
import re
from typing import Dict, Any, Optional, Tuple, List

class PapermorphPuppetEngine:
    """
    Claude / Papermorph-style 2D Animated Character & Kinetic Stage Engine.
    Generates rich, tactile SVG paper puppets with articulated joints, blinking eyes,
    speaking mouths, gesture kinematics, and thematic animated sets.
    """

    def detect_scene_theme(self, prompt: str, narration: str, title: str) -> Dict[str, Any]:
        """
        Analyzes prompt and narration semantics to select the optimal
        character archetype, set environment, color palette, and kinetic props.
        """
        full_text = f"{title} {prompt} {narration}".lower()

        # Theme 1: Cyber Security, Leaks, Dark Web, Surveillance, Hacking
        if any(w in full_text for w in ["dark-web", "cctv", "surveillance", "leak", "hacker", "cyber", "database", "breach", "exploit", "security"]):
            return {
                "theme_id": "cyber_security",
                "bg_gradient": "radial-gradient(circle at 50% 40%, #151922 0%, #07090d 100%)",
                "accent_color": "#ff3344",
                "secondary_accent": "#00e5ff",
                "character_type": "hacker_analyst",
                "set_type": "surveillance_room",
                "prop_type": "security_shield_leak",
                "headline_badge": "CYBER SURVEILLANCE // BREACH ALERT",
                "key_metric": "DATA COMPROMISED",
                "ambient_type": "matrix_grid"
            }

        # Theme 2: Law, Compliance, Government, Penalty, DPDP, Fines, Court
        if any(w in full_text for w in ["law", "crore", "dpdp", "penalty", "fine", "compliance", "court", "legal", "regulation", "government"]):
            # Extract fine amount if present (e.g. ₹250 Crore)
            match = re.search(r'(₹?\s*\d+\s*(?:crore|cr|billion|million)?)', full_text, re.IGNORECASE)
            metric_text = match.group(1).upper() if match else "₹250 CRORE"
            return {
                "theme_id": "legal_penalty",
                "bg_gradient": "radial-gradient(circle at 50% 30%, #1a1622 0%, #0c0a12 100%)",
                "accent_color": "#ff2a3a",
                "secondary_accent": "#f59e0b",
                "character_type": "lawyer_executive",
                "set_type": "courtroom_chambers",
                "prop_type": "penalty_gavel_stamp",
                "headline_badge": "STATUTORY REGULATION // MANDATORY COMPLIANCE",
                "key_metric": f"{metric_text} PENALTY",
                "ambient_type": "scales_of_justice"
            }

        # Theme 3: AI Agents, Autonomous Systems, Swarm, Machine Learning, Architecture
        if any(w in full_text for w in ["ai", "agent", "swarm", "autonomous", "model", "neural", "algorithm", "intelligence", "llm", "pipeline"]):
            return {
                "theme_id": "ai_agents",
                "bg_gradient": "radial-gradient(circle at 50% 35%, #141b2d 0%, #080c16 100%)",
                "accent_color": "#38bdf8",
                "secondary_accent": "#a855f7",
                "character_type": "tech_architect",
                "set_type": "command_center",
                "prop_type": "neural_lattice",
                "headline_badge": "AUTONOMOUS AGENTIC SWARM",
                "key_metric": "VELOCITY: +480%",
                "ambient_type": "data_network"
            }

        # Theme 4: Finance, Markets, Crypto, Business, Economy
        if any(w in full_text for w in ["money", "market", "economy", "finance", "crypto", "stock", "trade", "revenue", "dollar"]):
            return {
                "theme_id": "fintech_markets",
                "bg_gradient": "radial-gradient(circle at 50% 35%, #10221c 0%, #06100d 100%)",
                "accent_color": "#10b981",
                "secondary_accent": "#eab308",
                "character_type": "executive",
                "set_type": "trading_desk",
                "prop_type": "market_growth_chart",
                "headline_badge": "MARKET VELOCITY // CAPITAL FLOW",
                "key_metric": "GROWTH: +312%",
                "ambient_type": "currency_grid"
            }

        # Default / Educational Explainer
        return {
            "theme_id": "educational_explainer",
            "bg_gradient": "radial-gradient(circle at 50% 40%, #1e1b24 0%, #0d0c11 100%)",
            "accent_color": "#ff3838",
            "secondary_accent": "#38bdf8",
            "character_type": "educator_host",
            "set_type": "modern_studio",
            "prop_type": "concept_cardboard_diagram",
            "headline_badge": "TACTILE VISUAL BREAKDOWN",
            "key_metric": "RETENTION: OPTIMIZED",
            "ambient_type": "blueprint_dots"
        }

    def _render_puppet_svg(self, char_type: str, action: str = "explaining") -> str:
        """
        Renders a fully articulated South-Park / Storybook paper puppet with
        blinking eyes, speaking mouth, natural gestures, and clothing.
        """
        # Palette definitions per character archetype
        if char_type == "lawyer_executive":
            coat_color = "#1e2433"
            tie_color = "#dc2626"
            hair_color = "#1f1d1d"
            glasses = True
            expression = "concerned"
        elif char_type == "hacker_analyst":
            coat_color = "#111827"
            tie_color = "#00e5ff"
            hair_color = "#374151"
            glasses = False
            expression = "intense"
        elif char_type == "tech_architect":
            coat_color = "#2563eb"
            tie_color = "#38bdf8"
            hair_color = "#451a03"
            glasses = True
            expression = "confident"
        else:
            coat_color = "#dc2626"
            tie_color = "#ffffff"
            hair_color = "#292524"
            glasses = False
            expression = "explaining"

        skin_color = "#fcd34d"
        pants_color = "#1e293b"

        # Puppet Vector Rig
        return f"""
        <g id="paper-puppet" class="puppet-actor puppet-{action}">
          <!-- Soft Paper Contact Shadow -->
          <ellipse cx="0" cy="18" rx="65" ry="12" fill="rgba(0,0,0,0.4)" filter="blur(4px)" />

          <!-- Left & Right Legs -->
          <g id="puppet-legs">
            <!-- Left Leg -->
            <rect x="-24" y="-30" width="18" height="46" rx="6" fill="{pants_color}" />
            <ellipse cx="-15" cy="16" rx="14" ry="7" fill="#0f172a" />
            <!-- Right Leg -->
            <rect x="6" y="-30" width="18" height="46" rx="6" fill="{pants_color}" />
            <ellipse cx="15" cy="16" rx="14" ry="7" fill="#0f172a" />
          </g>

          <!-- Torso / Coat & Tie -->
          <g id="puppet-torso">
            <!-- Main Coat Body -->
            <path d="M -38,-130 C -45,-80 -42,-20 -35,-26 C -20,-24 20,-24 35,-26 C 42,-20 45,-80 38,-130 Z" fill="{coat_color}" />
            <!-- Shirt Collar V -->
            <polygon points="0,-125 -16,-128 -8,-100 0,-92 8,-100 16,-128" fill="#f8fafc" />
            <!-- Tie -->
            <polygon points="-5,-122 5,-122 7,-85 0,-70 -7,-85" fill="{tie_color}" />
            <!-- Subtle Paper Texture Border -->
            <path d="M -38,-130 C -45,-80 -42,-20 -35,-26 C -20,-24 20,-24 35,-26 C 42,-20 45,-80 38,-130 Z" fill="none" stroke="rgba(255,255,255,0.15)" stroke-width="1.5" />
          </g>

          <!-- Articulated Left Arm (Behind or Resting) -->
          <g id="puppet-arm-left" class="puppet-arm arm-left">
            <rect x="-48" y="-124" width="16" height="58" rx="8" fill="{coat_color}" />
            <ellipse cx="-40" cy="-64" rx="9" ry="11" fill="{skin_color}" />
          </g>

          <!-- Articulated Right Arm (Gesture / Pointing / Holding Prop) -->
          <g id="puppet-arm-right" class="puppet-arm arm-right">
            <rect x="32" y="-124" width="16" height="58" rx="8" fill="{coat_color}" />
            <ellipse cx="40" cy="-64" rx="9" ry="11" fill="{skin_color}" />
            <!-- Hand Prop (Smartphone / Stylus / Tablet) -->
            <g transform="translate(42, -72) rotate(-15)">
              <rect x="-6" y="-16" width="14" height="24" rx="3" fill="#0f172a" stroke="#00e5ff" stroke-width="1.2" />
              <rect x="-4" y="-14" width="10" height="20" rx="1.5" fill="#38bdf8" opacity="0.8" />
            </g>
          </g>

          <!-- Head Group -->
          <g id="puppet-head" class="puppet-head">
            <!-- Hair Behind Head -->
            <ellipse cx="0" cy="-185" rx="56" ry="52" fill="{hair_color}" />

            <!-- Paper Head Circle -->
            <ellipse cx="0" cy="-178" rx="50" ry="48" fill="{skin_color}" />
            <ellipse cx="0" cy="-178" rx="50" ry="48" fill="none" stroke="rgba(0,0,0,0.15)" stroke-width="1.5" />

            <!-- Front Hair Toupee / Bangs -->
            <path d="M -50,-182 C -46,-224 46,-224 50,-182 C 30,-198 10,-196 -5,-190 C -20,-196 -38,-194 -50,-182 Z" fill="{hair_color}" />

            <!-- Glasses (if applicable) -->
            {'<g id="puppet-glasses"><circle cx="-18" cy="-176" r="14" fill="none" stroke="#0f172a" stroke-width="2.5"/><circle cx="18" cy="-176" r="14" fill="none" stroke="#0f172a" stroke-width="2.5"/><line x1="-4" y1="-176" x2="4" y2="-176" stroke="#0f172a" stroke-width="2.5"/></g>' if glasses else ''}

            <!-- Expressive Eyebrows -->
            <g id="puppet-brows">
              <line x1="-26" y1="-192" x2="-10" y2="-192" stroke="{hair_color}" stroke-width="3" stroke-linecap="round" class="brow-left" />
              <line x1="10" y1="-192" x2="26" y2="-192" stroke="{hair_color}" stroke-width="3" stroke-linecap="round" class="brow-right" />
            </g>

            <!-- Blinking Eyes -->
            <g id="puppet-eyes" class="puppet-eyes">
              <!-- Left Eye -->
              <ellipse cx="-18" cy="-176" rx="9" ry="11" fill="#ffffff" />
              <ellipse cx="-16" cy="-176" rx="4" ry="4.5" fill="#0f172a" class="pupil-left" />
              <!-- Right Eye -->
              <ellipse cx="18" cy="-176" rx="9" ry="11" fill="#ffffff" />
              <ellipse cx="16" cy="-176" rx="4" ry="4.5" fill="#0f172a" class="pupil-right" />
            </g>

            <!-- Animated Talking Mouth -->
            <g id="puppet-mouth" class="puppet-mouth" transform="translate(0, -150)">
              <ellipse cx="0" cy="0" rx="9" ry="7" fill="#881337" />
              <path d="M -7,-2 Q 0,-5 7,-2" fill="none" stroke="#ffffff" stroke-width="2" />
            </g>
          </g>
        </g>
        """

    def _render_thematic_set_svg(self, set_type: str, accent: str) -> str:
        """
        Renders rich animated 2D vector set environments.
        """
        if set_type == "surveillance_room":
            # Multi-monitor CCTV surveillance array & dark server racks
            return f"""
            <g id="set-surveillance" opacity="0.85">
              <!-- Background Server Rack Left -->
              <g transform="translate(140, 180)">
                <rect x="0" y="0" width="120" height="340" rx="6" fill="#131722" stroke="#1f293d" stroke-width="2"/>
                <line x1="10" y1="40" x2="110" y2="40" stroke="#00e5ff" stroke-width="1.5" opacity="0.4"/>
                <line x1="10" y1="80" x2="110" y2="80" stroke="#00e5ff" stroke-width="1.5" opacity="0.4"/>
                <line x1="10" y1="120" x2="110" y2="120" stroke="#00e5ff" stroke-width="1.5" opacity="0.4"/>
                <circle cx="25" cy="20" r="4" fill="#00e5ff" class="pulse-led" />
                <circle cx="45" cy="20" r="4" fill="#ff3344" class="pulse-led" />
                <circle cx="65" cy="20" r="4" fill="#22c55e" class="pulse-led" />
              </g>

              <!-- Central CCTV Surveillance Grid -->
              <g transform="translate(420, 110)">
                <!-- Monitor 1: CCTV Feed -->
                <rect x="0" y="0" width="220" height="130" rx="8" fill="#0b0f19" stroke="{accent}" stroke-width="2"/>
                <text x="14" y="24" fill="#ff3344" font-size="11" font-weight="700" letter-spacing="1">CAM 01 // LEAK TRACE</text>
                <line x1="10" y1="65" x2="210" y2="65" stroke="{accent}" stroke-width="1" stroke-dasharray="4 4" opacity="0.6"/>
                <circle cx="110" cy="75" r="28" fill="none" stroke="{accent}" stroke-width="1.5" opacity="0.7"/>

                <!-- Monitor 2: Database Schema Dump -->
                <rect x="250" y="0" width="220" height="130" rx="8" fill="#0b0f19" stroke="#00e5ff" stroke-width="2"/>
                <text x="264" y="24" fill="#00e5ff" font-size="11" font-weight="700" letter-spacing="1">DB SCHEMA // ENCRYPTED</text>
                <text x="264" y="55" fill="#64748b" font-size="10" font-family="monospace">SELECT * FROM citizens;</text>
                <text x="264" y="75" fill="#64748b" font-size="10" font-family="monospace">WHERE biometric = TRUE;</text>
                <text x="264" y="95" fill="#ef4444" font-size="10" font-family="monospace">&gt; BREACH LEVEL: CRITICAL</text>
              </g>

              <!-- Danger Hazard Border Ribbon -->
              <g transform="translate(0, 680)">
                <rect x="0" y="0" width="1280" height="24" fill="#1e1b18"/>
                <line x1="0" y1="12" x2="1280" y2="12" stroke="#eab308" stroke-width="12" stroke-dasharray="30 20"/>
              </g>
            </g>
            """

        elif set_type == "courtroom_chambers":
            # Courtroom columns, judge bench, Scales of Justice
            return f"""
            <g id="set-courtroom" opacity="0.88">
              <!-- Classical Courtroom Architectural Pillars -->
              <rect x="90" y="80" width="60" height="480" fill="#1b1c24" stroke="#2a2c3a" stroke-width="2"/>
              <rect x="75" y="60" width="90" height="20" rx="4" fill="#2d3040"/>
              <rect x="1130" y="80" width="60" height="480" fill="#1b1c24" stroke="#2a2c3a" stroke-width="2"/>
              <rect x="1115" y="60" width="90" height="20" rx="4" fill="#2d3040"/>

              <!-- Scales of Justice Silhouette in Background -->
              <g transform="translate(640, 190)" opacity="0.35">
                <line x1="0" y1="0" x2="0" y2="140" stroke="#f59e0b" stroke-width="5"/>
                <line x1="-90" y1="20" x2="90" y2="20" stroke="#f59e0b" stroke-width="4" id="scales-beam"/>
                <polygon points="0,-10 -15,10 15,10" fill="#f59e0b"/>
                <!-- Left Plate -->
                <line x1="-90" y1="20" x2="-115" y2="70" stroke="#f59e0b" stroke-width="2"/>
                <line x1="-90" y1="20" x2="-65" y2="70" stroke="#f59e0b" stroke-width="2"/>
                <path d="M -125,70 Q -90,95 -55,70 Z" fill="#f59e0b"/>
                <!-- Right Plate -->
                <line x1="90" y1="20" x2="65" y2="70" stroke="#f59e0b" stroke-width="2"/>
                <line x1="90" y1="20" x2="115" y2="70" stroke="#f59e0b" stroke-width="2"/>
                <path d="M 55,70 Q 90,95 125,70 Z" fill="#f59e0b"/>
              </g>

              <!-- Judicial Bench -->
              <g transform="translate(240, 480)">
                <rect x="0" y="0" width="800" height="150" rx="8" fill="#18131d" stroke="#38293d" stroke-width="3"/>
                <rect x="20" y="15" width="760" height="30" rx="4" fill="#291e33"/>
                <text x="400" y="35" fill="#f59e0b" font-size="14" font-weight="800" text-anchor="middle" letter-spacing="3">DIGITAL PERSONAL DATA PROTECTION ACT</text>
              </g>
            </g>
            """

        else:
            # Modern Command Center / Studio Set
            return f"""
            <g id="set-studio" opacity="0.8">
              <!-- Digital Blueprint Grid Lines -->
              <line x1="120" y1="0" x2="120" y2="720" stroke="rgba(255,255,255,0.05)" stroke-width="1"/>
              <line x1="1160" y1="0" x2="1160" y2="720" stroke="rgba(255,255,255,0.05)" stroke-width="1"/>
              <line x1="0" y1="520" x2="1280" y2="520" stroke="rgba(255,255,255,0.07)" stroke-width="1.5"/>

              <!-- Holographic Display Pods -->
              <g transform="translate(180, 160)">
                <rect x="0" y="0" width="260" height="160" rx="12" fill="rgba(20,27,45,0.6)" stroke="{accent}" stroke-width="1.5"/>
                <circle cx="30" cy="30" r="12" fill="{accent}" opacity="0.2"/>
                <text x="55" y="34" fill="#ffffff" font-size="12" font-weight="700">AGENT ARCHITECTURE</text>
                <path d="M 30,80 L 80,120 L 140,70 L 220,110" fill="none" stroke="{accent}" stroke-width="3" stroke-linecap="round"/>
              </g>
            </g>
            """

    def _render_kinetic_prop_svg(self, prop_type: str, key_metric: str, accent: str) -> str:
        """
        Renders thematic animated focal props (Penalty Stamp, Biometric Shield, etc.)
        """
        if "penalty" in prop_type or "stamp" in prop_type:
            # Massive Tactile Crimson Fine Stamp with Drop Shadow
            return f"""
            <g id="prop-stamp" class="prop-slam">
              <g transform="translate(820, 240) rotate(-6)">
                <!-- Tactile Stamp Cardboard Body -->
                <rect x="-180" y="-70" width="360" height="140" rx="16" fill="#140a0c" stroke="{accent}" stroke-width="4" filter="drop-shadow(0 15px 35px rgba(255,40,40,0.5))"/>
                <rect x="-170" y="-60" width="340" height="120" rx="12" fill="none" stroke="{accent}" stroke-width="2" stroke-dasharray="10 6"/>

                <!-- Giant Stamped Headline -->
                <text x="0" y="-12" fill="{accent}" font-size="38" font-weight="900" text-anchor="middle" letter-spacing="2">
                  {key_metric}
                </text>
                <text x="0" y="24" fill="#ffffff" font-size="16" font-weight="700" text-anchor="middle" letter-spacing="4">
                  MAXIMUM STATUTORY FINE
                </text>
                <!-- Warning Ribbon -->
                <rect x="-120" y="36" width="240" height="18" rx="4" fill="{accent}"/>
                <text x="0" y="49" fill="#ffffff" font-size="11" font-weight="800" text-anchor="middle" letter-spacing="2">
                  NON-NEGOTIABLE LIABILITY
                </text>
              </g>
            </g>
            """

        elif "shield" in prop_type or "leak" in prop_type:
            # Biometric Security Shield & Alert Beacon
            return f"""
            <g id="prop-shield" class="prop-float">
              <g transform="translate(860, 260)">
                <!-- Shield Base -->
                <path d="M 0,-90 L 80,-50 L 80,30 C 80,90 0,130 0,130 C 0,130 -80,90 -80,30 L -80,-50 Z" 
                      fill="rgba(15,23,42,0.9)" stroke="{accent}" stroke-width="4" filter="drop-shadow(0 15px 30px rgba(255,50,50,0.4))"/>
                <!-- Inner Glowing Lock / Shield Icon -->
                <path d="M -30,-10 C -30,-30 30,-30 30,-10 L 30,15 L -30,15 Z" fill="none" stroke="#ffffff" stroke-width="5"/>
                <rect x="-40" y="10" width="80" height="60" rx="8" fill="{accent}"/>
                <circle cx="0" cy="36" r="8" fill="#ffffff"/>
                <line x1="0" y1="42" x2="0" y2="54" stroke="#ffffff" stroke-width="4"/>

                <!-- Metric Badge Under Shield -->
                <g transform="translate(0, 165)">
                  <rect x="-130" y="-20" width="260" height="40" rx="8" fill="#0f172a" stroke="{accent}" stroke-width="2"/>
                  <text x="0" y="5" fill="#ffffff" font-size="15" font-weight="800" text-anchor="middle" letter-spacing="1">
                    {key_metric}
                  </text>
                </g>
              </g>
            </g>
            """

        else:
            # Tech / Architecture Floating Concept Deck
            return f"""
            <g id="prop-deck" class="prop-float">
              <g transform="translate(840, 270)">
                <rect x="-160" y="-90" width="320" height="180" rx="16" fill="rgba(15,23,42,0.88)" stroke="{accent}" stroke-width="3" filter="drop-shadow(0 15px 35px rgba(0,0,0,0.6))"/>
                <rect x="-140" y="-70" width="280" height="40" rx="6" fill="{accent}"/>
                <text x="0" y="-45" fill="#ffffff" font-size="15" font-weight="800" text-anchor="middle" letter-spacing="2">
                  {key_metric}
                </text>
                <text x="-120" y="0" fill="#94a3b8" font-size="13" font-weight="600">&gt; Vector Automation Pipeline</text>
                <text x="-120" y="28" fill="#94a3b8" font-size="13" font-weight="600">&gt; Zero-Lag Playwright Capture</text>
                <text x="-120" y="56" fill="#22c55e" font-size="13" font-weight="700">&gt; STATUS: PRODUCTION READY</text>
              </g>
            </g>
            """

    def generate_animated_stage_html(
        self,
        prompt: str,
        scene_number: int,
        total_scenes: int,
        subtitle_text: Optional[str],
        duration: float = 5.0,
        aspect_ratio: str = "16:9",
        title: str = "Video Presentation"
    ) -> str:
        """
        Generates a standalone, self-contained HTML5 animated stage file
        with rich paper puppets, sets, and CSS keyframe motion.
        """
        theme = self.detect_scene_theme(prompt, subtitle_text or "", title)
        is_vertical = (aspect_ratio == "9:16")
        width = 720 if is_vertical else 1280
        height = 1280 if is_vertical else 720

        puppet_x = 320 if not is_vertical else 360
        puppet_y = 540 if not is_vertical else 840

        puppet_svg = self._render_puppet_svg(theme["character_type"])
        set_svg = self._render_thematic_set_svg(theme["set_type"], theme["accent_color"])
        prop_svg = self._render_kinetic_prop_svg(theme["prop_type"], theme["key_metric"], theme["accent_color"])

        # Format headline and title
        headline_title = prompt.split(".")[0].replace("Cinematic", "").replace("photorealistic", "").strip()
        if len(headline_title) > 65:
            headline_title = headline_title[:62] + "..."

        subtitle = subtitle_text or prompt[:100]

        return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Papermorph Puppet Stage</title>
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
      background: {theme["bg_gradient"]};
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      color: #ffffff;
    }}

    #stage {{
      position: relative;
      width: {width}px;
      height: {height}px;
      overflow: hidden;
      margin: 0 auto;
    }}

    /* Paper Craft Fiber Texture */
    .paper-texture {{
      position: absolute;
      top: 0;
      left: 0;
      width: 100%;
      height: 100%;
      pointer-events: none;
      z-index: 10;
      opacity: 0.12;
      background-image: 
        radial-gradient(circle, rgba(255,255,255,0.1) 1px, transparent 1px),
        linear-gradient(rgba(255,255,255,0.03) 1px, transparent 1px);
      background-size: 24px 24px, 12px 12px;
    }}

    /* Vignette */
    .vignette {{
      position: absolute;
      top: 0;
      left: 0;
      width: 100%;
      height: 100%;
      pointer-events: none;
      z-index: 11;
      background: radial-gradient(circle at 50% 50%, transparent 55%, rgba(0,0,0,0.75) 100%);
    }}

    /* Top Scene Badge & Progress */
    .top-header {{
      position: absolute;
      top: 36px;
      left: 50px;
      right: 50px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      z-index: 20;
    }}

    .badge {{
      background: {theme["accent_color"]};
      color: #ffffff;
      padding: 8px 18px;
      border-radius: 6px;
      font-size: 13px;
      font-weight: 800;
      letter-spacing: 0.12em;
      text-transform: uppercase;
      box-shadow: 0 4px 18px rgba(0,0,0,0.5);
    }}

    .progress-counter {{
      background: rgba(15, 23, 42, 0.8);
      border: 1px solid rgba(255, 255, 255, 0.15);
      color: #94a3b8;
      padding: 8px 16px;
      border-radius: 20px;
      font-size: 12px;
      font-weight: 700;
      letter-spacing: 0.08em;
    }}

    /* Headline Card */
    .headline-card {{
      position: absolute;
      top: 95px;
      left: 50px;
      max-width: 820px;
      z-index: 20;
      animation: slideInDown 0.8s cubic-bezier(0.16, 1, 0.3, 1) forwards;
    }}

    .kicker {{
      font-size: 13px;
      font-weight: 800;
      color: {theme["secondary_accent"]};
      letter-spacing: 0.16em;
      text-transform: uppercase;
      margin-bottom: 8px;
    }}

    .headline-text {{
      font-size: 34px;
      font-weight: 800;
      line-height: 1.22;
      color: #ffffff;
      text-shadow: 0 4px 16px rgba(0,0,0,0.8);
    }}

    /* Bottom Subtitle / Narration Bar */
    .bottom-narration {{
      position: absolute;
      bottom: 30px;
      left: 50px;
      right: 50px;
      z-index: 25;
      background: rgba(11, 15, 25, 0.92);
      border: 1px solid rgba(255, 255, 255, 0.12);
      border-left: 4px solid {theme["accent_color"]};
      border-radius: 10px;
      padding: 16px 24px;
      box-shadow: 0 10px 30px rgba(0,0,0,0.7);
      backdrop-filter: blur(10px);
    }}

    .narration-content {{
      font-size: 19px;
      font-weight: 500;
      line-height: 1.45;
      color: #f1f5f9;
      text-align: left;
    }}

    /* ================= KEYFRAME ANIMATIONS ================= */
    @keyframes slideInDown {{
      0% {{ opacity: 0; transform: translateY(-24px); }}
      100% {{ opacity: 1; transform: translateY(0); }}
    }}

    /* Puppet Character Breathing & Idle Bob */
    .puppet-actor {{
      animation: puppetBreath 3.2s ease-in-out infinite alternate;
      transform-origin: bottom center;
    }}

    @keyframes puppetBreath {{
      0% {{ transform: translateY(0) scale(1); }}
      50% {{ transform: translateY(-4px) scale(1.008); }}
      100% {{ transform: translateY(0) scale(1); }}
    }}

    /* Eye Blinking */
    .puppet-eyes {{
      animation: eyeBlink 3.6s infinite;
      transform-origin: center;
    }}

    @keyframes eyeBlink {{
      0%, 94%, 98%, 100% {{ transform: scaleY(1); }}
      96% {{ transform: scaleY(0.08); }}
    }}

    /* Talking Mouth Animation */
    .puppet-mouth {{
      animation: mouthTalk 0.32s infinite ease-in-out;
      transform-origin: center top;
    }}

    @keyframes mouthTalk {{
      0%, 100% {{ transform: translateY(0) scaleY(0.5); }}
      50% {{ transform: translateY(2px) scaleY(1.3); }}
    }}

    /* Arm Gesturing Animation */
    .arm-right {{
      animation: armGesture 2.8s ease-in-out infinite alternate;
      transform-origin: 32px -124px;
    }}

    @keyframes armGesture {{
      0% {{ transform: rotate(0deg); }}
      50% {{ transform: rotate(-22deg); }}
      100% {{ transform: rotate(-8deg); }}
    }}

    /* Head Tilt Animation */
    .puppet-head {{
      animation: headTilt 4s ease-in-out infinite alternate;
      transform-origin: 0 -130px;
    }}

    @keyframes headTilt {{
      0% {{ transform: rotate(-2deg); }}
      50% {{ transform: rotate(3deg); }}
      100% {{ transform: rotate(-1deg); }}
    }}

    /* Prop Slam Entrance */
    .prop-slam {{
      animation: stampSlam 0.7s cubic-bezier(0.175, 0.885, 0.32, 1.275) forwards;
      transform-origin: center center;
    }}

    @keyframes stampSlam {{
      0% {{ opacity: 0; transform: scale(2.2) rotate(-18deg); }}
      70% {{ opacity: 1; transform: scale(0.92) rotate(-4deg); }}
      100% {{ opacity: 1; transform: scale(1) rotate(-6deg); }}
    }}

    /* Prop Floating */
    .prop-float {{
      animation: floatGentle 3s ease-in-out infinite alternate;
    }}

    @keyframes floatGentle {{
      0% {{ transform: translateY(0); }}
      100% {{ transform: translateY(-12px); }}
    }}

    /* Pulsing LED Lights */
    .pulse-led {{
      animation: ledBlink 1.4s infinite alternate;
    }}

    @keyframes ledBlink {{
      0% {{ opacity: 0.3; }}
      100% {{ opacity: 1; }}
    }}
  </style>
</head>
<body>
  <div id="stage">
    <!-- Texture & Vignette -->
    <div class="paper-texture"></div>
    <div class="vignette"></div>

    <!-- Top Navigation Header -->
    <div class="top-header">
      <div class="badge">ACT {scene_number:02d} // {theme["headline_badge"]}</div>
      <div class="progress-counter">SCENE {scene_number} OF {total_scenes}</div>
    </div>

    <!-- Scene Headline Typography -->
    <div class="headline-card">
      <div class="kicker">{theme["headline_badge"]}</div>
      <div class="headline-text">{headline_title}</div>
    </div>

    <!-- Main SVG Animated Stage -->
    <svg id="stage-svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" style="position: absolute; top: 0; left: 0; z-index: 5;">
      <!-- Layer 1: Background Thematic Set -->
      {set_svg}

      <!-- Layer 2: Main Focal Kinetic Prop -->
      {prop_svg}

      <!-- Layer 3: Articulated Puppet Actor -->
      <g transform="translate({puppet_x}, {puppet_y}) scale(1.15)">
        {puppet_svg}
      </g>
    </svg>

    <!-- Bottom Subtitle Card -->
    <div class="bottom-narration">
      <div class="narration-content">{subtitle}</div>
    </div>
  </div>
</body>
</html>
"""

papermorph_puppet_engine = PapermorphPuppetEngine()
