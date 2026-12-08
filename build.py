#!/usr/bin/env python3
"""
Static Site Generator for Kunal Bhai Patel's Engineering & Maker Portfolio.
Builds a 100% static, hybrid multi-page bilingual (EN/DE) website with:
- Dedicated pages for Home, Projects, Research, About Me, Contact
- Reusable project case study detail pages
- Switchable Dark and Light themes with instant anti-FOUC initialization
- Strict path-preserving language switching
- Precision vector schematics and zero external dependencies
"""

import os
import json
import shutil
import glob
import urllib.parse
from pathlib import Path
from industrial_testbench_page import generate_industrial_testbench_detail

BASE_DIR = Path(__file__).resolve().parent
CONTENT_DIR = BASE_DIR / "content"
SRC_DIR = BASE_DIR / "src"
DIST_DIR = BASE_DIR / "dist"

def load_json(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)

def get_base_prefix(depth=0):
    """Returns relative path prefix based on directory nesting depth."""
    if depth == 0:
        return "./"
    return "../" * depth

def render_hero_visual(lang="en"):
    """Generates an authentic, restrained isometric CAD & kinematics vector composition for the hero frame."""
    badge = "CAD KINEMATICS & PROBE ENVELOPE" if lang == "en" else "CAD-KINEMATIK & PRÜFFELD"
    sub = "PTC CREO / METROLOGY TEST RIG" if lang == "en" else "PTC CREO / PRÜFSTANDSAUFBAU"
    return f"""
    <svg class="schematic-svg" viewBox="0 0 540 338" xmlns="http://www.w3.org/2000/svg" aria-label="Isometric CAD and kinematics visual composition">
      <defs>
        <pattern id="hero-grid" width="18" height="18" patternUnits="userSpaceOnUse">
          <path d="M 18 0 L 0 0 0 18" fill="none" stroke="rgba(120, 150, 173, 0.08)" stroke-width="0.8"/>
        </pattern>
        <linearGradient id="hero-beam" x1="0%" y1="0%" x2="0%" y2="100%">
          <stop offset="0%" stop-color="rgba(120, 150, 173, 0.45)"/>
          <stop offset="100%" stop-color="rgba(120, 150, 173, 0.03)"/>
        </linearGradient>
      </defs>
      <rect width="540" height="338" fill="#11171e"/>
      <rect width="540" height="338" fill="url(#hero-grid)"/>

      <!-- Corner Crosshairs -->
      <path d="M 16 26 L 16 16 L 26 16" fill="none" stroke="#7896ad" stroke-width="1.5"/>
      <path d="M 524 26 L 524 16 L 514 16" fill="none" stroke="#7896ad" stroke-width="1.5"/>
      <path d="M 16 312 L 16 322 L 26 322" fill="none" stroke="#7896ad" stroke-width="1.5"/>
      <path d="M 524 312 L 524 322 L 514 322" fill="none" stroke="#7896ad" stroke-width="1.5"/>

      <!-- Isometric Calibrated Worktable Base -->
      <polygon points="120,240 280,290 440,240 280,190" fill="#18232e" stroke="#2a3b4a" stroke-width="1.5"/>
      <polygon points="120,240 280,290 280,305 120,255" fill="#141c24" stroke="#2a3b4a" stroke-width="1.5"/>
      <polygon points="280,290 440,240 440,255 280,305" fill="#19242f" stroke="#2a3b4a" stroke-width="1.5"/>

      <!-- Isometric Fixture Stage with Test Specimen -->
      <polygon points="220,225 280,245 340,225 280,205" fill="#1f2d3a" stroke="#7896ad" stroke-width="1.2"/>
      <ellipse cx="280" cy="225" rx="35" ry="14" fill="#17222c" stroke="#60a5fa" stroke-width="1.5"/>
      <circle cx="280" cy="225" r="3.5" fill="#fcd34d"/>

      <!-- Cobot Arm Flange & Inspection Probe Assembly -->
      <line x1="280" y1="50" x2="280" y2="105" stroke="#7896ad" stroke-width="8" stroke-linecap="round"/>
      <circle cx="280" cy="105" r="14" fill="#1c2834" stroke="#9bb8d1" stroke-width="2"/>
      <polygon points="255,120 305,120 295,155 265,155" fill="#202e3b" stroke="#9bb8d1" stroke-width="1.5"/>
      
      <!-- Directional Inspection Beam Cone -->
      <polygon points="265,155 295,155 320,225 240,225" fill="url(#hero-beam)"/>
      <line x1="280" y1="155" x2="280" y2="225" stroke="#60a5fa" stroke-width="1" stroke-dasharray="3 3"/>

      <!-- Precision Coordinate Axes Indicator -->
      <g transform="translate(55, 65)">
        <line x1="0" y1="0" x2="35" y2="12" stroke="#f3f4f2" stroke-width="1.5"/>
        <line x1="0" y1="0" x2="-25" y2="12" stroke="#f3f4f2" stroke-width="1.5"/>
        <line x1="0" y1="0" x2="0" y2="-32" stroke="#f3f4f2" stroke-width="1.5"/>
        <text x="38" y="16" fill="#f3f4f2" font-family="monospace" font-size="9">+X</text>
        <text x="-38" y="16" fill="#f3f4f2" font-family="monospace" font-size="9">+Y</text>
        <text x="-4" y="-36" fill="#f3f4f2" font-family="monospace" font-size="9">+Z</text>
      </g>

      <!-- Technical Annotations -->
      <text x="480" y="55" fill="#7896ad" font-family="monospace" font-size="9" text-anchor="end" letter-spacing="0.5">{badge}</text>
      <text x="480" y="70" fill="#6b7280" font-family="monospace" font-size="8" text-anchor="end">{sub}</text>

      <text x="280" y="270" fill="#9bb8d1" font-family="monospace" font-size="9" text-anchor="middle">~6 µm DEFECT RESOLUTION TARGET</text>
    </svg>
    """

def render_schematic(project_id, lang="en", is_detail=False):
    """Generates authentic, high-precision SVG technical engineering schematics with illustrative disclaimer."""
    view_box = "0 0 800 480" if is_detail else "0 0 600 375"
    w = 800 if is_detail else 600
    h = 480 if is_detail else 375

    grid_pattern = f"""
      <defs>
        <pattern id="grid-{project_id}-{is_detail}" width="20" height="20" patternUnits="userSpaceOnUse">
          <path d="M 20 0 L 0 0 0 20" fill="none" stroke="rgba(120, 150, 173, 0.07)" stroke-width="0.8"/>
        </pattern>
        <linearGradient id="beam-grad-{project_id}" x1="0%" y1="0%" x2="0%" y2="100%">
          <stop offset="0%" stop-color="rgba(120, 150, 173, 0.45)"/>
          <stop offset="100%" stop-color="rgba(120, 150, 173, 0.05)"/>
        </linearGradient>
      </defs>
      <rect width="{w}" height="{h}" fill="#12181f"/>
      <rect width="{w}" height="{h}" fill="url(#grid-{project_id}-{is_detail})"/>
    """

    disclaimer = "ILLUSTRATIVE KINEMATIC CONCEPT" if lang == "en" else "ILLUSTRATIVES KINEMATIK-SCHEMA"

    if project_id == "rio-sio":
        lbl_cobot = "FANUC CR-7iA/L 6-AXIS COBOT"
        lbl_optics = "OPTICAL PROBE & COLLIMATED UV"
        lbl_target = "OPTICAL SPECIMEN (~6 µm RESOLUTION)"
        lbl_base = "OPTICAL ISOLATION BASEPLATE" if lang == "en" else "OPTISCHE GRUNDPLATTE"
        return f"""
        <svg class="schematic-svg" viewBox="{view_box}" xmlns="http://www.w3.org/2000/svg" aria-label="Rio sio kinematic and optical inspection schematic">
          {grid_pattern}
          <!-- Base Isolation Table -->
          <rect x="60" y="380" width="680" height="40" rx="3" fill="#18222b" stroke="#2c3c4a" stroke-width="1.5"/>
          <line x1="80" y1="420" x2="80" y2="455" stroke="#2c3c4a" stroke-width="4"/>
          <line x1="720" y1="420" x2="720" y2="455" stroke="#2c3c4a" stroke-width="4"/>
          <text x="400" y="405" fill="#7896ad" font-family="monospace" font-size="11" text-anchor="middle" letter-spacing="1.5">{lbl_base}</text>
          
          <!-- Robot Pedestal (J1) -->
          <rect x="140" y="290" width="90" height="90" rx="4" fill="#1b2733" stroke="#7896ad" stroke-width="1.5"/>
          <circle cx="185" cy="335" r="24" fill="#141c24" stroke="#7896ad" stroke-width="1.5"/>
          <text x="185" y="340" fill="#9bb8d1" font-family="monospace" font-size="10" text-anchor="middle">J1 (±360°)</text>

          <!-- Cobot Arm Link 1 & Shoulder (J2) -->
          <line x1="185" y1="290" x2="230" y2="180" stroke="#7896ad" stroke-width="8" stroke-linecap="round"/>
          <circle cx="230" cy="180" r="18" fill="#1b2733" stroke="#9bb8d1" stroke-width="2"/>
          <text x="230" y="184" fill="#f3f4f2" font-family="monospace" font-size="9" text-anchor="middle">J2</text>

          <!-- Cobot Arm Link 2 & Elbow (J3) -->
          <line x1="230" y1="180" x2="380" y2="130" stroke="#7896ad" stroke-width="7" stroke-linecap="round"/>
          <circle cx="380" cy="130" r="16" fill="#1b2733" stroke="#9bb8d1" stroke-width="2"/>
          <text x="380" y="134" fill="#f3f4f2" font-family="monospace" font-size="9" text-anchor="middle">J3</text>

          <!-- Forearm & Wrist (J4/J5/J6) -->
          <line x1="380" y1="130" x2="490" y2="175" stroke="#7896ad" stroke-width="6" stroke-linecap="round"/>
          <circle cx="490" cy="175" r="14" fill="#1b2733" stroke="#9bb8d1" stroke-width="2"/>

          <!-- End-Effector Inspection Tool Flange -->
          <rect x="480" y="195" width="70" height="55" rx="3" fill="#202e3b" stroke="#9bb8d1" stroke-width="1.5"/>
          <polygon points="495,250 535,250 525,275 505,275" fill="#7896ad" opacity="0.8"/>
          <text x="515" y="226" fill="#f3f4f2" font-family="monospace" font-size="9" text-anchor="middle">SENSOR</text>

          <!-- Collimated Beam Path (Directional Light Cone) -->
          <polygon points="505,275 525,275 570,360 460,360" fill="url(#beam-grad-rio-sio)"/>
          <line x1="515" y1="275" x2="515" y2="360" stroke="#9bb8d1" stroke-width="1.2" stroke-dasharray="3 3"/>

          <!-- Optical Specimen Stage & Fixture -->
          <rect x="430" y="360" width="170" height="20" rx="2" fill="#22313f" stroke="#7896ad" stroke-width="1.5"/>
          <path d="M 460 360 Q 515 350 570 360" fill="none" stroke="#60a5fa" stroke-width="2.5"/>
          <circle cx="515" cy="355" r="4" fill="#fcd34d"/>
          
          <!-- Annotations & Dimension Labels -->
          <text x="270" y="80" fill="#9bb8d1" font-family="monospace" font-size="11" font-weight="600">{lbl_cobot}</text>
          <line x1="270" y1="88" x2="330" y2="135" stroke="#7896ad" stroke-width="1" stroke-dasharray="2 2"/>

          <text x="580" y="210" fill="#9bb8d1" font-family="monospace" font-size="10">{lbl_optics}</text>
          <line x1="575" y1="210" x2="555" y2="215" stroke="#7896ad" stroke-width="1"/>

          <text x="515" y="340" fill="#fcd34d" font-family="monospace" font-size="10" text-anchor="middle">{lbl_target}</text>

          <!-- Concept Disclaimer -->
          <text x="750" y="465" fill="#4b5563" font-family="monospace" font-size="8" text-anchor="end">{disclaimer}</text>

          <!-- Coordinate Frame -->
          <g transform="translate(80, 80)">
            <line x1="0" y1="0" x2="40" y2="0" stroke="#f3f4f2" stroke-width="1.5"/>
            <line x1="0" y1="0" x2="0" y2="-40" stroke="#f3f4f2" stroke-width="1.5"/>
            <text x="45" y="4" fill="#f3f4f2" font-family="monospace" font-size="10">+X</text>
            <text x="-4" y="-45" fill="#f3f4f2" font-family="monospace" font-size="10">+Z</text>
          </g>
        </svg>
        """

    elif project_id == "plottu":
        lbl_envelope = "A4 DRAWING ENVELOPE" if lang == "en" else "A4 ZEICHENBEREICH"
        lbl_servo = "SERVO PEN-LIFT (Z)" if lang == "en" else "SERVO-STIFTABHEBUNG (Z)"
        lbl_gantry = "Y-AXIS GANTRY BEAM" if lang == "en" else "Y-ACHSENQUERTRÄGER"
        return f"""
        <svg class="schematic-svg" viewBox="{view_box}" xmlns="http://www.w3.org/2000/svg" aria-label="Plottu Wi-Fi Pen Plotter Gantry Schematic">
          {grid_pattern}
          <!-- Outer Structural Frame / Gantry Extrusions -->
          <rect x="70" y="50" width="660" height="340" rx="4" fill="none" stroke="#283947" stroke-width="4"/>
          <rect x="75" y="55" width="650" height="330" rx="3" fill="#131b23" stroke="#1c2833" stroke-width="1"/>

          <!-- X-Axis Linear Rails -->
          <line x1="80" y1="90" x2="720" y2="90" stroke="#7896ad" stroke-width="3"/>
          <line x1="80" y1="350" x2="720" y2="350" stroke="#7896ad" stroke-width="3"/>

          <!-- Y-Axis Gantry Beam (Crossbar) -->
          <rect x="340" y="70" width="36" height="300" rx="3" fill="#1c2936" stroke="#9bb8d1" stroke-width="1.5"/>
          <line x1="358" y1="75" x2="358" y2="365" stroke="#7896ad" stroke-width="2"/>

          <!-- Pen Carriage with Micro-Servo -->
          <rect x="330" y="190" width="56" height="65" rx="3" fill="#243444" stroke="#60a5fa" stroke-width="1.5"/>
          <rect x="342" y="198" width="32" height="22" rx="2" fill="#17222d" stroke="#7896ad" stroke-width="1"/>
          <line x1="358" y1="220" x2="358" y2="245" stroke="#f3f4f2" stroke-width="3" stroke-linecap="round"/>
          <circle cx="358" cy="248" r="3" fill="#fcd34d"/>
          
          <!-- Drawing Paper Bed -->
          <rect x="180" y="120" width="290" height="200" fill="#18232e" stroke="#2f4252" stroke-dasharray="4 4"/>
          <text x="210" y="145" fill="#7896ad" font-family="monospace" font-size="10">{lbl_envelope}</text>

          <!-- Stepper Motor Blocks -->
          <rect x="85" y="65" width="40" height="40" rx="2" fill="#1e2c38" stroke="#7896ad" stroke-width="1.5"/>
          <text x="105" y="90" fill="#9bb8d1" font-family="monospace" font-size="9" text-anchor="middle">NEMA</text>
          
          <rect x="85" y="315" width="40" height="40" rx="2" fill="#1e2c38" stroke="#7896ad" stroke-width="1.5"/>
          <text x="105" y="340" fill="#9bb8d1" font-family="monospace" font-size="9" text-anchor="middle">NEMA</text>

          <!-- Controller Board (MKS TinyBee ESP32) -->
          <rect x="560" y="270" width="130" height="90" rx="3" fill="#1a2734" stroke="#7896ad" stroke-width="1.5"/>
          <text x="625" y="295" fill="#f3f4f2" font-family="monospace" font-size="10" text-anchor="middle">MKS TinyBee 1.0</text>
          <text x="625" y="315" fill="#60a5fa" font-family="monospace" font-size="9" text-anchor="middle">ESP32 · FluidNC</text>
          <path d="M 615 335 A 8 8 0 0 1 635 335 M 618 340 A 5 5 0 0 1 632 340 M 625 344 L 625 345" fill="none" stroke="#60a5fa" stroke-width="1.5"/>

          <!-- Descriptive Annotations -->
          <text x="400" y="215" fill="#60a5fa" font-family="monospace" font-size="10">{lbl_servo}</text>
          <text x="358" y="55" fill="#9bb8d1" font-family="monospace" font-size="10" text-anchor="middle">{lbl_gantry}</text>
          <text x="400" y="415" fill="#7896ad" font-family="monospace" font-size="10" text-anchor="middle">GT2 BELT DRIVE · WIRELESS G-CODE STREAMING</text>
          <text x="750" y="465" fill="#4b5563" font-family="monospace" font-size="8" text-anchor="end">{disclaimer}</text>
        </svg>
        """

    elif project_id == "hdd-enclosure":
        return f"""
        <svg class="schematic-svg" viewBox="{view_box}" xmlns="http://www.w3.org/2000/svg" aria-label="Dual-HDD Enclosure Cooling Schematic">
          {grid_pattern}
          <rect x="120" y="80" width="560" height="280" rx="6" fill="#151f28" stroke="#7896ad" stroke-width="2"/>
          <rect x="230" y="110" width="300" height="90" rx="3" fill="#1c2833" stroke="#9bb8d1" stroke-width="1.5"/>
          <text x="380" y="150" fill="#f3f4f2" font-family="monospace" font-size="11" text-anchor="middle">3.5" SATA HDD — BAY 1</text>
          <circle cx="245" cy="125" r="4" fill="#fcd34d"/>
          <circle cx="515" cy="125" r="4" fill="#fcd34d"/>
          
          <rect x="230" y="230" width="300" height="90" rx="3" fill="#1c2833" stroke="#9bb8d1" stroke-width="1.5"/>
          <text x="380" y="270" fill="#f3f4f2" font-family="monospace" font-size="11" text-anchor="middle">3.5" SATA HDD — BAY 2</text>
          <circle cx="245" cy="245" r="4" fill="#fcd34d"/>
          <circle cx="515" cy="245" r="4" fill="#fcd34d"/>

          <rect x="140" y="145" width="60" height="150" rx="3" fill="#202e3b" stroke="#60a5fa" stroke-width="1.5"/>
          <circle cx="170" cy="220" r="28" fill="#151f28" stroke="#60a5fa" stroke-width="1.5"/>
          <text x="170" y="224" fill="#60a5fa" font-family="monospace" font-size="9" text-anchor="middle">80mm FAN</text>

          <path d="M 210 150 L 550 150 M 540 145 L 550 150 L 540 155" fill="none" stroke="#60a5fa" stroke-width="1.8" stroke-dasharray="4 4"/>
          <path d="M 210 270 L 550 270 M 540 265 L 550 270 L 540 275" fill="none" stroke="#60a5fa" stroke-width="1.8" stroke-dasharray="4 4"/>
          
          <text x="400" y="390" fill="#7896ad" font-family="monospace" font-size="10" text-anchor="middle">M3/M4 HEAT-SET INSERTS · TPU VIBRATION ISOLATION</text>
          <text x="750" y="465" fill="#4b5563" font-family="monospace" font-size="8" text-anchor="end">{disclaimer}</text>
        </svg>
        """

    elif project_id == "home-server":
        return f"""
        <svg class="schematic-svg" viewBox="{view_box}" xmlns="http://www.w3.org/2000/svg" aria-label="Debian Home Server Architecture Schematic">
          {grid_pattern}
          <rect x="220" y="70" width="360" height="280" rx="6" fill="#16222c" stroke="#7896ad" stroke-width="2"/>
          <rect x="235" y="85" width="330" height="40" rx="3" fill="#1b2835" stroke="#9bb8d1" stroke-width="1"/>
          <text x="400" y="110" fill="#f3f4f2" font-family="monospace" font-size="12" text-anchor="middle">DEBIAN GNU/LINUX 12 (HEADLESS)</text>

          <rect x="250" y="145" width="300" height="50" rx="2" fill="#1c2a37" stroke="#7896ad" stroke-width="1"/>
          <text x="400" y="175" fill="#9bb8d1" font-family="monospace" font-size="10" text-anchor="middle">SECURE STORAGE POOL (SATA / EXT4)</text>

          <rect x="250" y="215" width="140" height="55" rx="3" fill="#202f3e" stroke="#60a5fa" stroke-width="1.2"/>
          <text x="320" y="247" fill="#f3f4f2" font-family="monospace" font-size="10" text-anchor="middle">NEXTCLOUD</text>
          
          <rect x="410" y="215" width="140" height="55" rx="3" fill="#202f3e" stroke="#60a5fa" stroke-width="1.2"/>
          <text x="480" y="247" fill="#f3f4f2" font-family="monospace" font-size="10" text-anchor="middle">JELLYFIN</text>

          <rect x="250" y="290" width="300" height="40" rx="2" fill="#17222c" stroke="#4ade80" stroke-width="1"/>
          <text x="400" y="315" fill="#4ade80" font-family="monospace" font-size="10" text-anchor="middle">TAILSCALE ENCRYPTED MESH (WIREGUARD)</text>

          <text x="400" y="390" fill="#7896ad" font-family="monospace" font-size="10" text-anchor="middle">ZERO INBOUND PORTS · PRIVATE OVERLAY ACCESS</text>
          <text x="750" y="465" fill="#4b5563" font-family="monospace" font-size="8" text-anchor="end">{disclaimer}</text>
        </svg>
        """

    elif project_id == "3d-printing":
        return f"""
        <svg class="schematic-svg" viewBox="{view_box}" xmlns="http://www.w3.org/2000/svg" aria-label="3D Printing & Fabrication Tuning Schematic">
          {grid_pattern}
          <rect x="360" y="70" width="80" height="90" rx="2" fill="#1e2b37" stroke="#7896ad" stroke-width="1.5"/>
          <text x="400" y="115" fill="#9bb8d1" font-family="monospace" font-size="9" text-anchor="middle">HEATSINK</text>

          <rect x="375" y="160" width="50" height="35" rx="1" fill="#2b3b4a" stroke="#fcd34d" stroke-width="1.5"/>
          <text x="400" y="182" fill="#fcd34d" font-family="monospace" font-size="8" text-anchor="middle">HEATER</text>

          <polygon points="388,195 412,195 403,215 397,215" fill="#fcd34d"/>
          <line x1="400" y1="215" x2="400" y2="235" stroke="#60a5fa" stroke-width="2"/>

          <g transform="translate(250, 235)">
            <rect x="0" y="0" width="300" height="15" rx="1" fill="#1d2a36" stroke="#60a5fa" stroke-width="0.8"/>
            <rect x="20" y="15" width="260" height="15" rx="1" fill="#1d2a36" stroke="#60a5fa" stroke-width="0.8"/>
            <rect x="40" y="30" width="220" height="15" rx="1" fill="#1d2a36" stroke="#60a5fa" stroke-width="0.8"/>
            <rect x="60" y="45" width="180" height="20" rx="1" fill="#1d2a36" stroke="#60a5fa" stroke-width="0.8"/>
          </g>

          <g transform="translate(560, 150)">
            <rect x="0" y="0" width="70" height="110" rx="2" fill="#1c2834" stroke="#7896ad" stroke-width="1.5"/>
            <rect x="15" y="20" width="40" height="60" fill="#fcd34d" stroke="#d97706" stroke-width="1"/>
            <text x="35" y="100" fill="#fcd34d" font-family="monospace" font-size="8" text-anchor="middle">M3 INSERT</text>
          </g>

          <text x="400" y="380" fill="#7896ad" font-family="monospace" font-size="10" text-anchor="middle">TOLERANCE OFFSETS (±0.2 mm) · HEAT-SET INSERT BOSS GEOMETRY</text>
          <text x="750" y="465" fill="#4b5563" font-family="monospace" font-size="8" text-anchor="end">{disclaimer}</text>
        </svg>
        """

    else: # local-ai
        return f"""
        <svg class="schematic-svg" viewBox="{view_box}" xmlns="http://www.w3.org/2000/svg" aria-label="Local AI Voice Pipeline Schematic">
          {grid_pattern}
          <rect x="70" y="150" width="110" height="90" rx="4" fill="#18232e" stroke="#7896ad" stroke-width="1.5"/>
          <circle cx="125" cy="185" r="16" fill="#1e2c38" stroke="#9bb8d1" stroke-width="1.2"/>
          <text x="125" y="222" fill="#f3f4f2" font-family="monospace" font-size="9" text-anchor="middle">MIC CAPTURE</text>

          <rect x="220" y="150" width="120" height="90" rx="4" fill="#18232e" stroke="#60a5fa" stroke-width="1.5"/>
          <text x="280" y="190" fill="#60a5fa" font-family="monospace" font-size="10" text-anchor="middle">WAKE WORD</text>
          <text x="280" y="210" fill="#9bb8d1" font-family="monospace" font-size="8" text-anchor="middle">LOCAL VAD</text>

          <rect x="380" y="130" width="160" height="130" rx="5" fill="#1d2a37" stroke="#4ade80" stroke-width="2"/>
          <text x="460" y="175" fill="#4ade80" font-family="monospace" font-size="11" font-weight="600" text-anchor="middle">OLLAMA ENGINE</text>
          <text x="460" y="200" fill="#f3f4f2" font-family="monospace" font-size="9" text-anchor="middle">3B–7B QUANTIZED</text>
          <text x="460" y="220" fill="#9bb8d1" font-family="monospace" font-size="8" text-anchor="middle">LOCAL MEMORY BOUND</text>

          <rect x="580" y="150" width="120" height="90" rx="4" fill="#18232e" stroke="#7896ad" stroke-width="1.5"/>
          <text x="640" y="190" fill="#f3f4f2" font-family="monospace" font-size="10" text-anchor="middle">LOCAL TTS</text>
          <text x="640" y="210" fill="#9bb8d1" font-family="monospace" font-size="8" text-anchor="middle">SYNTHESIS</text>

          <line x1="180" y1="195" x2="220" y2="195" stroke="#7896ad" stroke-width="2"/>
          <line x1="340" y1="195" x2="380" y2="195" stroke="#60a5fa" stroke-width="2"/>
          <line x1="540" y1="195" x2="580" y2="195" stroke="#4ade80" stroke-width="2"/>

          <text x="400" y="340" fill="#4ade80" font-family="monospace" font-size="10" text-anchor="middle">100% OFFLINE INFERENCE · ZERO CLOUD AUDIO TRANSMISSION</text>
          <text x="750" y="465" fill="#4b5563" font-family="monospace" font-size="8" text-anchor="end">{disclaimer}</text>
        </svg>
        """

def render_header(site, trans, lang, current_page, depth=0):
    pfx = get_base_prefix(depth)
    
    # Calculate counterpart language URL that strictly preserves the counterpart page
    if current_page == "home":
        en_url = f"{pfx}en/"
        de_url = f"{pfx}de/"
    elif current_page == "projects":
        en_url = f"{pfx}en/projects/"
        de_url = f"{pfx}de/projects/"
    elif current_page == "research":
        en_url = f"{pfx}en/research/"
        de_url = f"{pfx}de/research/"
    elif current_page == "certificates":
        en_url = f"{pfx}en/certificates/"
        de_url = f"{pfx}de/certificates/"
    elif current_page.startswith("cert-"):
        cert_id = current_page.replace("cert-", "")
        en_url = f"{pfx}en/certificates/{cert_id}/"
        de_url = f"{pfx}de/certificates/{cert_id}/"
    elif current_page == "about":
        en_url = f"{pfx}en/about/"
        de_url = f"{pfx}de/about/"
    elif current_page == "contact":
        en_url = f"{pfx}en/contact/"
        de_url = f"{pfx}de/contact/"
    elif current_page.startswith("project-"):
        project_id = current_page.replace("project-", "")
        en_url = f"{pfx}en/projects/{project_id}/"
        de_url = f"{pfx}de/projects/{project_id}/"
    else:
        en_url = f"{pfx}en/"
        de_url = f"{pfx}de/"

    en_active = "active" if lang == "en" else ""
    de_active = "active" if lang == "de" else ""

    nav = trans["nav"]
    home_url = f"{pfx}{lang}/"
    projects_url = f"{pfx}{lang}/projects/"
    research_url = f"{pfx}{lang}/research/"
    certificates_url = f"{pfx}{lang}/certificates/"
    about_url = f"{pfx}{lang}/about/"
    contact_url = f"{pfx}{lang}/contact/"

    # Active states
    home_cls = "active" if current_page == "home" else ""
    projects_cls = "active" if (current_page == "projects" or current_page.startswith("project-")) else ""
    research_cls = "active" if current_page == "research" else ""
    certificates_cls = "active" if (current_page == "certificates" or current_page.startswith("cert-")) else ""
    about_cls = "active" if current_page == "about" else ""
    contact_cls = "active" if current_page == "contact" else ""

    theme_toggle_aria = nav.get("theme_toggle_aria", "Toggle light or dark theme")

    return f"""
    <header class="site-header">
      <div class="container header-inner">
        <a href="{home_url}" class="site-brand">
          <span class="brand-name">{site['author']['name']}</span>
          <span class="brand-tag">{site['tagline'][lang]}</span>
        </a>

        <nav aria-label="Main Navigation">
          <ul class="nav-links">
            <li><a href="{home_url}" class="{home_cls}" data-nav="home">{nav['home']}</a></li>
            <li><a href="{projects_url}" class="{projects_cls}" data-nav="projects">{nav['projects']}</a></li>
            <li><a href="{research_url}" class="{research_cls}" data-nav="research">{nav['research']}</a></li>
            <li><a href="{certificates_url}" class="{certificates_cls}" data-nav="certificates">{nav['certificates']}</a></li>
            <li><a href="{about_url}" class="{about_cls}" data-nav="about">{nav['about']}</a></li>
            <li><a href="{contact_url}" class="{contact_cls}" data-nav="contact">{nav['contact']}</a></li>
          </ul>
        </nav>

        <div class="header-actions">
          <!-- Switchable Light and Dark Themes Toggle -->
          <button id="themeToggle" class="theme-toggle-btn" aria-label="{theme_toggle_aria}" title="{theme_toggle_aria}">
            <span class="theme-icon-sun" aria-hidden="true">☀️</span>
            <span class="theme-icon-moon" aria-hidden="true">🌙</span>
          </button>

          <!-- Symmetrical Language Switcher -->
          <div class="lang-switcher" aria-label="Language selection">
            <a href="{en_url}" class="lang-btn {en_active}" data-lang="en">EN</a>
            <a href="{de_url}" class="lang-btn {de_active}" data-lang="de">DE</a>
          </div>

          <button id="mobileNavToggle" class="mobile-nav-toggle" aria-label="Toggle mobile menu" aria-expanded="false">☰</button>
        </div>
      </div>

      <!-- Mobile Navigation Drawer -->
      <div id="mobileDrawer" class="mobile-drawer" aria-label="Mobile Navigation">
        <div class="mobile-drawer-brand">
          <div class="mobile-drawer-name">{site['author']['name']}</div>
          <div class="mobile-drawer-tag">{site['tagline'][lang]}</div>
        </div>
        <ul class="mobile-drawer-links">
          <li><a href="{home_url}" class="{home_cls}">{nav['home']}</a></li>
          <li><a href="{projects_url}" class="{projects_cls}">{nav['projects']}</a></li>
          <li><a href="{research_url}" class="{research_cls}">{nav['research']}</a></li>
          <li><a href="{certificates_url}" class="{certificates_cls}">{nav['certificates']}</a></li>
          <li><a href="{about_url}" class="{about_cls}">{nav['about']}</a></li>
          <li><a href="{contact_url}" class="{contact_cls}">{nav['contact']}</a></li>
        </ul>
        <div class="mobile-drawer-actions">
          <button id="mobileThemeToggle" class="theme-toggle-btn" aria-label="{theme_toggle_aria}">
            <span class="theme-icon-sun" aria-hidden="true">☀️</span>
            <span class="theme-icon-moon" aria-hidden="true">🌙</span>
          </button>
          <div class="lang-switcher" aria-label="Language selection">
            <a href="{en_url}" class="lang-btn {en_active}" data-lang="en">EN</a>
            <a href="{de_url}" class="lang-btn {de_active}" data-lang="de">DE</a>
          </div>
        </div>
      </div>
    </header>
    """

def render_footer(site, trans, lang, depth=0):
    pfx = get_base_prefix(depth)
    footer = trans["footer"]
    author = site["author"]
    home_url = f"{pfx}{lang}/"
    projects_url = f"{pfx}{lang}/projects/"
    research_url = f"{pfx}{lang}/research/"
    certificates_url = f"{pfx}{lang}/certificates/"
    about_url = f"{pfx}{lang}/about/"
    contact_url = f"{pfx}{lang}/contact/"

    # Authorship & tech string
    attribution = footer.get("attribution", f"Created by {author['name']} · Built with HTML, CSS, JavaScript & Python")
    deg_0 = "B.Eng. Maschinenbau" if lang == "de" else "B.Eng. Mechanical Engineering"
    deg_1 = "M.Eng. Mechatronische und Cyber-Physische Systeme" if lang == "de" else "M.Eng. Mechatronics and Cyber-Physical Systems"

    return f"""
    <footer class="site-footer">
      <div class="container">
        <div class="footer-grid">
          <div>
            <div class="footer-col-title">{author['name']}</div>
            <p class="footer-tagline">
              {site['tagline'][lang]}
            </p>
            <p class="footer-degrees">
              {deg_0}<br>
              {deg_1}
            </p>
          </div>

          <div>
            <div class="footer-col-title">{trans['nav']['projects']} & {trans['nav']['research']}</div>
            <ul class="footer-links">
              <li><a href="{projects_url}">{trans['featured_projects']['filter_professional']}</a></li>
              <li><a href="{projects_url}">{trans['featured_projects']['filter_personal']}</a></li>
              <li><a href="{research_url}">{trans['research_page']['title']}</a></li>
              <li><a href="{certificates_url}">{trans['nav']['certificates']}</a></li>
              <li><a href="https://doi.org/10.1117/12.3111698" target="_blank" rel="noopener noreferrer">SPIE Paper (DOI) ↗</a></li>
            </ul>
          </div>

          <div>
            <div class="footer-col-title">{trans['nav']['about']} & {trans['nav']['contact']}</div>
            <ul class="footer-links">
              <li><a href="{about_url}">{trans['nav']['about']}</a></li>
              <li><a href="{contact_url}">{trans['nav']['contact']}</a></li>
              <li><a href="{author['linkedin_url']}" target="_blank" rel="noopener noreferrer">LinkedIn Profile ↗</a></li>
              <li><a href="{author['youtube_url']}" target="_blank" rel="noopener noreferrer">YouTube: {author['youtube_channel']} ↗</a></li>
            </ul>
          </div>
        </div>

        <div class="footer-bottom">
          <div class="footer-attribution">{attribution}</div>
          <div class="footer-rights">{footer['rights']}</div>
          <div><a href="#top" id="backToTop" class="back-to-top-link">{footer['back_to_top']} ↑</a></div>
        </div>
      </div>
    </footer>
    """

def render_html_shell(title, description, lang, content, site, trans, current_page, depth=0):
    pfx = get_base_prefix(depth)
    header = render_header(site, trans, lang, current_page, depth)
    footer = render_footer(site, trans, lang, depth)

    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="robots" content="noindex, nofollow">
  <title>{title} | {site['site_name']}</title>
  <meta name="description" content="{description}">
  
  <!-- Modern Favicon / Monogram Placeholder -->
  <link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><rect width='100' height='100' rx='20' fill='%23101418'/><text x='50' y='65' font-size='50' font-family='sans-serif' font-weight='bold' text-anchor='middle' fill='%237896AD'>KP</text></svg>">
  
  <!-- Instant Anti-FOUC Theme Initialization (Zero Flash) -->
  <script>
    (function() {{
      try {{
        var saved = localStorage.getItem('kunal_portfolio_theme');
        if (saved === 'light' || saved === 'dark') {{
          document.documentElement.setAttribute('data-theme', saved);
        }} else if (window.matchMedia && window.matchMedia('(prefers-color-scheme: light)').matches) {{
          document.documentElement.setAttribute('data-theme', 'light');
        }} else {{
          document.documentElement.setAttribute('data-theme', 'dark');
        }}
      }} catch (e) {{}}
    }})();
  </script>

  <!-- CSS Design System -->
  <link rel="stylesheet" href="{pfx}css/style.css?v=20261208b">
</head>
<body id="top">
  {header}

  <main>
    {content}
  </main>

  {footer}

  <!-- Client Interaction Script -->
  <script src="{pfx}js/main.js?v=20261207a"></script>
</body>
</html>
"""

def generate_homepage(site, trans, projects, certificates, lang):
    """Generates the premium personal engineering homepage:
    1. Hero: Text & authentic portrait (photo2_Edited.png) in balanced editorial composition.
    2. Featured Engineering & Research Highlights: 3 balanced cards.
    3. Personal Story (It All Started with Curiosity): Warm, authentic biographical introduction.
    4. Continuous Learning: Compact Certifications preview linking to /certificates/.
    5. Get in Touch (Let's Talk Engineering): Welcoming contact teaser.
    """
    pfx = get_base_prefix(1)
    hero = trans["hero"]
    pillars = trans["pillars"]
    featured = trans["featured_projects"]
    story = trans["personal_story"]
    home_contact = trans["home_contact"]
    author = site["author"]

    cv_filename = "Kunal_Bhai_Patel_CV_Public_EN.pdf" if lang == "en" else "Kunal_Bhai_Patel_CV_Public_DE.pdf"
    cv_url = f"{pfx}downloads/{cv_filename}"
    cv_cta = "Download CV (PDF)" if lang == "en" else "Lebenslauf herunterladen (PDF)"

    portrait_url = f"{pfx}media/portrait/photo2_Edited.png"
    portrait_alt = f"{author['name']} — {hero['title']}"

    # Section 1: Hero Section
    hero_html = f"""
    <section class="hero-section" id="hero">
      <div class="container">
        <div class="hero-grid">
          <!-- Left Column: Narrative & Action Gateway -->
          <div class="hero-content">
            <div class="hero-pill">
              <span style="display:inline-block; width:6px; height:6px; border-radius:50%; background:var(--accent-steel);"></span>
              {hero['pill']}
            </div>
            <h1 class="hero-title">{hero['title']}</h1>
            <p class="hero-lead">{hero['lead']}</p>
            <div class="hero-ctas">
              <a href="{pfx}{lang}/projects/" class="btn btn-primary">{hero['cta_projects']} →</a>
              <a href="{pfx}{lang}/research/" class="btn btn-secondary">{hero['cta_research']} →</a>
              <a href="{pfx}{lang}/about/" class="hero-subtle-link">{hero['cta_about']} →</a>
            </div>
            <div class="hero-credentials-line">
              <span>{hero['credentials_line']}</span>
            </div>
          </div>

          <!-- Right Column: Authentic Editorial Portrait -->
          <div class="hero-visual">
            <div class="hero-portrait-frame">
              <img src="{portrait_url}" alt="{portrait_alt}" class="hero-portrait-img" loading="eager" />
            </div>
          </div>
        </div>
      </div>
    </section>
    """

    # Section 2: Where Research Meets Curiosity — 3 Featured Engineering Highlights
    rio_card_img = f"{pfx}media/research/rio-sio/rio_sio_card.jpg"
    tb_card_img = f"{pfx}media/projects/industrial-testbench/hmi_operational.png"
    man_card_img = f"{pfx}media/research/man-energy/man_test_bench_illustrative.jpg"

    if lang == "de":
        sec_badge = "WO FORSCHUNG AUF NEUGIER TRIFFT"
        sec_title = "Ausgewählte Arbeiten aus Forschung & Automation"
        sec_desc = "Eine ausgewählte Übersicht aus hochpräziser optischer Robotik, eingebetteter Prozessregelung & Industrieprotokollen sowie industrieller Hochdruck-Prüfstandspraxis."

        rio_cat = "FORSCHUNG & MESSTECHNIK · TH DEGGENDORF"
        rio_status = "Masterarbeit"
        rio_title = "Rio sio: Robotische Prüfung optischer Oberflächen"
        rio_desc = "Master-Forschungsarbeit am TC Teisnach Optik zur automatisierten Prüfung mikroskopischer Oberflächendefekte bis ca. 6 µm mittels FANUC-Cobot und Spezialbeleuchtung."
        rio_cta = "Forschungsprojekt erkunden"

        tb_cat = "EIGENPROJEKT · INDUSTRIEAUTOMATION"
        tb_status = "Inbetriebnahme · Dez. 2026"
        tb_title = "Industrial Testbench V1.0"
        tb_desc = "ESP32-Automatisierungsprüfstand mit digitaler PI-Regelung, Modbus TCP, OPC-UA-Gateway (Python), MATLAB-Bedienoberfläche und Simulink-Validierung (RMSE 0,0253 °C)."
        tb_cta = "Testbench-Projekt ansehen"
        tb_repo_cta = "GitHub: Industrial-Testbench-V1 ↗"

        man_cat = "INDUSTRIEPRAXIS · PRÜFSTANDSTECHNIK"
        man_status = "Werkstudententätigkeit"
        man_title = "MAN Energy Solutions: Hochdruck-Prüfstände"
        man_desc = "Bedienung von Hochdruck-Prüfständen (N₂/O₂), Mehrventil-Schaltsequenzen, Siemens PCS 7 SCADA-Prozessüberwachung und Erstellung zweisprachiger Betriebshandbücher."
        man_cta = "Industrieprojekt ansehen"

        all_projects_cta = f"Alle Projekte ansehen ({len(projects)}) →"
        research_cta = "Forschungsübersicht & SPIE-Publikation →"
    else:
        sec_badge = "WHERE RESEARCH MEETS CURIOSITY"
        sec_title = "Featured Engineering & Research Highlights"
        sec_desc = "A balanced selection spanning precision optical robotics, embedded process control & industrial protocols, and high-pressure industrial test bench systems."

        rio_cat = "RESEARCH & METROLOGY · TH DEGGENDORF"
        rio_status = "Master's Research"
        rio_title = "Rio sio: Robotic Optical Surface Inspection"
        rio_desc = "Master's thesis research at TC Teisnach Optik automating surface defect detection down to ~6 µm using a FANUC CR-7iA/L collaborative robot and specialized illumination."
        rio_cta = "Explore Research Project"

        tb_cat = "PERSONAL PROJECT · INDUSTRIAL AUTOMATION"
        tb_status = "Commissioned · Dec 2026"
        tb_title = "Industrial Testbench V1.0"
        tb_desc = "ESP32-based industrial automation testbench with discrete PI control, Modbus TCP, OPC UA gateway (Python), MATLAB supervisory HMI, and Simulink validation (RMSE 0.0253 °C)."
        tb_cta = "Explore Testbench Project"
        tb_repo_cta = "GitHub: Industrial-Testbench-V1 ↗"

        man_cat = "INDUSTRIAL EXPERIENCE · TEST BENCH"
        man_status = "Working Student Experience"
        man_title = "MAN Energy Solutions: High-Pressure Systems"
        man_desc = "Operation of high-pressure N₂/O₂ test bench systems, valve sequencing, Siemens PCS 7 SCADA monitoring, and authoring comprehensive bilingual operating manuals."
        man_cta = "Explore Industrial Experience"

        all_projects_cta = f"Explore All Projects ({len(projects)}) →"
        research_cta = "Research Overview & SPIE Paper →"

    featured_work_html = f"""
    <section class="section" id="featured-work">
      <div class="container">
        <div class="section-header">
          <span class="section-badge">{sec_badge}</span>
          <h2>{sec_title}</h2>
          <p class="section-desc">{sec_desc}</p>
        </div>

        <div class="projects-grid">
          <!-- Highlight 1: Rio sio -->
          <article class="project-card" data-category="research">
            <a href="{pfx}{lang}/projects/rio-sio/" class="card-media" aria-label="{rio_title}">
              <img src="{rio_card_img}" alt="{rio_title}" class="project-card-img" loading="lazy" />
            </a>
            <div class="card-body">
              <div class="card-meta">
                <span class="card-category">{rio_cat}</span>
                <span class="project-status-badge">{rio_status}</span>
              </div>
              <h3 class="card-title"><a href="{pfx}{lang}/projects/rio-sio/">{rio_title}</a></h3>
              <p class="card-desc">{rio_desc}</p>
              <div class="card-tags">
                <span class="tag-pill">FANUC CR-7iA/L</span>
                <span class="tag-pill">Optical Metrology</span>
                <span class="tag-pill">PTC Creo</span>
                <span class="tag-pill">SPIE Paper</span>
              </div>
              <div style="margin-top: 1.25rem;">
                <a href="{pfx}{lang}/projects/rio-sio/" class="btn btn-secondary btn-sm" style="width: 100%;">{rio_cta} →</a>
              </div>
            </div>
          </article>

          <!-- Highlight 2: Industrial Testbench V1.0 -->
          <article class="project-card" data-category="personal">
            <a href="{pfx}{lang}/projects/industrial-testbench/" class="card-media" style="background: #0d131a;" aria-label="{tb_title}">
              <img src="{tb_card_img}" alt="{tb_title}" class="project-card-img" style="object-fit: contain;" loading="lazy" />
            </a>
            <div class="card-body">
              <div class="card-meta">
                <span class="card-category">{tb_cat}</span>
                <span class="project-status-badge">{tb_status}</span>
              </div>
              <h3 class="card-title"><a href="{pfx}{lang}/projects/industrial-testbench/">{tb_title}</a></h3>
              <p class="card-desc">{tb_desc}</p>
              <div class="card-tags">
                <span class="tag-pill">ESP32</span>
                <span class="tag-pill">Modbus TCP</span>
                <span class="tag-pill">OPC UA</span>
                <span class="tag-pill">MATLAB / Simulink</span>
              </div>
              <div style="margin-top: 1.25rem; display: flex; flex-direction: column; gap: 0.5rem;">
                <a href="{pfx}{lang}/projects/industrial-testbench/" class="btn btn-secondary btn-sm" style="width: 100%;">{tb_cta} →</a>
                <a href="https://github.com/Kunal-Bhai-Patel/Industrial-Testbench-V1" target="_blank" rel="noopener noreferrer" class="btn btn-outline btn-sm" style="width: 100%; font-size: 0.78rem;">{tb_repo_cta}</a>
              </div>
            </div>
          </article>

          <!-- Highlight 3: MAN Energy Solutions -->
          <article class="project-card" data-category="research">
            <a href="{pfx}{lang}/projects/man-energy/" class="card-media" aria-label="{man_title}">
              <img src="{man_card_img}" alt="{man_title}" class="project-card-img" loading="lazy" />
            </a>
            <div class="card-body">
              <div class="card-meta">
                <span class="card-category">{man_cat}</span>
                <span class="project-status-badge">{man_status}</span>
              </div>
              <h3 class="card-title"><a href="{pfx}{lang}/projects/man-energy/">{man_title}</a></h3>
              <p class="card-desc">{man_desc}</p>
              <div class="card-tags">
                <span class="tag-pill">High Pressure</span>
                <span class="tag-pill">Siemens PCS 7</span>
                <span class="tag-pill">P&ID</span>
                <span class="tag-pill">Bilingual Manuals</span>
              </div>
              <div style="margin-top: 1.25rem;">
                <a href="{pfx}{lang}/projects/man-energy/" class="btn btn-secondary btn-sm" style="width: 100%;">{man_cta} →</a>
              </div>
            </div>
          </article>
        </div>

        <div style="text-align: center; margin-top: 2.75rem; display: flex; justify-content: center; gap: 1rem; flex-wrap: wrap;">
          <a href="{pfx}{lang}/projects/" class="btn btn-primary">
            {all_projects_cta}
          </a>
          <a href="{pfx}{lang}/research/" class="btn btn-secondary">
            {research_cta}
          </a>
        </div>
      </div>
    </section>
    """

    # Section 4: Personal Story (It All Started with Curiosity)
    personal_story_html = f"""
    <section class="section" id="story">
      <div class="container container-narrow">
        <div class="personal-story-card">
          <span class="section-badge">{story['badge']}</span>
          <h2 class="personal-story-title">{story['heading']}</h2>
          <p class="personal-story-text">{story['text']}</p>
          <div style="margin-top: 1.5rem;">
            <a href="{pfx}{lang}/about/" class="btn btn-secondary btn-sm">{story['link']} →</a>
          </div>
        </div>
      </div>
    </section>
    """

    # Section 4b: Compact Continuous Learning / Certifications Preview
    hc = trans["home_certificates"]
    first_cert = certificates[0] if certificates else None
    cert_thumb_html = ""
    if first_cert:
        cert_title_str = first_cert["title"][lang]
        cert_issuer_str = first_cert["issuer"][lang]
        cert_date_str = first_cert["completion_date"][lang]
        cert_thumb_html = f"""
        <div class="home-cert-thumb-col">
          <a href="{pfx}{lang}/certificates/" class="home-cert-thumb-link" aria-label="{hc['cta']}">
            <div class="cert-paper-frame home-cert-paper">
              <img src="{pfx}{first_cert['thumbnail']}" alt="{cert_title_str} — {cert_issuer_str}" loading="lazy" />
            </div>
            <span class="home-cert-caption">{cert_title_str} · {cert_issuer_str} · {cert_date_str}</span>
          </a>
        </div>
        """

    home_certs_html = f"""
    <section class="section" id="home-certificates" style="padding-top: 0;">
      <div class="container container-narrow">
        <div class="home-cert-card">
          <div class="home-cert-copy">
            <span class="section-badge">{hc['eyebrow']}</span>
            <h2 class="home-cert-title">{hc['heading']}</h2>
            <p class="home-cert-desc">{hc['desc']}</p>
            <div style="margin-top: 1.25rem;">
              <a href="{pfx}{lang}/certificates/" class="btn btn-secondary btn-sm">{hc['cta']} →</a>
            </div>
          </div>
          {cert_thumb_html}
        </div>
      </div>
    </section>
    """

    # Section 5: Get in Touch (Let's Talk Engineering)
    home_contact_html = f"""
    <section class="section" id="home-contact">
      <div class="container container-narrow" style="text-align: center;">
        <h2 style="font-size: 1.85rem; margin-bottom: 0.85rem;">{home_contact['heading']}</h2>
        <p style="font-size: 1.05rem; color: var(--text-secondary); max-width: 580px; margin: 0 auto 1.75rem; line-height: 1.6;">
          {home_contact['desc']}
        </p>
        <div style="display: flex; justify-content: center; flex-wrap: wrap; gap: 0.85rem;">
          <a href="{pfx}{lang}/contact/" class="btn btn-primary">{home_contact['cta_contact']} →</a>
          <a href="{author['linkedin_url']}" target="_blank" rel="noopener noreferrer" class="btn btn-secondary">{home_contact['cta_linkedin']} ↗</a>
          <a href="{cv_url}" download="{cv_filename}" target="_blank" rel="noopener noreferrer" class="btn btn-secondary">
            <span class="btn-icon">📄</span> {cv_cta}
          </a>
        </div>
      </div>
    </section>
    """

    content = f"""
    {hero_html}
    {featured_work_html}
    {personal_story_html}
    {home_certs_html}
    {home_contact_html}
    """

    return render_html_shell(
        title=f"{author['name']} — {hero['title']}",
        description=hero['lead'],
        lang=lang,
        content=content,
        site=site,
        trans=trans,
        current_page="home",
        depth=1
    )

def generate_projects_page(site, trans, projects, lang):
    """Generates the dedicated Projects page with complete filterable gallery."""
    pfx = get_base_prefix(2)
    p_trans = trans["projects_page"]
    author = site["author"]

    project_cards_html = []
    for proj in projects:
        cat = proj["category"]
        p_id = proj["id"]
        p_title = proj["title"][lang]
        p_desc = proj["one_liner"][lang]
        p_status = proj["status"][lang]
        p_tags = proj["tags"][:4]
        
        detail_url = f"{pfx}{lang}/projects/{p_id}/"
        tags_html = "".join([f'<span class="tag-pill">{t}</span>' for t in p_tags])

        concept_badge_html = ""
        if proj.get("is_concept"):
            badge_text = "Concept · In Documentation" if lang == "en" else "Konzept · In Dokumentation"
            concept_badge_html = f'<span class="concept-badge"><span class="concept-badge-dot"></span>{badge_text}</span>'

        if proj.get("image"):
            card_visual = f'{concept_badge_html}<img src="{pfx}{proj["image"]}" alt="{p_title}" class="project-card-img" loading="lazy" />'
        else:
            card_visual = f'{concept_badge_html}{render_schematic(p_id, lang, is_detail=False)}'

        project_cards_html.append(f"""
        <article class="project-card" data-category="{cat}">
          <a href="{detail_url}" class="card-media" aria-label="{p_title}">
            {card_visual}
          </a>
          <div class="card-body">
            <div class="card-meta">
              <span class="card-category">{proj['category_label'][lang]}</span>
              <span class="project-status-badge">{p_status}</span>
            </div>
            <h3 class="card-title"><a href="{detail_url}">{p_title}</a></h3>
            <p class="card-desc">{p_desc}</p>
            <div class="card-tags">{tags_html}</div>
            <div style="margin-top: 1.25rem;">
              <a href="{detail_url}" class="btn btn-secondary btn-sm" style="width: 100%;">{trans['featured_projects']['view_case_study']} →</a>
            </div>
          </div>
        </article>
        """)

    all_cards = "\n".join(project_cards_html)

    content = f"""
    <!-- Dedicated Projects Header -->
    <header class="page-header">
      <div class="container">
        <span class="page-badge">{p_trans['badge']}</span>
        <h1 class="page-title">{p_trans['title']}</h1>
        <p class="page-lead">{p_trans['lead']}</p>
      </div>
    </header>

    <!-- Projects Gallery Section -->
    <section class="section">
      <div class="container">
        <!-- Filter Bar -->
        <div class="filter-bar" role="tablist" aria-label="Project filter options">
          <button class="filter-btn active" data-filter="all" role="tab" aria-selected="true">{p_trans['filter_all']}</button>
          <button class="filter-btn" data-filter="professional" role="tab" aria-selected="false">{p_trans['filter_professional']}</button>
          <button class="filter-btn" data-filter="personal" role="tab" aria-selected="false">{p_trans['filter_personal']}</button>
        </div>

        <!-- Cards Grid -->
        <div class="projects-grid">
          {all_cards}
        </div>
      </div>
    </section>
    """

    return render_html_shell(
        title=f"{p_trans['title']} | {author['name']}",
        description=p_trans['lead'],
        lang=lang,
        content=content,
        site=site,
        trans=trans,
        current_page="projects",
        depth=2
    )

def generate_research_page(site, trans, lang):
    """Generates the Research overview page featuring 3 back-to-back cards in a responsive grid, matching the Projects gallery layout."""
    pfx = get_base_prefix(2)
    r_trans = trans["research_page"]
    author = site["author"]
    
    rio = r_trans["rio_sio"]
    man = r_trans["man_energy"]
    pub = r_trans["publication"]

    # Tile 1: Rio sio
    rio_url = f"{pfx}{lang}/projects/rio-sio/"
    rio_tags = ["FANUC CR-7iA/L", "Optical Metrology", "PTC Creo", "Controlled Light"]
    rio_tags_html = "".join([f'<span class="tag-pill">{t}</span>' for t in rio_tags])
    
    # Tile 2: MAN Energy Solutions
    man_url = f"{pfx}{lang}/projects/man-energy/"
    man_tags = ["MAN Energy Solutions", "High Pressure", "Siemens PCS 7", "Operating Manuals"]
    man_tags_html = "".join([f'<span class="tag-pill">{t}</span>' for t in man_tags])
    
    # Tile 3: SPIE Publication
    pub_url = f"{pfx}{lang}/projects/cobotic-inspection/"
    pub_tags = ["SPIE Proceedings", "Video Explainer", "Collimated Light", "~6 µm Resolution"]
    pub_tags_html = "".join([f'<span class="tag-pill">{t}</span>' for t in pub_tags])

    if lang == "de":
        rio_badge = "FORSCHUNGSSCHWERPUNKT · MASTERARBEIT"
        rio_status = "Abgeschlossen · TH Deggendorf"
        rio_tile_title = "Rio sio: Robotische Prüfung optischer Oberflächen"
        rio_tile_desc = "Automatisierte Prüfung mikroskopischer Fehler auf optischen Oberflächen bis ca. 6 µm mit kollaborativem Roboter und Spezialbeleuchtung."
        rio_cta = "Forschungsprojekt erkunden →"

        man_badge = "INDUSTRIELLE FORSCHUNGSERFAHRUNG"
        man_status = "Praxistätigkeit (2023)"
        man_tile_title = "MAN Energy Solutions: Industrielle Versuchstechnik"
        man_tile_desc = "Betrieb von Hochdruck-Prüfständen, Gassteuerung (O2 / N2) über Siemens PCS 7, Ventilschaltungen und zweisprachige Handbücher."
        man_cta = "Erfahrungsbericht ansehen →"

        pub_badge = "WISSENSCHAFTLICHE PUBLIKATION"
        pub_status = "SPIE Proceedings (2026)"
        pub_tile_title = "Cobotic Inspection of Surface Imperfections"
        pub_tile_desc = "Veröffentlichung der Forschungsergebnisse aus Rio sio: Kollimierte UV-Beleuchtung und mikroskopische Defekterkennung."
        pub_cta = "Publikation & Video-Erklärung ansehen →"
    else:
        rio_badge = "FEATURED R&D · MASTER'S THESIS"
        rio_status = "Completed Research · TH Deggendorf"
        rio_tile_title = "Rio sio: Robotic Inspection of Optical Surfaces"
        rio_tile_desc = "Automated inspection of microscopic imperfections on optical surfaces down to ~6 µm using a collaborative robot and collimated illumination."
        rio_cta = "Explore Research Project →"

        man_badge = "INDUSTRIAL RESEARCH EXPERIENCE"
        man_status = "Industrial Experience (2023)"
        man_tile_title = "MAN Energy Solutions: High-Pressure Test Bench"
        man_tile_desc = "High-pressure test bench operation, oxygen and nitrogen gas control via Siemens PCS 7, valve operation, and authoring bilingual operating manuals."
        man_cta = "Explore Experience Details →"

        pub_badge = "SCIENTIFIC PUBLICATION"
        pub_status = "SPIE Proceedings (2026)"
        pub_tile_title = "Cobotic Inspection of Surface Imperfections"
        pub_tile_desc = "Co-authored peer-reviewed paper presenting the Rio sio experimental setup, collimated illumination, and ~6 µm defect resolution."
        pub_cta = "Explore Paper & Video Explainer →"

    content = f"""
    <!-- Dedicated Research Header -->
    <header class="page-header">
      <div class="container">
        <span class="page-badge">{r_trans['badge']}</span>
        <h1 class="page-title">{r_trans['title']}</h1>
        <p class="page-lead" style="max-width: 820px;">{r_trans['lead']}</p>
      </div>
    </header>

    <!-- Research Overview Gallery Section: 3 Tiles Back-to-Back -->
    <section class="section">
      <div class="container">
        
        <div class="projects-grid">
          
          <!-- Tile 1: Rio sio -->
          <article class="project-card" data-category="professional">
            <a href="{rio_url}" class="card-media" aria-label="{rio_tile_title}">
              <img src="{pfx}media/research/rio-sio/rio_sio_card.jpg" alt="{rio_tile_title}" class="project-card-img" loading="eager" />
            </a>
            <div class="card-body">
              <div class="card-meta">
                <span class="card-category">{rio_badge}</span>
                <span class="project-status-badge">{rio_status}</span>
              </div>
              <h2 class="card-title"><a href="{rio_url}">{rio_tile_title}</a></h2>
              <p class="card-desc">{rio_tile_desc}</p>
              <div class="card-tags">{rio_tags_html}</div>
              <div style="margin-top: 1.25rem;">
                <a href="{rio_url}" class="btn btn-primary btn-sm" style="width: 100%;">
                  {rio_cta}
                </a>
              </div>
            </div>
          </article>

          <!-- Tile 2: MAN Energy Solutions -->
          <article class="project-card" data-category="professional">
            <a href="{man_url}" class="card-media" aria-label="{man_tile_title}">
              <img src="{pfx}media/research/man-energy/man_test_bench_illustrative.jpg" alt="{man_tile_title}" class="project-card-img" loading="eager" />
            </a>
            <div class="card-body">
              <div class="card-meta">
                <span class="card-category">{man_badge}</span>
                <span class="project-status-badge">{man_status}</span>
              </div>
              <h2 class="card-title"><a href="{man_url}">{man_tile_title}</a></h2>
              <p class="card-desc">{man_tile_desc}</p>
              <div class="card-tags">{man_tags_html}</div>
              <div style="margin-top: 1.25rem;">
                <a href="{man_url}" class="btn btn-secondary btn-sm" style="width: 100%;">
                  {man_cta}
                </a>
              </div>
            </div>
          </article>

          <!-- Tile 3: SPIE Publication -->
          <article class="project-card" data-category="professional">
            <a href="{pub_url}" class="card-media" aria-label="{pub_tile_title}">
              <img src="{pfx}media/research/rio-sio/mirror0_375wave1706.jpg" alt="{pub_tile_title}" class="project-card-img" loading="lazy" />
            </a>
            <div class="card-body">
              <div class="card-meta">
                <span class="card-category">{pub_badge}</span>
                <span class="project-status-badge">{pub_status}</span>
              </div>
              <h2 class="card-title"><a href="{pub_url}">{pub_tile_title}</a></h2>
              <p class="card-desc">{pub_tile_desc}</p>
              <div class="card-tags">{pub_tags_html}</div>
              <div style="margin-top: 1.25rem;">
                <a href="{pub_url}" class="btn btn-secondary btn-sm" style="width: 100%;">
                  {pub_cta}
                </a>
              </div>
            </div>
          </article>

        </div>

      </div>
    </section>
    """

    return render_html_shell(
        title=f"{r_trans['title']} | {author['name']}",
        description=r_trans['lead'],
        lang=lang,
        content=content,
        site=site,
        trans=trans,
        current_page="research",
        depth=2
    )

def generate_certificates_overview_page(site, trans, certificates, lang):
    """Generates the expandable Certificates Overview gallery page (/en/certificates/, /de/certificates/).
    Adapts cleanly for 1 certificate (balanced horizontal card), 2 certificates (centered 2-column grid),
    3 certificates (balanced 3-column desktop row), or 4+ certificates (responsive 2-3 column gallery grid)."""
    pfx = get_base_prefix(2)
    c_trans = trans["certificates_page"]
    is_single = len(certificates) == 1
    is_two = len(certificates) == 2
    is_three = len(certificates) == 3

    cards_html = []
    for cert in certificates:
        c_id = cert["id"]
        c_title = cert.get("card_title", cert["title"])[lang]
        c_issuer = cert["issuer"][lang]
        c_date = cert["completion_date"][lang]
        c_desc = cert["short_desc"][lang]
        c_cta = cert["card_cta"][lang]
        c_badge = cert.get("category_badge", {}).get(lang, "")
        c_len = cert.get("course_length", {}).get(lang, "")
        c_pct = cert.get("completion", "")
        c_extra_tags = cert.get("card_tags", {}).get(lang, [])
        detail_url = f"{pfx}{lang}/certificates/{c_id}/"
        thumb_url = f"{pfx}{cert['thumbnail']}"

        meta_pills = []
        if c_pct:
            meta_pills.append(f'<span class="tag-pill">{c_pct}</span>')
        if c_len:
            meta_pills.append(f'<span class="tag-pill">{c_len}</span>')
        for tag in c_extra_tags:
            meta_pills.append(f'<span class="tag-pill">{tag}</span>')
        meta_pills_html = "".join(meta_pills)

        card_cls = "cert-card cert-card-single" if is_single else "cert-card"
        cards_html.append(f"""
        <article class="{card_cls}">
          <div class="cert-card-media-wrap">
            <div class="cert-paper-frame cert-thumb-frame">
              <img src="{thumb_url}" alt="{c_title} — {c_issuer}" class="cert-thumb-img" loading="eager" />
            </div>
          </div>
          <div class="cert-card-body">
            <div class="card-meta">
              <span class="card-category">{c_issuer}</span>
              <span class="project-status-badge">{c_date}</span>
            </div>
            <h2 class="cert-card-title">
              <a href="{detail_url}" class="cert-card-stretched-link">{c_title}</a>
            </h2>
            <p class="cert-card-desc">{c_desc}</p>
            <div class="card-tags" style="margin-bottom: 1.25rem;">
              <span class="tag-pill">{c_badge}</span>
              {meta_pills_html}
            </div>
            <div class="cert-card-action">
              <span class="btn btn-primary btn-sm cert-card-cta-btn">
                {c_cta} →
              </span>
            </div>
          </div>
        </article>
        """)

    if is_single:
        grid_cls = "certificates-gallery certificates-gallery--single"
    elif is_two:
        grid_cls = "certificates-gallery certificates-gallery--two"
    elif is_three:
        grid_cls = "certificates-gallery certificates-gallery--three"
    else:
        grid_cls = "certificates-gallery"
    cards_str = "\n".join(cards_html)

    content = f"""
    <!-- Dedicated Certificates Overview Header -->
    <header class="page-header">
      <div class="container">
        <span class="page-badge">{c_trans['eyebrow']}</span>
        <h1 class="page-title">{c_trans['title']}</h1>
        <p class="page-lead" style="max-width: 800px;">{c_trans['lead']}</p>
      </div>
    </header>

    <!-- Certificates Gallery Section -->
    <section class="section">
      <div class="container">
        <div class="{grid_cls}">
          {cards_str}
        </div>
      </div>
    </section>
    """

    return render_html_shell(
        title=c_trans["title"],
        description=c_trans["lead"],
        lang=lang,
        content=content,
        site=site,
        trans=trans,
        current_page="certificates",
        depth=2
    )

def render_profinet_conceptual_svg(lang="en"):
    """Generates a simplified, theme-adaptive conceptual SVG diagram explaining standard PROFINET roles."""
    ctrl_title = "IO Controller (PLC)" if lang == "en" else "IO-Controller (SPS)"
    ctrl_sub = "Cyclic process control" if lang == "en" else "Zyklische Prozesssteuerung"
    sup_title = "Engineering PC / IO Supervisor" if lang == "en" else "Engineering-PC / IO-Supervisor"
    sup_sub = "Configuration & diagnostics" if lang == "en" else "Konfiguration & Diagnose"
    net_label = "INDUSTRIAL ETHERNET / PROFINET NETWORK" if lang == "en" else "INDUSTRIAL ETHERNET / PROFINET-NETZWERK"
    io_title = "IO Device — Remote I/O" if lang == "en" else "IO-Device — Dezentrale E/A"
    io_sub = "Field sensors & actuators" if lang == "en" else "Feldsensoren & Aktoren"
    drv_title = "IO Device — Drive System" if lang == "en" else "IO-Device — Antriebssystem"
    drv_sub = "Motor & motion interface" if lang == "en" else "Antriebs- & Bewegungsschnittstelle"

    return f"""
    <svg class="cert-concept-svg" viewBox="0 0 820 310" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{net_label}">
      <!-- Top Row: Controller & Engineering Supervisor -->
      <rect x="115" y="24" width="230" height="72" rx="8" class="svg-box-primary" />
      <text x="230" y="54" text-anchor="middle" class="svg-title">{ctrl_title}</text>
      <text x="230" y="76" text-anchor="middle" class="svg-sub">{ctrl_sub}</text>

      <rect x="475" y="24" width="230" height="72" rx="8" class="svg-box-secondary" />
      <text x="590" y="54" text-anchor="middle" class="svg-title">{sup_title}</text>
      <text x="590" y="76" text-anchor="middle" class="svg-sub">{sup_sub}</text>

      <!-- Vertical links to Industrial Ethernet Bus -->
      <line x1="230" y1="96" x2="230" y2="148" class="svg-link-line" />
      <line x1="590" y1="96" x2="590" y2="148" class="svg-link-line" />
      <circle cx="230" cy="148" r="4.5" class="svg-node-dot" />
      <circle cx="590" cy="148" r="4.5" class="svg-node-dot" />

      <!-- Center Network Backbone Bar -->
      <rect x="55" y="136" width="710" height="36" rx="18" class="svg-bus-bar" />
      <text x="410" y="159" text-anchor="middle" class="svg-bus-label">{net_label}</text>

      <!-- Vertical links to Field IO Devices -->
      <line x1="230" y1="172" x2="230" y2="214" class="svg-link-line" />
      <line x1="590" y1="172" x2="590" y2="214" class="svg-link-line" />
      <circle cx="230" cy="172" r="4.5" class="svg-node-dot" />
      <circle cx="590" cy="172" r="4.5" class="svg-node-dot" />

      <!-- Bottom Row: Field IO Devices -->
      <rect x="115" y="214" width="230" height="72" rx="8" class="svg-box-secondary" />
      <text x="230" y="244" text-anchor="middle" class="svg-title">{io_title}</text>
      <text x="230" y="266" text-anchor="middle" class="svg-sub">{io_sub}</text>

      <rect x="475" y="214" width="230" height="72" rx="8" class="svg-box-secondary" />
      <text x="590" y="244" text-anchor="middle" class="svg-title">{drv_title}</text>
      <text x="590" y="266" text-anchor="middle" class="svg-sub">{drv_sub}</text>
    </svg>
    """

def generate_certificate_detail_page(site, trans, cert, lang):
    """Generates an individual certificate detail page (/en/certificates/<id>/, /de/certificates/<id>/).
    Supports:
    - Prominent lightbox-enabled display of the original certificate near the top (landscape or portrait)
    - Data-driven training metadata, external verification button, & introductory narrative
    - Interactive practical exercises gallery (e.g. Simulink Onramp)
    - Structured curriculum modules / topic cards + secondary official curriculum page + conceptual diagram + engineering relevance link."""
    pfx = get_base_prefix(3)
    c_trans = trans["certificates_page"]
    c_id = cert["id"]
    c_title = cert["title"][lang]
    c_issuer_short = cert["issuer"][lang]
    c_issuer_full = cert["issuer_full"][lang]
    c_recipient = cert["recipient"]
    c_date = cert["completion_date"][lang]
    c_desc = cert["short_desc"][lang]
    c_badge = cert.get("eyebrow", cert["category_badge"])[lang]
    c_sub = cert.get("subheading", {}).get(lang, "")
    cert_img_url = f"{pfx}{cert['image']}"
    cert_caption = cert.get("image_caption", {}).get(lang, f"{c_title} · {c_issuer_full} · {c_date}")
    overview_url = f"{pfx}{lang}/certificates/"

    # Header subtitle & optional multi-paragraph introduction
    intro_list = cert.get("introduction", {}).get(lang, [])
    if intro_list:
        lead_html = f'<p class="detail-lead cert-subheading">{c_sub}</p>' if c_sub else ""
        intro_paras_html = "".join([f"<p>{p}</p>" for p in intro_list])
        intro_block_html = f'<div class="cert-intro-prose">{intro_paras_html}</div>'
    else:
        lead_html = f'<p class="detail-lead" style="max-width: 760px;">{c_desc}</p>'
        intro_block_html = ""

    # Summary metadata fields (data-driven or legacy defaults)
    custom_fields = cert.get("summary_fields", {}).get(lang)
    if custom_fields:
        meta_items_html = "".join([
            f"""
            <div class="cert-meta-item">
              <span class="cert-meta-label">{item['label']}</span>
              <span class="cert-meta-val">{item['value']}</span>
            </div>
            """
            for item in custom_fields
        ])
    else:
        c_length = cert.get("course_length", {}).get(lang, "")
        c_pct = cert.get("completion", "")
        meta_items_html = f"""
        <div class="cert-meta-item">
          <span class="cert-meta-label">{c_trans['issuer_label']}</span>
          <span class="cert-meta-val">{c_issuer_full}</span>
        </div>
        <div class="cert-meta-item">
          <span class="cert-meta-label">{c_trans['recipient_label']}</span>
          <span class="cert-meta-val">{c_recipient}</span>
        </div>
        <div class="cert-meta-item">
          <span class="cert-meta-label">{c_trans['date_label']}</span>
          <span class="cert-meta-val">{c_date}</span>
        </div>
        <div class="cert-meta-item">
          <span class="cert-meta-label">{c_trans['length_label']}</span>
          <span class="cert-meta-val">{c_length}</span>
        </div>
        <div class="cert-meta-item">
          <span class="cert-meta-label">{c_trans['completion_label']}</span>
          <span class="cert-meta-val">{c_pct}</span>
        </div>
        """

    # Optional external certificate verification button
    ver_html = ""
    ver = cert.get("verification")
    if ver:
        ver_url = ver["url"]
        ver_lbl = ver["label"][lang]
        ver_note = ver.get("note", {}).get(lang, "")
        ver_html = f"""
        <div class="cert-verify-block">
          <a href="{ver_url}" target="_blank" rel="noopener noreferrer" class="btn btn-primary btn-sm cert-verify-btn">
            {ver_lbl} ↗
          </a>
          <span class="cert-verify-note">{ver_note}</span>
        </div>
        """

    # Right column secondary box: either training_explanation (Simulink) or experience_connection (Creo / PROFINET)
    right_secondary_html = ""
    expl = cert.get("training_explanation", {})
    exp_conn = cert.get("experience_connection", {})
    if expl:
        expl_heading = expl.get("heading", {}).get(lang, "")
        expl_paras = "".join([f"<p>{p}</p>" for p in expl.get("paragraphs", {}).get(lang, [])])
        right_secondary_html = f"""
        <div class="cert-about-box">
          <h2 class="cert-about-title">{expl_heading}</h2>
          <div class="cert-about-prose">
            {expl_paras}
          </div>
        </div>
        """
    elif exp_conn:
        conn_heading = exp_conn["heading"][lang]
        conn_paras = exp_conn.get("paragraphs", {}).get(lang)
        if not conn_paras and exp_conn.get("paragraph"):
            conn_paras = [exp_conn["paragraph"][lang]]
        conn_paras_html = "".join([f"<p>{p}</p>" for p in (conn_paras or [])])
        conn_lbl = exp_conn["link_label"][lang]
        conn_proj = exp_conn["project_id"]
        right_secondary_html = f"""
        <div class="cert-about-box">
          <h2 class="cert-about-title">{conn_heading}</h2>
          <div class="cert-about-prose">
            {conn_paras_html}
          </div>
          <div style="margin-top: 1rem;">
            <a href="{pfx}{lang}/projects/{conn_proj}/" class="about-milestone-link">{conn_lbl} →</a>
          </div>
        </div>
        """

    # Practical exercises section (e.g. Simulink Onramp)
    ex_sec = cert.get("exercises_section", {})
    exercises = cert.get("exercises", [])
    exercises_cards_html = []
    for ex in exercises:
        ex_img_url = f"{pfx}{ex['image']}"
        ex_alt = ex["alt"][lang]
        ex_title = ex["title"][lang]
        ex_desc = ex["description"][lang]
        ex_num = ex.get("num", "")

        secondary_html = ""
        if ex.get("secondary_image"):
            sec_url = f"{pfx}{ex['secondary_image']}"
            sec_alt = ex["secondary_alt"][lang]
            sec_lbl = ex["secondary_label"][lang]
            secondary_html = f"""
            <div class="cert-secondary-plot">
              <div class="cert-secondary-plot-thumb" data-lightbox tabindex="0" role="button" aria-label="{sec_alt}">
                <img src="{sec_url}" alt="{sec_alt}" loading="lazy" data-zoomable />
                <span class="cert-secondary-plot-label">{sec_lbl} <span class="zoom-hint">{c_trans['zoom_hint']}</span></span>
              </div>
            </div>
            """

        exercises_cards_html.append(f"""
        <figure class="photo-card cert-exercise-card">
          <div class="photo-card-media cert-diagram-frame" data-lightbox tabindex="0" role="button" aria-label="{ex_title} — {c_trans['zoom_hint']}">
            <img src="{ex_img_url}" alt="{ex_alt}" loading="eager" data-zoomable />
          </div>
          {secondary_html}
          <figcaption class="cert-exercise-caption">
            <div class="cert-exercise-title-row">
              <span class="cert-exercise-num">{ex_num}</span>
              <h3 class="cert-exercise-title">{ex_title}</h3>
              <span class="zoom-hint" style="margin-left: auto;">{c_trans['zoom_hint']}</span>
            </div>
            <p class="cert-exercise-desc">{ex_desc}</p>
          </figcaption>
        </figure>
        """)

    exercises_grid_html = ""
    if exercises:
        exercises_str = "\n".join(exercises_cards_html)
        exercises_grid_html = f"""
        <section class="section cert-exercises-section" id="exercises">
          <div class="container">
            <div class="section-header" style="margin-bottom: 2.25rem; text-align: left; max-width: 780px;">
              <span class="section-badge">{len(exercises)} · {c_trans['exercise_count_suffix'].upper()}</span>
              <h2>{ex_sec['heading'][lang]}</h2>
              <p class="section-desc" style="margin-left: 0; max-width: 760px;">{ex_sec['intro'][lang]}</p>
            </div>

            <div class="cert-exercises-grid">
              {exercises_str}
            </div>
          </div>
        </section>
        """

    # Six official curriculum modules / course topic cards (Creo-ibb or PROFINET)
    mod_sec = cert.get("modules_section", {})
    modules = cert.get("modules", [])
    modules_html = ""
    if modules:
        mod_cards = []
        is_bullet_mode = "bullets" in modules[0]
        item_word = ("Module" if lang == "en" else "Modul") if is_bullet_mode else ("Topic" if lang == "en" else "Thema")
        for m in modules:
            unit_label = m.get("units_de", m.get("units", "")) if lang == "de" else m.get("units", "")
            if is_bullet_mode:
                bullets_li = "".join([f"<li>{b}</li>" for b in m["bullets"][lang]])
                body_html = f'<ul class="cert-module-bullets">{bullets_li}</ul>'
            else:
                body_html = f'<p class="cert-module-summary">{m["summary"][lang]}</p>'
            mod_cards.append(f"""
            <article class="cert-module-card">
              <div class="cert-module-header">
                <span class="cert-module-badge">{item_word} {m['num']}</span>
                <span class="cert-module-units">{unit_label}</span>
              </div>
              <h3 class="cert-module-title">{m['title'][lang]}</h3>
              {body_html}
            </article>
            """)
        disc_html = f'<p class="section-desc" style="margin-left: 0; max-width: 760px;">{mod_sec["disclaimer"][lang]}</p>' if mod_sec.get("disclaimer") else ""
        modules_html = f"""
        <section class="section cert-modules-section" id="curriculum">
          <div class="container">
            <div class="section-header" style="margin-bottom: 2.25rem; text-align: left; max-width: 780px;">
              <span class="section-badge">{mod_sec['badge'][lang]}</span>
              <h2>{mod_sec['heading'][lang]}</h2>
              {disc_html}
            </div>

            <div class="cert-modules-grid">
              {"".join(mod_cards)}
            </div>
          </div>
        </section>
        """

    # Secondary official certificate page (e.g. Creo Page 2 curriculum document)
    sec_doc = cert.get("secondary_certificate_page")
    sec_doc_html = ""
    if sec_doc:
        sec_doc_url = f"{pfx}{sec_doc['image']}"
        sec_doc_heading = sec_doc["heading"][lang]
        sec_doc_caption = sec_doc["caption"][lang]
        sec_doc_alt = sec_doc["alt"][lang]
        sec_doc_html = f"""
        <section class="section cert-secondary-doc-section" id="official-curriculum">
          <div class="container">
            <div class="section-header" style="margin-bottom: 1.75rem; text-align: center; max-width: 720px; margin-left: auto; margin-right: auto;">
              <h2>{sec_doc_heading}</h2>
            </div>

            <div class="cert-secondary-doc-wrap">
              <figure class="cert-showcase-figure">
                <div class="cert-paper-frame cert-showcase-frame cert-secondary-paper" data-lightbox tabindex="0" role="button" aria-label="{sec_doc_heading} — {c_trans['certificate_alt_suffix']}">
                  <img src="{sec_doc_url}" alt="{sec_doc_alt}" loading="eager" data-zoomable />
                </div>
                <figcaption class="cert-showcase-figcaption">
                  <span>{sec_doc_caption}</span>
                  <span class="zoom-hint">{c_trans['zoom_hint']}</span>
                </figcaption>
              </figure>
            </div>
          </div>
        </section>
        """

    # Optional conceptual vector schematic (e.g. PROFINET roles)
    cd = cert.get("conceptual_diagram")
    cd_html = ""
    if cd and cd.get("id") == "profinet-roles":
        cd_html = f"""
        <section class="section cert-concept-section" id="conceptual-roles">
          <div class="container">
            <div class="section-header" style="margin-bottom: 1.5rem; text-align: left; max-width: 780px;">
              <span class="section-badge">{cd['kicker'][lang]}</span>
              <h2 style="font-size: 1.5rem;">{cd['heading'][lang]}</h2>
            </div>
            <figure class="cert-concept-figure">
              {render_profinet_conceptual_svg(lang)}
              <figcaption class="cert-concept-caption">{cd['caption'][lang]}</figcaption>
            </figure>
          </div>
        </section>
        """

    is_portrait_cert = bool(sec_doc)
    top_grid_cls = "cert-detail-top-grid cert-detail-top-grid--portrait" if is_portrait_cert else "cert-detail-top-grid"

    content = f"""
    <!-- Top Back Navigation -->
    <div class="container" style="padding-top: 1.5rem; padding-bottom: 0.5rem;">
      <a href="{overview_url}" class="back-link">{c_trans['back_to_certificates']}</a>
    </div>

    <!-- Certificate Header -->
    <header class="detail-hero" style="padding-top: 1.5rem; padding-bottom: 2rem;">
      <div class="container">
        <div class="project-kicker-row">
          <span class="kicker">{c_badge}</span>
          <span class="project-status-badge">{c_issuer_short} · {c_date}</span>
        </div>
        <h1 class="detail-title">{c_title}</h1>
        {lead_html}
        {intro_block_html}
      </div>
    </header>

    <!-- Prominent Original Certificate Showcase & Concise Training Overview -->
    <section class="section" style="padding-bottom: 2.25rem;">
      <div class="container">
        <div class="{top_grid_cls}">
          <!-- Left: Original Certificate Display with Click-to-Enlarge Lightbox -->
          <figure class="cert-showcase-figure">
            <div class="cert-paper-frame cert-showcase-frame" data-lightbox tabindex="0" role="button" aria-label="{c_title} — {c_trans['certificate_alt_suffix']}">
              <img src="{cert_img_url}" alt="{c_title} — {c_issuer_full} ({c_recipient}, {c_date})" loading="eager" data-zoomable />
            </div>
            <figcaption class="cert-showcase-figcaption">
              <span>{cert_caption}</span>
              <span class="zoom-hint">{c_trans['zoom_hint']}</span>
            </figcaption>
          </figure>

          <!-- Right: Verified Metadata, External Verification Link, & Contextual Box -->
          <div class="cert-summary-col">
            <div class="cert-meta-card">
              <div class="cert-meta-grid">
                {meta_items_html}
              </div>
              {ver_html}
            </div>

            {right_secondary_html}
          </div>
        </div>
      </div>
    </section>

    {exercises_grid_html}
    {modules_html}
    {cd_html}
    {sec_doc_html}

    <!-- Bottom Navigation Back to Overview -->
    <section class="section" style="padding-top: 0; padding-bottom: 3.5rem;">
      <div class="container">
        <div class="cert-bottom-back-bar">
          <a href="{overview_url}" class="btn btn-secondary">{c_trans['back_to_certificates']}</a>
        </div>
      </div>
    </section>
    """

    return render_html_shell(
        title=f"{c_title} — {c_issuer_short}",
        description=c_desc,
        lang=lang,
        content=content,
        site=site,
        trans=trans,
        current_page=f"cert-{c_id}",
        depth=3
    )

def generate_about_page(site, trans, lang):
    """Generates the dedicated About Me page with the approved personal story chapters and hero photograph."""
    pfx = get_base_prefix(2)
    a_trans = trans["about_page"]
    author = site["author"]

    cv_filename = "Kunal_Bhai_Patel_CV_Public_EN.pdf" if lang == "en" else "Kunal_Bhai_Patel_CV_Public_DE.pdf"
    cv_url = f"{pfx}downloads/{cv_filename}"
    cv_cta = "Download CV (PDF)" if lang == "en" else "Lebenslauf herunterladen (PDF)"

    # Editorial Chapters HTML
    chapters_html = []
    for ch in a_trans.get("chapters", []):
        paras_html = "".join([f"<p>{p.replace('{pfx}', pfx).replace('{lang}', lang)}</p>" for p in ch["paragraphs"]])
        chapters_html.append(f"""
        <article class="about-chapter">
          <span class="about-chapter-num">{ch['kicker']}</span>
          <h2 class="about-chapter-title">{ch['title']}</h2>
          <div class="about-prose">
            {paras_html}
          </div>
        </article>
        """)
    all_chapters_str = "\n".join(chapters_html)

    # Milestones Timeline
    milestones_html_list = []
    for m in a_trans.get("milestones", []):
        tag_html = f'<span class="about-milestone-tag">{m["tag"]}</span>' if m.get("tag") else ""
        org_html = f'<div class="about-milestone-org">{m["org"]}</div>' if m.get("org") else ""
        desc_html = f'<div class="about-milestone-desc">{m["desc"]}</div>' if m.get("desc") else ""
        link_html = ""
        if m.get("link"):
            link_url = f"{pfx}{lang}/projects/rio-sio/"
            link_text = "Explore Rio sio Project →" if lang == "en" else "Rio sio Projekt ansehen →"
            link_html = f'<div style="margin-top:0.35rem;"><a href="{link_url}" class="about-milestone-link">{link_text}</a></div>'

        milestones_html_list.append(f"""
        <div class="about-milestone-item">
          <div class="about-milestone-header">
            <span class="about-milestone-period">{m['period']}</span>
            {tag_html}
          </div>
          <div class="about-milestone-title">{m['title']}</div>
          {org_html}
          {desc_html}
          {link_html}
        </div>
        """)
    milestones_html = "\n".join(milestones_html_list)

    # Competencies table localized
    if lang == "de":
        comp_rows = [
            ("CAD & Konstruktion", "PTC Creo Parametric, SolidWorks, Zeichnungserstellung"),
            ("Robotik & Steuerung", "FANUC CR-7iA/L, Siemens PCS 7 (Bedienung), FluidNC"),
            ("Berechnung & Code", "ANSYS, MATLAB, Python (Automatisierungsskripte)"),
            ("Fertigungstechnik", "FDM-3D-Druck, Toleranzprüfung, mechanischer Aufbau"),
            ("Sprachen", "Deutsch (sehr gut / Goethe B2), Englisch (fließend)")
        ]
    else:
        comp_rows = [
            ("CAD / Modeling", "PTC Creo Parametric, SolidWorks, Technical Drawings"),
            ("Robotics / Control", "FANUC CR-7iA/L, Siemens PCS 7 (Operation), FluidNC"),
            ("Analysis / Code", "ANSYS, MATLAB, Python (Applied automation)"),
            ("Fabrication", "FDM / 3D Printing, Calibration, Physical Commissioning"),
            ("Languages", "English (Fluent), German (Goethe B2 / Professional)")
        ]

    comp_table_html = "".join([f"""
      <tr>
        <td class="spec-key">{r[0]}</td>
        <td class="spec-val">{r[1]}</td>
      </tr>
    """ for r in comp_rows])

    content = f"""
    <!-- Dedicated About Header -->
    <header class="page-header">
      <div class="container">
        <span class="page-badge">{a_trans['badge']}</span>
        <h1 class="page-title">{a_trans['title']}</h1>
        <p class="page-lead">{a_trans['lead']}</p>
      </div>
    </header>

    <!-- About Main Content -->
    <section class="section">
      <div class="container">
        <!-- Hero Introduction: Headline on Left, Selected Photograph on Right -->
        <div class="about-hero-grid">
          <div class="about-hero-content">
            <span class="section-badge" style="margin-bottom: 0.75rem;">{a_trans['badge']}</span>
            <h2 class="about-hero-headline">{a_trans['hero_headline']}</h2>
            <p class="about-hero-subtitle">{a_trans['hero_subtitle']}</p>
            <p style="color: var(--text-secondary); line-height: 1.72; font-size: 1.05rem; margin-bottom: 1.5rem;">
              {"My fascination with engineering began long before I knew what an engineer actually did. From taking apart toy cars to explore their motors, to programming collaborative robots and custom kinematics." if lang == "en" else "Meine Begeisterung für Technik begann schon lange bevor ich überhaupt wusste, was ein Ingenieur macht. Vom Zerlegen kleiner Spielzeugautos bis zum Bau robotergestützter Prüfsysteme und eigener Bewegungssteuerungen."}
            </p>
            <div style="display: flex; gap: 0.85rem; flex-wrap: wrap;">
              <a href="{pfx}{lang}/projects/rio-sio/" class="btn btn-primary btn-sm">
                {"Explore Rio sio Research Project →" if lang == "en" else "Rio sio Forschungsprojekt erkunden →"}
              </a>
              <a href="{pfx}{lang}/projects/" class="btn btn-secondary btn-sm">
                {"Workshop Projects →" if lang == "en" else "Werkstattprojekte →"}
              </a>
              <a href="{cv_url}" download="{cv_filename}" target="_blank" rel="noopener noreferrer" class="btn btn-secondary btn-sm">
                <span class="btn-icon">📄</span> {cv_cta}
              </a>
            </div>
          </div>

          <figure class="about-hero-photo-wrapper">
            <a href="{pfx}media/portrait/kunal_graduation.jpg" target="_blank" rel="noopener noreferrer" class="about-photo-link" title="{"Click to view full photograph" if lang == "en" else "Klicken zum Vergrößern des Fotos"}">
              <img src="{pfx}media/portrait/kunal_graduation.jpg" alt="{"Kunal Bhai Patel — Graduation at Technische Hochschule Deggendorf" if lang == "en" else "Kunal Bhai Patel — Akademische Abschlussfeier an der Technischen Hochschule Deggendorf"}" loading="eager" class="about-hero-img" width="2176" height="2589" />
              <span class="photo-expand-badge">🔍 {"Enlarge" if lang == "en" else "Vergrößern"}</span>
            </a>
            <figcaption>
              <span>{a_trans['hero_caption']}</span>
            </figcaption>
          </figure>
        </div>

        <div class="detail-layout">
          <!-- Main Narrative Column: 4 Editorial Chapters -->
          <div class="detail-main">
            {all_chapters_str}

            <!-- Required "About This Website" Section -->
            <div style="background: var(--bg-surface); border: 1px solid var(--border-medium); border-left: 4px solid var(--accent-steel); border-radius: var(--radius-md); padding: 1.75rem; margin-top: 2.5rem;">
              <h3 style="font-size: 1.2rem; margin-bottom: 0.75rem; color: var(--text-primary);">
                🌐 {a_trans['website_section']['title']}
              </h3>
              <p style="color: var(--text-secondary); line-height: 1.7; font-size: 0.94rem;">
                {a_trans['website_section']['text']}
              </p>
            </div>
          </div>

          <!-- Sidebar Column: Milestones Timeline, Competencies, and Inquiries -->
          <aside class="detail-sidebar">
            <!-- Milestones Timeline Box -->
            <div class="sidebar-box">
              <div class="sidebar-box-title">{a_trans['milestones_title']}</div>
              <div class="about-milestone-list">
                {milestones_html}
              </div>
            </div>

            <!-- Technical Competencies Table -->
            <div class="sidebar-box">
              <div class="sidebar-box-title">{a_trans['competencies_title']}</div>
              <table class="specs-table">
                <tbody>
                  {comp_table_html}
                </tbody>
              </table>
            </div>

            <!-- Featured Case Study Card -->
            <div class="sidebar-box" style="border-left: 3px solid var(--accent-steel);">
              <div class="sidebar-box-title">{a_trans['case_study_card_title']}</div>
              <p style="font-size: 0.85rem; color: var(--text-secondary); line-height: 1.6; margin-bottom: 1rem;">
                {a_trans['case_study_card_text']}
              </p>
              <a href="{pfx}{lang}/projects/rio-sio/" class="btn btn-secondary btn-sm" style="width: 100%;">
                {a_trans['case_study_card_cta']}
              </a>
            </div>

            <!-- Location & Contact Box -->
            <div class="sidebar-box">
              <div class="sidebar-box-title">{"Location & Contact" if lang == "en" else "Standort & Kontakt"}</div>
              <p style="font-size: 0.88rem; color: var(--text-secondary); margin-bottom: 1rem; line-height: 1.6;">
                {"Based in North Rhine-Westphalia, Germany.<br>Available for engineering opportunities and collaborations." if lang == "en" else "Wohnhaft in Nordrhein-Westfalen, Deutschland.<br>Offen für ingenieurtechnische Aufgaben und Kooperationen."}
              </p>
              <a href="{pfx}{lang}/contact/" class="btn btn-primary btn-sm" style="width: 100%;">
                {trans['nav']['contact']} →
              </a>
            </div>

            <!-- Curriculum Vitae Download Box -->
            <div class="sidebar-box">
              <div class="sidebar-box-title">{"Curriculum Vitae" if lang == "en" else "Lebenslauf"}</div>
              <p style="font-size: 0.88rem; color: var(--text-secondary); margin-bottom: 1rem; line-height: 1.6;">
                {"A concise two-page overview of my engineering education, practical experience, and technical competencies." if lang == "en" else "Eine kompakte zweiseitige Übersicht über Ausbildung, praktische Ingenieurerfahrung und Fachkenntnisse."}
              </p>
              <a href="{cv_url}" download="{cv_filename}" target="_blank" rel="noopener noreferrer" class="btn btn-secondary btn-sm" style="width: 100%;">
                <span class="btn-icon">📄</span> {cv_cta}
              </a>
            </div>
          </aside>
        </div>
      </div>
    </section>
    """

    return render_html_shell(
        title=f"{a_trans['title']} | {author['name']}",
        description=a_trans['lead'],
        lang=lang,
        content=content,
        site=site,
        trans=trans,
        current_page="about",
        depth=2
    )

def generate_contact_page(site, trans, lang):
    """Generates the simplified, elegant Contact page with direct channels (Email, LinkedIn, CV, YouTube). No forms."""
    pfx = get_base_prefix(2)
    c_trans = trans["contact_page"]
    author = site["author"]
    cv_filename = "Kunal_Bhai_Patel_CV_Public_EN.pdf" if lang == "en" else "Kunal_Bhai_Patel_CV_Public_DE.pdf"
    cv_url = f"{pfx}downloads/{cv_filename}"

    subject_raw = "Engineering Inquiry | Kunal Bhai Patel" if lang == "en" else "Ingenieuranfrage | Kunal Bhai Patel"
    subject_encoded = urllib.parse.quote(subject_raw)
    mailto_url = f"mailto:{author['email']}?subject={subject_encoded}"
    outlook_web_url = f"https://outlook.live.com/mail/0/deeplink/compose?to={author['email']}&subject={subject_encoded}"
    gmail_web_url = f"https://mail.google.com/mail/?view=cm&fs=1&to={author['email']}&su={subject_encoded}"

    content = f"""
    <!-- Dedicated Contact Header -->
    <header class="page-header">
      <div class="container">
        <span class="page-badge">{c_trans['badge']}</span>
        <h1 class="page-title">{c_trans['title']}</h1>
        <p class="page-lead">{c_trans['lead']}</p>
      </div>
    </header>

    <!-- Contact Channels Section -->
    <section class="section">
      <div class="container">
        <!-- Option 1: Prominent Direct Email Channel -->
        <div class="contact-hero-card">
          <div class="contact-hero-content">
            <span class="section-badge" style="margin-bottom: 0.35rem;">{"DIRECT INQUIRIES" if lang == "en" else "DIREKTE ANFRAGEN"}</span>
            <h2 style="font-size: 1.45rem; margin-bottom: 0.45rem;">{c_trans['email_card_title']}</h2>
            <p style="color: var(--text-secondary); font-size: 0.95rem; line-height: 1.6; margin-bottom: 0.5rem;">
              {c_trans['email_card_desc']}
            </p>
            <div>
              <a href="{mailto_url}" class="contact-email-addr" title="{"Click to compose email" if lang == "en" else "Klicken zum Schreiben einer E-Mail"}">{author['email']}</a>
            </div>

            <!-- Browser Webmail Quick Links -->
            <div class="webmail-quick-links">
              <span class="webmail-label">{c_trans.get('open_client_label', 'Or compose directly in:' if lang == 'en' else 'Oder direkt im Browser öffnen:')}</span>
              <a href="{outlook_web_url}" target="_blank" rel="noopener noreferrer" class="webmail-link">
                Outlook Web ↗
              </a>
              <span class="webmail-divider">·</span>
              <a href="{gmail_web_url}" target="_blank" rel="noopener noreferrer" class="webmail-link">
                Gmail ↗
              </a>
            </div>
          </div>

          <div class="contact-hero-actions">
            <!-- Button 1: Open Outlook or default mail client -->
            <a href="{mailto_url}" class="btn btn-primary contact-email-btn" title="{"Open Outlook or default email client" if lang == "en" else "In Outlook oder Standard-Mailprogramm öffnen"}">
              <span class="btn-icon">✉️</span> {c_trans['email_cta']}
            </a>

            <!-- Button 2: One-click Copy Email -->
            <button type="button" class="btn btn-secondary contact-copy-btn" data-email="{author['email']}" onclick="window.copyEmailAddress && window.copyEmailAddress(this, '{author['email']}');" aria-label="{"Copy email address" if lang == "en" else "E-Mail-Adresse kopieren"}">
              <span class="copy-icon">📋</span>
              <span class="copy-text">{c_trans.get('copy_email_cta', 'Copy Email Address' if lang == 'en' else 'E-Mail-Adresse kopieren')}</span>
            </button>
          </div>
        </div>

        <!-- Inline Fail-Safe Copy Handler (Zero Latency & Cache Immunity) -->
        <script>
          if (!window.copyEmailAddress) {{
            window.copyEmailAddress = function(btn, email) {{
              if (!btn) return;
              email = email || btn.getAttribute('data-email') || 'kunalbhaipatel@gmail.com';
              var copyIcon = btn.querySelector('.copy-icon');
              var copyText = btn.querySelector('.copy-text');
              var origText = btn.getAttribute('data-orig-text') || (copyText ? copyText.textContent : '');
              var origIcon = btn.getAttribute('data-orig-icon') || (copyIcon ? copyIcon.textContent : '📋');
              btn.setAttribute('data-orig-text', origText);
              btn.setAttribute('data-orig-icon', origIcon);

              btn.classList.add('btn-copied');
              if (copyIcon) copyIcon.textContent = '✓';
              if (copyText) {{
                copyText.textContent = document.documentElement.lang === 'de' ? 'E-Mail kopiert!' : 'Email Copied!';
              }}

              function fb(text) {{
                try {{
                  var ta = document.createElement('textarea');
                  ta.value = text;
                  ta.setAttribute('readonly', '');
                  ta.style.position = 'fixed';
                  ta.style.left = '-9999px';
                  document.body.appendChild(ta);
                  ta.select();
                  document.execCommand('copy');
                  document.body.removeChild(ta);
                }} catch (e) {{}}
              }}

              try {{
                if (navigator.clipboard && navigator.clipboard.writeText) {{
                  navigator.clipboard.writeText(email).catch(function() {{ fb(email); }});
                }} else {{
                  fb(email);
                }}
              }} catch (err) {{
                fb(email);
              }}

              if (btn._copyTimer) clearTimeout(btn._copyTimer);
              btn._copyTimer = setTimeout(function() {{
                btn.classList.remove('btn-copied');
                if (copyIcon) copyIcon.textContent = origIcon;
                if (copyText) copyText.textContent = origText;
              }}, 2500);
            }};
          }}
        </script>

        <!-- Secondary Channels Grid: LinkedIn, Curriculum Vitae, YouTube -->
        <div class="contact-secondary-grid">
          <!-- Option 2: LinkedIn -->
          <div class="contact-card">
            <span class="side-card-badge">LINKEDIN</span>
            <h3 class="contact-card-title">{c_trans['linkedin_card_title']}</h3>
            <p class="contact-card-text">{c_trans['linkedin_card_desc']}</p>
            <div style="margin-top: auto; padding-top: 1rem;">
              <a href="{author['linkedin_url']}" target="_blank" rel="noopener noreferrer" class="btn btn-secondary btn-sm" style="width: 100%;">
                {c_trans['linkedin_cta']} ↗
              </a>
            </div>
          </div>

          <!-- Option 3: Curriculum Vitae -->
          <div class="contact-card">
            <span class="side-card-badge">CURRICULUM VITAE</span>
            <h3 class="contact-card-title">{c_trans['cv_card_title']}</h3>
            <p class="contact-card-text">{c_trans['cv_card_desc']}</p>
            <div style="margin-top: auto; padding-top: 1rem;">
              <a href="{cv_url}" download="{cv_filename}" target="_blank" rel="noopener noreferrer" class="btn btn-secondary btn-sm" style="width: 100%;">
                <span class="btn-icon">📄</span> {c_trans['cv_cta']}
              </a>
            </div>
          </div>

          <!-- Option 4: YouTube -->
          <div class="contact-card">
            <span class="side-card-badge">YOUTUBE</span>
            <h3 class="contact-card-title">{c_trans['youtube_card_title']}</h3>
            <p class="contact-card-text">{c_trans['youtube_card_desc']}</p>
            <div style="margin-top: auto; padding-top: 1rem;">
              <a href="{author['youtube_url']}" target="_blank" rel="noopener noreferrer" class="btn btn-secondary btn-sm" style="width: 100%;">
                {c_trans['youtube_cta']} ↗
              </a>
            </div>
          </div>
        </div>

        <!-- Privacy & Static Hosting Notice -->
        <div style="text-align: center; margin-top: 3.5rem; padding: 1.5rem; background: var(--bg-surface-subtle); border: 1px solid var(--border-subtle); border-radius: var(--radius-sm); max-width: 720px; margin-left: auto; margin-right: auto;">
          <p style="font-family: var(--font-mono); font-size: 0.78rem; color: var(--text-muted); line-height: 1.55;">
            {c_trans['notice']}
          </p>
        </div>
      </div>
    </section>
    """

    return render_html_shell(
        title=f"{c_trans['title']} | {author['name']}",
        description=c_trans['lead'],
        lang=lang,
        content=content,
        site=site,
        trans=trans,
        current_page="contact",
        depth=2
    )

def generate_rio_sio_detail(site, trans, project, lang):
    """Generates the comprehensive, rich Rio sio research case study with all 12 sections, 3 videos, real laboratory photographs, and metrics."""
    pfx = get_base_prefix(3)
    c = trans.get("rio_sio_case_study", {})
    p_tmpl = trans["project_template"]
    p_title = project["title"][lang]
    p_oneliner = project["one_liner"][lang]
    fmea_pdf_url = f"{pfx}downloads/Rio_sio_FMEA_Case_Study.pdf"
    
    # Hero tags
    tags_html = "".join([f'<span class="tag">{t}</span>' for t in c["meta"]["tags"]])

    content = f"""
    <div class="container" style="padding-top: 1.5rem; padding-bottom: 0.5rem;">
      <a href="{pfx}{lang}/projects/" class="back-link">{p_tmpl['back_to_projects']}</a>
    </div>

    <!-- 00. Hero Section -->
    <header class="hero" id="overview">
      <div class="container herogrid">
        <div>
          <span class="kicker">{c['meta']['kicker']}</span>
          <h1 style="font-size: clamp(2.3rem, 4.2vw, 3.6rem); line-height: 1.15; margin: 0.75rem 0 1.25rem;">{c['meta']['title']}</h1>
          <p class="lead" style="font-size: 1.15rem; color: var(--text-secondary); line-height: 1.65; max-width: 620px;">{c['meta']['lead']}</p>
          <div class="tags">
            {tags_html}
          </div>
          <div class="actions">
            <a class="btn btn-primary" href="#story">{c['meta']['cta_explore']}</a>
            <a class="btn btn-secondary" href="#fmea-case-study">{c['meta']['cta_fmea']}</a>
            <a class="btn btn-secondary" href="#publication">{c['meta']['cta_publication']}</a>
          </div>
        </div>
        <figure class="rio-hero-photo">
          <img alt="{c['meta']['hero_caption']}" loading="eager" src="{pfx}media/research/rio-sio/20250506_175617.jpg" />
          <figcaption>{c['meta']['hero_caption']}</figcaption>
        </figure>
      </div>

      <!-- Compact Recruiter Project Overview Card -->
      <div class="container" style="margin-top: 2.25rem;">
        <div class="rio-overview-card">
          <div class="rio-overview-header">
            <span class="rio-overview-badge">{"Research & Development Project Brief" if lang == "en" else "Forschungsprojekt im Überblick"}</span>
            <span class="rio-overview-meta">{"Master's Thesis Research · TH Deggendorf" if lang == "en" else "Master-Forschungsarbeit · TH Deggendorf"}</span>
          </div>
          <div class="rio-overview-grid">
            <div class="rio-overview-item">
              <span class="rio-overview-label">{"Research Institution" if lang == "en" else "Forschungsinstitut"}</span>
              <span class="rio-overview-val">Technologie Campus Teisnach Optik, TH Deggendorf</span>
            </div>
            <div class="rio-overview-item">
              <span class="rio-overview-label">{"Research Focus" if lang == "en" else "Forschungsschwerpunkt"}</span>
              <span class="rio-overview-val">{"Automated inspection of imperfections on optical surfaces" if lang == "en" else "Automatisierte Inspektion von Unvollkommenheiten auf optischen Oberflächen"}</span>
            </div>
            <div class="rio-overview-item">
              <span class="rio-overview-label">{"Core Technologies" if lang == "en" else "Kerntechnologien"}</span>
              <span class="rio-overview-val">{"FANUC CR-7iA/L, mechanical design, optical metrology, high-resolution imaging and controlled illumination" if lang == "en" else "FANUC CR-7iA/L, CAD-Konstruktion, optische Messtechnik, hochauflösende Bildgebung und kontrollierte Beleuchtung"}</span>
            </div>
            <div class="rio-overview-item">
              <span class="rio-overview-label">{"My Contributions" if lang == "en" else "Eigene Ingenieurbeiträge"}</span>
              <span class="rio-overview-val">{"CAD, mechanical and optomechanical integration, optical alignment, illumination experiments, robotic positioning, manual calibration and experimental validation" if lang == "en" else "CAD, mechanische und optomechatronische Integration, optische Justage, Beleuchtungsexperimente, Roboterkinematik, manuelle Kalibrierung und experimentelle Validierung"}</span>
            </div>
            <div class="rio-overview-item rio-overview-span">
              <span class="rio-overview-label">{"Research Outcome" if lang == "en" else "Forschungsergebnis & Validierung"}</span>
              <span class="rio-overview-val">{"Microscopic surface-defect inspection (~6 µm), experimental prototype and co-authored publication in SPIE Proceedings (DOI: 10.1117/12.3111698)" if lang == "en" else "Mikroskopische Oberflächendefekterkennung (~6 µm), Versuchsprototyp und Co-Autorenschaft in den SPIE Proceedings (DOI: 10.1117/12.3111698)"}</span>
            </div>
          </div>
        </div>
      </div>
    </header>

    <!-- 00b. System Demonstration Video -->
    <section class="panel" id="demo">
      <div class="container">
        <div class="sectionhead" style="text-align: center; max-width: 820px; margin: 0 auto 1.5rem;">
          <span class="num">{c['demo']['num']}</span>
          <h2>{c['demo']['title']}</h2>
          <p class="video-intro" style="margin: 0.5rem auto 0;">{c['demo']['intro']}</p>
        </div>
        <figure class="video-showcase" id="video1">
          <div class="video-frame">
            <video class="autoplay-when-visible" controls loop muted playsinline preload="metadata" poster="{pfx}media/research/rio-sio/system_demo_poster.jpg" aria-label="{c['demo']['video_title']}">
              <source src="{pfx}media/research/rio-sio/system_demo_preview.mp4" type="video/mp4" />
              Your browser cannot play this video.
            </video>
          </div>
          <figcaption class="video-meta">
            <span class="video-meta-title">{c['demo']['video_title']}</span>
            <span class="video-meta-tag">{c['demo']['video_label']}</span>
          </figcaption>
        </figure>
      </div>
    </section>

    <!-- 01. The Challenge -->
    <section class="panel" id="story">
      <div class="container">
        <div class="sectionhead">
          <span class="num">{c['challenge']['num']}</span>
          <h2>{c['challenge']['title']}</h2>
          <p class="lead">{c['challenge']['lead']}</p>
        </div>
        <div class="cols wide-left">
          <figure class="photo-card">
            <div class="photo-card-media standard-photo">
              <img alt="{c['challenge']['caption_2hi']}" loading="lazy" src="{pfx}media/research/rio-sio/2hi.jpg" />
            </div>
            <figcaption>{c['challenge']['caption_2hi']}</figcaption>
          </figure>
          <div class="story">
            <h3>{c['challenge']['story_title']}</h3>
            <p>{c['challenge']['story_p1']}</p>
            <p>{c['challenge']['story_p2']}</p>
            <div class="metricrow">
              <div class="metric">
                <strong>{c['challenge']['metric_cobot_val']}</strong>
                <span>{c['challenge']['metric_cobot_lbl']}</span>
              </div>
              <div class="metric">
                <strong>{c['challenge']['metric_cam_val']}</strong>
                <span>{c['challenge']['metric_cam_lbl']}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- 02. System Design -->
    <section class="panel" id="optics">
      <div class="container">
        <div class="sectionhead">
          <span class="num">{c['design']['num']}</span>
          <h2>{c['design']['title']}</h2>
          <p>{c['design']['lead']}</p>
        </div>
        <div class="cols">
          <figure class="photo-card">
            <div class="photo-card-media contain-technical" data-lightbox>
              <img alt="{c['design']['caption_concept']}" loading="lazy" src="{pfx}media/research/rio-sio/system_concept.jpg" data-zoomable />
            </div>
            <figcaption>{c['design']['caption_concept']} <span class="zoom-hint">🔍 Zoom</span></figcaption>
          </figure>
          <figure class="photo-card">
            <div class="photo-card-media standard-photo">
              <img alt="{c['design']['caption_sundial']}" loading="lazy" src="{pfx}media/research/rio-sio/5sunimpl.jpg" />
            </div>
            <figcaption>{c['design']['caption_sundial']}</figcaption>
          </figure>
        </div>
        <div class="metricrow" style="margin-top: 1.75rem;">
          <div class="metric">
            <strong>{c['design']['metric_directions_val']}</strong>
            <span>{c['design']['metric_directions_lbl']}</span>
          </div>
          <div class="metric">
            <strong>{c['design']['metric_led_val']}</strong>
            <span>{c['design']['metric_led_lbl']}</span>
          </div>
          <div class="metric">
            <strong>{c['design']['metric_uv_val']}</strong>
            <span>{c['design']['metric_uv_lbl']}</span>
          </div>
        </div>
      </div>
    </section>

    <!-- 03. Optical Design & Calibration -->
    <section class="panel" id="calibration">
      <div class="container">
        <div class="sectionhead">
          <span class="num">{c['optics']['num']}</span>
          <h2>{c['optics']['title']}</h2>
          <p>{c['optics']['lead']}</p>
        </div>
        <div class="cols">
          <figure class="photo-card">
            <div class="photo-card-media contain-technical" data-lightbox>
              <img alt="{c['optics']['caption_6poc']}" loading="lazy" src="{pfx}media/research/rio-sio/6poc.jpg" data-zoomable />
            </div>
            <figcaption>{c['optics']['caption_6poc']} <span class="zoom-hint">🔍 Zoom</span></figcaption>
          </figure>
          <figure class="photo-card">
            <div class="photo-card-media contain-technical" data-lightbox>
              <img alt="{c['optics']['caption_6full']}" loading="lazy" src="{pfx}media/research/rio-sio/6full.jpg" data-zoomable />
            </div>
            <figcaption>{c['optics']['caption_6full']} <span class="zoom-hint">🔍 Zoom</span></figcaption>
          </figure>
        </div>
        <div style="height: 1.5rem;"></div>
        <div class="cols wide-left">
          <figure class="photo-card">
            <div class="photo-card-media standard-photo">
              <img alt="{c['optics']['caption_lab']}" loading="lazy" src="{pfx}media/research/rio-sio/20240603_170901.jpg" />
            </div>
            <figcaption>{c['optics']['caption_lab']}</figcaption>
          </figure>
          <figure class="photo-card">
            <div class="photo-card-media contain-technical" data-lightbox>
              <img alt="{c['optics']['caption_mirror']}" loading="lazy" src="{pfx}media/research/rio-sio/mirror0_375wave1706.jpg" data-zoomable />
            </div>
            <figcaption>{c['optics']['caption_mirror']} <span class="zoom-hint">🔍 Zoom</span></figcaption>
          </figure>
        </div>
        <p class="note" style="margin-top: 1.25rem; color: var(--text-muted); font-size: 0.85rem; font-family: var(--font-mono);">{c['optics']['note']}</p>
      </div>
    </section>

    <!-- 04. Multi-Angle Illumination -->
    <section class="panel" id="illumination">
      <div class="container">
        <div class="sectionhead">
          <span class="num">{c['illumination']['num']}</span>
          <h2>{c['illumination']['title']}</h2>
          <p>{c['illumination']['lead']}</p>
        </div>
        
        <!-- Orderly 3-Column Macro Grid -->
        <div class="macro-grid">
          <figure class="macro-card">
            <div class="macro-img-wrap" data-lightbox>
              <img alt="{c['illumination']['caption_dig']}" loading="lazy" src="{pfx}media/research/rio-sio/8trdig.jpg" data-zoomable />
            </div>
            <figcaption>{c['illumination']['caption_dig']} <span class="zoom-hint">🔍 Zoom</span></figcaption>
          </figure>
          
          <figure class="macro-card">
            <div class="macro-img-wrap" data-lightbox>
              <img alt="{c['illumination']['caption_gp']}" loading="lazy" src="{pfx}media/research/rio-sio/8trgp.jpg" data-zoomable />
            </div>
            <figcaption>{c['illumination']['caption_gp']} <span class="zoom-hint">🔍 Zoom</span></figcaption>
          </figure>
          
          <figure class="macro-card">
            <div class="macro-img-wrap" data-lightbox>
              <img alt="{c['illumination']['caption_scratch']}" loading="lazy" src="{pfx}media/research/rio-sio/8trscratch.jpg" data-zoomable />
            </div>
            <figcaption>{c['illumination']['caption_scratch']} <span class="zoom-hint">🔍 Zoom</span></figcaption>
          </figure>
        </div>

        <div class="callout" style="margin-top: 1.5rem; border-left: 4px solid var(--accent-steel);">
          <h3>{c['illumination']['callout_title']}</h3>
          <p>{c['illumination']['callout_p']}</p>
          <p class="note" style="margin-top: 0.75rem; color: var(--text-muted); font-size: 0.82rem;">{c['illumination']['callout_note']}</p>
        </div>
      </div>
    </section>

    <!-- 05. Mechanical Engineering & Integration -->
    <section class="panel" id="mechanical">
      <div class="container">
        <div class="sectionhead">
          <span class="num">{c['mechanical']['num']}</span>
          <h2>{c['mechanical']['title']}</h2>
          <p>{c['mechanical']['lead']}</p>
        </div>
        <div class="cols">
          <figure class="photo-card">
            <div class="photo-card-media standard-photo">
              <img alt="{c['mechanical']['caption_cad']}" loading="lazy" src="{pfx}media/research/rio-sio/9enclosure.jpg" />
            </div>
            <figcaption>{c['mechanical']['caption_cad']}</figcaption>
          </figure>
          <figure class="photo-card">
            <div class="photo-card-media standard-photo">
              <img alt="{c['mechanical']['caption_enclosure']}" loading="lazy" src="{pfx}media/research/rio-sio/20250914_174152.jpg" />
            </div>
            <figcaption>{c['mechanical']['caption_enclosure']}</figcaption>
          </figure>
        </div>
        <div style="height: 1.5rem;"></div>
        <div class="cols wide-left">
          <figure class="photo-card">
            <div class="photo-card-media standard-photo">
              <img alt="{c['mechanical']['caption_cabinet']}" loading="lazy" src="{pfx}media/research/rio-sio/5cabinet.jpg" />
            </div>
            <figcaption>{c['mechanical']['caption_cabinet']}</figcaption>
          </figure>
          <div class="callout">
            <h3>{c['mechanical']['callout_title']}</h3>
            <p>{c['mechanical']['callout_p']}</p>
            <p class="note" style="margin-top: 0.75rem; color: var(--text-muted); font-size: 0.82rem;">{c['mechanical']['callout_note']}</p>
          </div>
        </div>
      </div>
    </section>

    <!-- 06. Robot Handling & Calibration -->
    <section class="panel" id="robot">
      <div class="container">
        <div class="sectionhead" style="text-align: center; max-width: 820px; margin: 0 auto 1.5rem;">
          <span class="num">{c['robot']['num']}</span>
          <h2>{c['robot']['title']}</h2>
          <p style="margin: 0.5rem auto 0;">{c['robot']['lead']}</p>
        </div>
        <figure class="video-showcase" id="video2">
          <div class="video-frame">
            <video class="autoplay-when-visible" controls loop muted playsinline preload="metadata" poster="{pfx}media/research/rio-sio/robot_calibration_poster.jpg" aria-label="{c['robot']['video_title']}">
              <source src="{pfx}media/research/rio-sio/robot_calibration_preview.mp4" type="video/mp4" />
              Your browser cannot play this video.
            </video>
          </div>
          <figcaption class="video-meta">
            <span class="video-meta-title">{c['robot']['video_title']}</span>
            <span class="video-meta-tag">{c['robot']['video_label']}</span>
          </figcaption>
        </figure>
        <div class="callout" style="max-width: 880px; margin: 1.5rem auto 0; border-left: 4px solid var(--accent-steel);">
          <p style="font-size: 0.95rem; line-height: 1.65; margin: 0;">{c['robot']['after_video']}</p>
        </div>
      </div>
    </section>

    <!-- 07. Prototype in Action -->
    <section class="panel" id="results">
      <div class="container">
        <div class="sectionhead">
          <span class="num">{c['results']['num']}</span>
          <h2>{c['results']['title']}</h2>
          <p>{c['results']['lead']}</p>
        </div>
        <div class="story">
          <h3>{c['results']['story_title']}</h3>
          <p>{c['results']['story_p1']}</p>
          <p>{c['results']['story_p2']}</p>
          <div class="metricrow">
            <div class="metric">
              <strong>{c['results']['metric_usaf_val']}</strong>
              <span>{c['results']['metric_usaf_lbl']}</span>
            </div>
            <div class="metric">
              <strong>{c['results']['metric_res_val']}</strong>
              <span>{c['results']['metric_res_lbl']}</span>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- 08. My Contribution -->
    <section class="panel" id="contribution">
      <div class="container">
        <div class="sectionhead">
          <span class="num">{c['contribution']['num']}</span>
          <h2>{c['contribution']['title']}</h2>
          <p>{c['contribution']['lead']}</p>
        </div>
        <div class="cols">
          <div class="callout" style="border-left: 4px solid var(--accent-steel);">
            <h3>{c['contribution']['work_title']}</h3>
            <ul class="clean-list">
              {"".join([f"<li>{item}</li>" for item in c['contribution']['work_items']])}
            </ul>
          </div>
          <div class="callout">
            <h3>{c['contribution']['collab_title']}</h3>
            <p>{c['contribution']['collab_p1']}</p>
            <p>{c['contribution']['collab_p2']}</p>
          </div>
        </div>
      </div>
    </section>

    <!-- 08b. Process FMEA Case Study -->
    <section class="panel" id="fmea-case-study">
      <div class="container">
        <div class="sectionhead">
          <span class="num">{c['fmea']['num']}</span>
          <h2>{c['fmea']['title']}</h2>
          <p class="lead" style="margin-bottom: 0.85rem;">{c['fmea']['p1']}</p>
          <p style="font-size: 1.05rem; line-height: 1.7; color: var(--text-secondary); margin-bottom: 1.5rem;">{c['fmea']['p2']}</p>
        </div>
        
        <div class="callout" style="max-width: 860px; border-left: 4px solid var(--accent-steel); padding: 1.5rem 1.75rem;">
          <div style="display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 1rem;">
            <div style="display: flex; gap: 0.85rem; flex-wrap: wrap; align-items: center;">
              <a href="{fmea_pdf_url}" target="_blank" rel="noopener noreferrer" class="btn btn-primary btn-sm">
                <span class="btn-icon">📄</span> {c['fmea']['cta_open']}
              </a>
              <a href="{fmea_pdf_url}" download="Rio_sio_FMEA_Case_Study.pdf" class="btn btn-secondary btn-sm">
                <span class="btn-icon">⬇</span> {c['fmea']['cta_download']}
              </a>
            </div>
            <span style="font-family: var(--font-mono); font-size: 0.82rem; color: var(--text-muted); display: inline-flex; align-items: center; gap: 0.4rem;">
              <span style="display: inline-block; width: 6px; height: 6px; border-radius: 50%; background: var(--accent-steel);"></span>
              {c['fmea']['file_detail']}
            </span>
          </div>
        </div>
      </div>
    </section>

    <!-- 09. Research Dissemination -->
    <section class="panel" id="publication">
      <div class="container">
        <div class="sectionhead">
          <span class="num">{c['publication']['num']}</span>
          <h2>{c['publication']['title']}</h2>
          <p>{c['publication']['lead']}</p>
        </div>
        <div class="cols wide-left">
          <figure class="photo-card">
            <div class="photo-card-media standard-photo">
              <img alt="{c['publication']['caption_poster']}" loading="lazy" src="{pfx}media/research/rio-sio/20250506_172924.jpg" />
            </div>
            <figcaption>{c['publication']['caption_poster']}</figcaption>
          </figure>
          <div class="callout" style="display: flex; flex-direction: column; justify-content: space-between;">
            <div>
              <span class="kicker">{c['publication']['kicker']}</span>
              <h3 style="margin-top: 0.5rem;">{c['publication']['paper_title']}</h3>
              <p style="margin-top: 0.5rem; line-height: 1.6;">{c['publication']['paper_sub']}</p>
            </div>
            <div>
              <div style="margin-top: 1.25rem; display: flex; flex-wrap: wrap; gap: 0.75rem;">
                <a class="btn btn-primary btn-sm" href="https://doi.org/10.1117/12.3111698" rel="noopener noreferrer" target="_blank">{c['publication']['cta_paper']}</a>
                <a class="btn btn-secondary btn-sm" href="{pfx}{lang}/projects/cobotic-inspection/">{"Explore Dedicated Publication Page →" if lang == "en" else "Zur Fachpublikations-Seite →"}</a>
              </div>
              <p class="note" style="margin-top: 0.75rem; color: var(--text-muted); font-size: 0.82rem;">{c['publication']['paper_note']}</p>
            </div>
          </div>
        </div>
        
        <div class="paper-explainer" style="margin-top: 3.5rem;">
          <div class="sectionhead" style="text-align: center; max-width: 820px; margin: 0 auto 1.5rem;">
            <span class="num">{c['publication']['explainer_num']}</span>
            <h3>{c['publication']['explainer_title']}</h3>
            <p style="margin: 0.5rem auto 0;">{c['publication']['explainer_sub']}</p>
          </div>
          <figure class="video-showcase" id="micro-video">
            <div class="video-frame">
              <video class="autoplay-when-visible" controls muted playsinline preload="metadata" poster="{pfx}media/research/rio-sio/micro_detective_poster.jpg" aria-label="{c['publication']['video_title']}">
                <source src="{pfx}media/research/rio-sio/The_Micro-Detective.mp4" type="video/mp4" />
                Your browser cannot play this video.
              </video>
            </div>
            <figcaption class="video-meta">
              <span class="video-meta-title">{c['publication']['video_title']}</span>
              <span class="video-meta-tag">{c['publication']['video_label']}</span>
            </figcaption>
          </figure>
          <div class="supporting-copy" style="max-width: 880px; margin: 1rem auto 0; text-align: center;">
            <p style="color: var(--text-secondary); font-size: 0.92rem; line-height: 1.6;">{c['publication']['explainer_copy']}</p>
          </div>
        </div>
      </div>
    </section>

    <!-- 10. Technical Documentation -->
    <section class="panel" id="documents">
      <div class="container">
        <div class="sectionhead">
          <span class="num">{c['documentation']['num']}</span>
          <h2>{c['documentation']['title']}</h2>
          <p>{c['documentation']['lead']}</p>
        </div>
        <div class="cols">
          <div class="pdfcard">
            <div class="ico">▣</div>
            <div>
              <strong>{c['documentation']['thesis_title']}</strong>
              <span>{c['documentation']['thesis_sub']}</span>
              <div style="margin-top: 0.85rem;">
                <span class="btn btn-outline btn-sm btn-disabled" style="cursor: not-allowed; opacity: 0.8;">
                  {c['documentation']['thesis_cta']}
                </span>
                <p class="note" style="margin-top: 0.5rem; color: var(--text-muted); font-size: 0.82rem;">{c['documentation']['thesis_note']}</p>
              </div>
            </div>
          </div>
          <div class="pdfcard">
            <div class="ico">↗</div>
            <div>
              <strong>{c['documentation']['paper_title']}</strong>
              <span>{c['documentation']['paper_sub']}</span>
              <div style="margin-top: 0.85rem;">
                <a href="https://doi.org/10.1117/12.3111698" rel="noopener noreferrer" target="_blank" class="btn btn-secondary btn-sm">
                  {c['documentation']['paper_cta']}
                </a>
              </div>
            </div>
          </div>
        </div>
        <div style="height: 1.75rem;"></div>
        <div class="callout" style="border-left: 4px solid var(--accent-steel);">
          <strong style="font-size: 1.05rem; display: block; color: var(--text-primary);">{c['documentation']['author_title']}</strong>
          <p style="margin-top: 0.5rem;">{c['documentation']['author_p']}</p>
        </div>
      </div>
    </section>
    """

    return render_html_shell(
        title=f"{p_title} | {site['site_name']}",
        description=p_oneliner,
        lang=lang,
        content=content,
        site=site,
        trans=trans,
        current_page=f"project-{project['id']}",
        depth=3
    )


def generate_ufo_detail(site, trans, project, lang):
    """Generates the dedicated Universal File Organizer project page with release details, walkthrough, and code inspection."""
    pfx = get_base_prefix(3)
    p_content = project["content"][lang]
    p_tmpl = trans["project_template"]
    p_title = project["title"][lang]
    p_oneliner = project["one_liner"][lang]
    p_status = project["status"][lang]
    
    # Specs rows
    specs_rows = []
    for spec in p_content["specs"]:
        specs_rows.append(f"""
        <tr>
          <td class="spec-key">{spec['key']}</td>
          <td class="spec-val">{spec['value']}</td>
        </tr>
        """)
    specs_table_html = "".join(specs_rows)

    # Localized text blocks
    if lang == "de":
        kicker_text = "PORTABLES WINDOWS-TOOL · VERÖFFENTLICHT V1.0.0"
        hero_title = "Universal File Organizer"
        hero_lead = "Ein portables Windows-Dienstprogramm zur automatischen Sortierung überfüllter Downloads-Ordner. Ordner auswählen, geplante Verschiebungen in der Konsole prüfen und mit <strong>Y</strong> bestätigen. Die Anwendung läuft lokal auf dem PC und erfordert keine Python-Installation."
        how_it_works_title = "Funktionsweise"
        how_it_works_p = "Das Programm scannt die erste Ebene des ausgewählten Ordners und sortiert Dateien anhand ihrer Dateiendung in Kategorien wie Photos, Documents und PDFs. Es zeigt die geplanten Zielpfade sowie die Anzahl der Dateien und Ordner an. Auch gewöhnliche Verzeichnisse können als Ganzes verschoben werden. Beginnen Sie mit einem Testordner, bevor Sie das Tool auf Ihren Downloads-Ordner anwenden."
        download_btn_text = "⬇ Download für Windows (64-Bit)"
        view_source_text = "🐙 Quellcode auf GitHub ansehen"
        release_panel_title = "Windows-Release & Dateiverifikation"
        release_note = "<strong>Hinweis zu Windows SmartScreen:</strong> Da diese portable EXE direkt aus Python via PyInstaller kompiliert wurde und für ein unabhängiges Entwicklerprojekt noch kein kommerzielles Signaturzertifikat hinterlegt ist (Authenticode NotSigned), zeigt Windows beim ersten Start möglicherweise einen Sicherheitshinweis an. Sie können die SHA-256-Prüfsumme mit der offiziellen Datei <code>SHA256SUMS.txt</code> abgleichen, den vollständigen Quellcode auf GitHub einsehen, die Datei lokal mit Ihrem Virenscanner prüfen und 'Trotzdem ausführen' wählen."
        walkthrough_title = "Schritt-für-Schritt-Ablauf & Originale Windows-Aufnahmen"
        step1_title = "Download & Ablageort"
        step1_desc = "Laden Sie die <code>UniversalFileOrganizer.exe</code> (v1.0.0) herunter. Wenn der Browser die Datei im Downloads-Ordner speichert, verschieben Sie die EXE auf den Desktop oder in ein separates Tool-Verzeichnis außerhalb des zu organisierenden Zielordners."
        step2_title = "Ordner auswählen im nativen Dialog"
        step2_desc = "Starten Sie die EXE per Doppelklick. Im Dialogfeld <strong>Choose a folder to organize</strong> wählen Sie den gewünschten Ordner (z. B. <code>C:\\\\SampleFolder</code>) aus und klicken auf die Schaltfläche <strong>Select Folder</strong>."
        step3_title = "Konsolenvorschau & Prüfbericht"
        step3_desc = "Das Terminalfenster listet den gewählten Pfad, die Gesamtanzahl der Dateien und Ordner, die Zielkategorien, geplante Duplikatsanpassungen sowie übersprungene Dateien auf. Unvollständige Downloads (wie <code>.part</code>) werden sicher übersprungen."
        step4_title = "Bestätigung mit 'Y' oder Abbruch mit 'N'"
        step4_desc = "An der Eingabeaufforderung <code>Do you want to organize this folder? [Y] Yes / [N] No:</code> tippen Sie <strong>Y</strong> und drücken <strong>Enter</strong>, um die Dateien zu verschieben. Tippen Sie <strong>N</strong> für einen sofortigen Abbruch ohne jegliche Dateiänderungen."
        step5_title = "Ergebnisbericht & File Explorer"
        step5_desc = "Nach Ausführung meldet das Tool jede einzelne Verschiebung und eventuelle Betriebssystemfehler, gefolgt von <code>Press Enter to close this window...</code>. Im Windows Explorer sehen Sie die sauber strukturierten Kategorieordner."
        cat_title = "Acht Zielkategorien & Sortierregeln"
        rules_title = "Sicherheitsarchitektur & Dateiregeln"
        code_title = "Python-Quellcode einsehen"
        code_sub = "Kernfunktionen: Nicht-rekursiver Scan, Dateierkennung und interaktive Bestätigung (file_organizer.py)"
        build_title = "Aus dem Quellcode ausführen & Selbst kompilieren"
        enlarge_text = "🔍 Klicken zum Vergrößern"
    else:
        kicker_text = "PORTABLE WINDOWS UTILITY · RELEASED V1.0.0"
        hero_title = "Universal File Organizer"
        hero_lead = "A portable Windows utility I built to sort a cluttered Downloads folder. Pick a folder, review the proposed moves, and type <strong>Y</strong> to apply them. The app runs on your computer and requires no Python installation."
        how_it_works_title = "How It Works"
        how_it_works_p = "The organizer scans the first level of the selected folder and sorts files by extension into categories such as Photos, Documents and PDFs. It shows proposed destinations and the number of files and folders it plans to move. Ordinary folders can also be moved as whole folders. Start with a sample folder, then try it on Downloads."
        download_btn_text = "⬇ Download for Windows (64-bit)"
        view_source_text = "🐙 View Source on GitHub"
        release_panel_title = "Windows Release & File Verification"
        release_note = "<strong>Note on Windows SmartScreen:</strong> Because this portable executable was packaged directly from Python using PyInstaller and is unsigned (Authenticode NotSigned), Windows Defender or SmartScreen may display an unrecognized publisher prompt on first launch. You can verify the published SHA-256 hash against <code>SHA256SUMS.txt</code>, inspect the entire Python source code on GitHub, scan the executable with your local antivirus software, and select <strong>More info → Run anyway</strong> if you trust the file."
        walkthrough_title = "Step-by-Step Visitor Walkthrough & Real Windows Captures"
        step1_title = "Download & Executable Placement"
        step1_desc = "Click <strong>Download for Windows (64-bit)</strong> to download <code>UniversalFileOrganizer.exe</code> from GitHub Releases. If your browser saves it to Downloads, move the executable to your Desktop or a dedicated tools folder outside the folder you intend to organize."
        step2_title = "Choose Folder in Native Dialog"
        step2_desc = "Double-click <code>UniversalFileOrganizer.exe</code> in File Explorer. In the native <strong>Choose a folder to organize</strong> dialog, select your sample folder and click <strong>Select Folder</strong> (the exact button label on this Windows build)."
        step3_title = "Review the Console Preview"
        step3_desc = "The console displays the selected folder path, file and folder counts, per-category breakdown, planned source and destination paths, duplicate adjustments, and skipped items. Temporary incomplete downloads (such as <code>.part</code>) are safely skipped."
        step4_title = "Confirm with 'Y' or Cancel with 'N'"
        step4_desc = "At the prompt <code>Do you want to organize this folder? [Y] Yes / [N] No:</code>, type capital <strong>Y</strong> and press <strong>Enter</strong> to move the listed items. Type <strong>N</strong> and press <strong>Enter</strong> to cancel immediately with zero file modifications."
        step5_title = "Review Results in File Explorer"
        step5_desc = "The console prints each individual move and any filesystem errors, followed by <code>Press Enter to close this window...</code>. Open the sample folder in File Explorer to verify the organized category directories."
        cat_title = "Eight Target Categories & Extension Rules"
        rules_title = "Safety Architecture & Integrity Rules"
        code_title = "Inspect the Python Code"
        code_sub = "Core implementation: Non-recursive scan, extension matching, and interactive confirmation (file_organizer.py)"
        build_title = "Running from Source & Compiling"
        enlarge_text = "🔍 Click to enlarge"

    content = f"""
    <!-- Back Navigation -->
    <div class="container" style="padding-top: 1.5rem; padding-bottom: 0.5rem;">
      <a href="{pfx}{lang}/projects/" class="back-link">{p_tmpl['back_to_projects']}</a>
    </div>

    <!-- Project Header Hero -->
    <header class="page-header" style="padding-top: 1rem; padding-bottom: 2rem;">
      <div class="container">
        <div style="display: flex; gap: 0.75rem; flex-wrap: wrap; margin-bottom: 0.75rem;">
          <span class="hero-pill" style="margin-bottom:0;">{project['category_label'][lang]}</span>
          <span class="project-status-badge">{p_status}</span>
        </div>
        <span class="page-badge" style="margin-bottom: 0.5rem;">{kicker_text}</span>
        <h1 class="page-title" style="margin-bottom: 1rem;">{hero_title}</h1>
        <p class="page-lead" style="max-width: 820px; margin-bottom: 1.5rem;">{hero_lead}</p>
        
        <!-- Primary Action Buttons -->
        <div style="display: flex; gap: 1rem; flex-wrap: wrap; align-items: center; margin-bottom: 2rem;">
          <a href="https://github.com/Kunal-Bhai-Patel/Universal-File-Organizer/releases/download/v1.0.0/UniversalFileOrganizer.exe" 
             class="btn btn-primary" style="font-weight: 600; padding: 0.75rem 1.5rem;">
            {download_btn_text}
          </a>
          <a href="https://github.com/Kunal-Bhai-Patel/Universal-File-Organizer" 
             target="_blank" rel="noopener noreferrer" class="btn btn-secondary" style="padding: 0.75rem 1.25rem;">
            {view_source_text} ↗
          </a>
          <a href="https://github.com/Kunal-Bhai-Patel/Universal-File-Organizer/releases/tag/v1.0.0" 
             target="_blank" rel="noopener noreferrer" class="btn btn-outline btn-sm">
            Release Notes (v1.0.0) ↗
          </a>
        </div>

        <!-- Hero Graphic -->
        <figure class="ufo-screenshot-frame" style="max-width: 100%; margin-top: 1rem;">
          <a href="{pfx}media/projects/universal-file-organizer/ufo_hero.png" target="_blank" rel="noopener noreferrer" title="{enlarge_text}">
            <img src="{pfx}media/projects/universal-file-organizer/ufo_hero.png" alt="Universal File Organizer Cover Overview" loading="eager" width="1200" height="675" />
          </a>
          <div class="ufo-screenshot-caption">
            <span>Universal File Organizer v1.0.0 · Portable Windows Utility</span>
            <span style="font-family: var(--font-mono); font-size: 0.75rem;">{enlarge_text}</span>
          </div>
        </figure>
      </div>
    </header>

    <!-- Main Content Layout -->
    <section class="section" style="padding-top: 1rem;">
      <div class="container">
        <div class="detail-layout">
          <!-- Main Narrative Column -->
          <div class="detail-main">
            
            <!-- Compact Release Details Panel -->
            <div class="ufo-release-card">
              <h3 style="font-size: 1.25rem; margin-bottom: 0.5rem; color: var(--text-primary); display: flex; align-items: center; gap: 0.5rem;">
                📦 {release_panel_title}
              </h3>
              <p style="font-size: 0.92rem; color: var(--text-secondary); line-height: 1.6; margin-bottom: 1rem;">
                Standalone single-file console executable compiled with PyInstaller from verified standard-library Python source code.
              </p>

              <div class="ufo-release-grid">
                <div class="ufo-release-item">
                  <span class="ufo-release-label">Release Version</span>
                  <span class="ufo-release-value">v1.0.0 (October 2026)</span>
                </div>
                <div class="ufo-release-item">
                  <span class="ufo-release-label">Target Platform</span>
                  <span class="ufo-release-value">Windows 10 / 11 (64-bit)</span>
                </div>
                <div class="ufo-release-item">
                  <span class="ufo-release-label">Binary Size</span>
                  <span class="ufo-release-value">11,097,084 bytes (~10.6 MB)</span>
                </div>
                <div class="ufo-release-item">
                  <span class="ufo-release-label">Signing Status</span>
                  <span class="ufo-release-value" style="color: var(--accent-steel);">NotSigned (Developer build)</span>
                </div>
              </div>

              <div style="background: rgba(0,0,0,0.2); border: 1px solid var(--border-subtle); border-radius: var(--radius-sm); padding: 0.85rem 1rem; margin-top: 0.75rem; font-family: var(--font-mono); font-size: 0.82rem;">
                <span style="color: var(--text-muted); display: block; margin-bottom: 0.25rem;">SHA-256 Checksum:</span>
                <span style="color: #6ee7b7; word-break: break-all; font-weight: 600;">888a3c5b639558bcf668f16c2a5a61658962fd0208131dc5ac44e1ca76cea2ad</span>
              </div>

              <div style="margin-top: 1rem; display: flex; gap: 0.75rem; flex-wrap: wrap;">
                <a href="https://github.com/Kunal-Bhai-Patel/Universal-File-Organizer/releases/download/v1.0.0/SHA256SUMS.txt" target="_blank" rel="noopener noreferrer" class="btn btn-secondary btn-sm">
                  📋 SHA256SUMS.txt ↗
                </a>
                <a href="https://github.com/Kunal-Bhai-Patel/Universal-File-Organizer/releases/tag/v1.0.0" target="_blank" rel="noopener noreferrer" class="btn btn-secondary btn-sm">
                  🏷️ GitHub Release v1.0.0 ↗
                </a>
              </div>

              <p style="font-size: 0.84rem; color: var(--text-secondary); line-height: 1.6; margin-top: 1.25rem; border-top: 1px solid var(--border-subtle); padding-top: 0.85rem;">
                {release_note}
              </p>
            </div>

            <!-- 01. How It Works -->
            <div style="margin-bottom: 3rem;">
              <h2 class="detail-section-title">
                <span style="color:var(--accent-steel);">01.</span> {how_it_works_title}
              </h2>
              <p style="font-size: 1.05rem; line-height: 1.75; color: var(--text-secondary); margin-bottom: 1.25rem;">
                {how_it_works_p}
              </p>
            </div>

            <!-- 02. Visitor Walkthrough & Real Captures -->
            <div style="margin-bottom: 3rem;">
              <h2 class="detail-section-title">
                <span style="color:var(--accent-steel);">02.</span> {walkthrough_title}
              </h2>

              <!-- Step 1 Card -->
              <div class="ufo-step-card">
                <div class="ufo-step-header">
                  <span class="ufo-step-badge">STEP 1</span>
                  <h3 class="ufo-step-title">{step1_title}</h3>
                </div>
                <p style="color: var(--text-secondary); line-height: 1.65;">{step1_desc}</p>
              </div>

              <!-- Step 2 Card -->
              <div class="ufo-step-card">
                <div class="ufo-step-header">
                  <span class="ufo-step-badge">STEP 2</span>
                  <h3 class="ufo-step-title">{step2_title}</h3>
                </div>
                <p style="color: var(--text-secondary); line-height: 1.65;">{step2_desc}</p>
                <figure class="ufo-screenshot-frame">
                  <a href="{pfx}media/projects/universal-file-organizer/ufo_folder_picker.png" target="_blank" rel="noopener noreferrer" title="{enlarge_text}">
                    <img src="{pfx}media/projects/universal-file-organizer/ufo_folder_picker.png" alt="Native Windows Folder Picker Dialog showing Select Folder button" loading="lazy" width="880" height="500" />
                  </a>
                  <div class="ufo-screenshot-caption">
                    <span>Windows 11 Folder Picker · Dialog title "Choose a folder to organize" with active "Select Folder" button</span>
                    <span style="font-family: var(--font-mono); font-size: 0.75rem;">{enlarge_text}</span>
                  </div>
                </figure>
              </div>

              <!-- Step 3 Card -->
              <div class="ufo-step-card">
                <div class="ufo-step-header">
                  <span class="ufo-step-badge">STEP 3</span>
                  <h3 class="ufo-step-title">{step3_title}</h3>
                </div>
                <p style="color: var(--text-secondary); line-height: 1.65;">{step3_desc}</p>
                <figure class="ufo-screenshot-frame">
                  <a href="{pfx}media/projects/universal-file-organizer/ufo_console_preview.png" target="_blank" rel="noopener noreferrer" title="{enlarge_text}">
                    <img src="{pfx}media/projects/universal-file-organizer/ufo_console_preview.png" alt="Console preview showing counts, destinations, and confirmation prompt" loading="lazy" width="920" height="660" />
                  </a>
                  <div class="ufo-screenshot-caption">
                    <span>Console Preview · Real terminal output with counts (5 files, 1 folder), 8 categories, and [Y]/[N] prompt</span>
                    <span style="font-family: var(--font-mono); font-size: 0.75rem;">{enlarge_text}</span>
                  </div>
                </figure>
              </div>

              <!-- Step 4 Card -->
              <div class="ufo-step-card">
                <div class="ufo-step-header">
                  <span class="ufo-step-badge">STEP 4</span>
                  <h3 class="ufo-step-title">{step4_title}</h3>
                </div>
                <p style="color: var(--text-secondary); line-height: 1.65;">{step4_desc}</p>
              </div>

              <!-- Step 5 Card -->
              <div class="ufo-step-card">
                <div class="ufo-step-header">
                  <span class="ufo-step-badge">STEP 5</span>
                  <h3 class="ufo-step-title">{step5_title}</h3>
                </div>
                <p style="color: var(--text-secondary); line-height: 1.65;">{step5_desc}</p>
                <figure class="ufo-screenshot-frame">
                  <a href="{pfx}media/projects/universal-file-organizer/ufo_file_explorer.png" target="_blank" rel="noopener noreferrer" title="{enlarge_text}">
                    <img src="{pfx}media/projects/universal-file-organizer/ufo_file_explorer.png" alt="Resulting organized category directories in Windows File Explorer" loading="lazy" width="880" height="500" />
                  </a>
                  <div class="ufo-screenshot-caption">
                    <span>File Explorer Result · Categorized subfolders created upon confirmation; unfinished.part preserved at root</span>
                    <span style="font-family: var(--font-mono); font-size: 0.75rem;">{enlarge_text}</span>
                  </div>
                </figure>
              </div>
            </div>

            <!-- 03. Categories & Rules -->
            <div style="margin-bottom: 3rem;">
              <h2 class="detail-section-title">
                <span style="color:var(--accent-steel);">03.</span> {cat_title}
              </h2>
              <table class="specs-table" style="margin-bottom: 1.5rem;">
                <thead>
                  <tr style="border-bottom: 2px solid var(--border-medium); text-align: left;">
                    <th style="padding: 0.75rem; color: var(--text-primary); font-size: 0.9rem;">Category</th>
                    <th style="padding: 0.75rem; color: var(--text-primary); font-size: 0.9rem;">Recognized Extensions</th>
                    <th style="padding: 0.75rem; color: var(--text-primary); font-size: 0.9rem;">Behavior</th>
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <td class="spec-key">📁 Photos</td>
                    <td class="spec-val">.jpg, .jpeg, .png, .gif, .bmp, .webp, .heic, .tiff, .svg</td>
                    <td class="spec-val">Raster & vector graphics</td>
                  </tr>
                  <tr>
                    <td class="spec-key">📁 Videos</td>
                    <td class="spec-val">.mp4, .mkv, .avi, .mov, .wmv, .flv, .webm, .m4v</td>
                    <td class="spec-val">Video formats</td>
                  </tr>
                  <tr>
                    <td class="spec-key">📁 Audios</td>
                    <td class="spec-val">.mp3, .wav, .flac, .aac, .ogg, .m4a, .wma, .opus</td>
                    <td class="spec-val">Audio tracks</td>
                  </tr>
                  <tr>
                    <td class="spec-key">📁 Documents</td>
                    <td class="spec-val">.txt, .doc, .docx, .rtf, .odt, .ods, .odp, .odg, .odf, .odb, .csv, .xls, .xlsx, .ppt, .pptx</td>
                    <td class="spec-val">Office & LibreOffice OpenDocument</td>
                  </tr>
                  <tr>
                    <td class="spec-key">📁 PDFs</td>
                    <td class="spec-val">.pdf</td>
                    <td class="spec-val">PDF documents</td>
                  </tr>
                  <tr>
                    <td class="spec-key">📁 Zips</td>
                    <td class="spec-val">.zip, .rar, .7z, .tar, .gz, .bz2, .xz, .tgz</td>
                    <td class="spec-val">Compressed archives (moved intact)</td>
                  </tr>
                  <tr>
                    <td class="spec-key">📁 Folders</td>
                    <td class="spec-val">Existing ordinary subdirectories</td>
                    <td class="spec-val">Moved intact with all contents</td>
                  </tr>
                  <tr>
                    <td class="spec-key">📁 UnCategorised</td>
                    <td class="spec-val">Unknown extensions & extensionless files</td>
                    <td class="spec-val">Safely isolated by name only</td>
                  </tr>
                </tbody>
              </table>

              <h4 style="font-size: 1.1rem; color: var(--text-primary); margin-top: 1.5rem; margin-bottom: 0.75rem;">
                🛡️ {rules_title}
              </h4>
              <ul class="contribution-list">
                <li><strong>Non-Recursive Scan:</strong> Scans solely the top level of the selected folder (<code>Path.iterdir()</code>). It never enters nested folders or unzips archives.</li>
                <li><strong>Path & Extension Matching:</strong> Files are never executed, opened, or parsed for binary data. Sorting relies solely on <code>path.suffix.casefold()</code>.</li>
                <li><strong>Automatic Exclusions:</strong> Symbolic links, Windows junctions, protected category directories, and incomplete downloads (<code>.crdownload</code>, <code>.part</code>, <code>.tmp</code>) are automatically skipped.</li>
                <li><strong>Self-Skip Logic:</strong> In Python source mode, the running script is skipped automatically. The compiled EXE is not covered by this check and belongs outside the target folder.</li>
                <li><strong>Duplicate Protection:</strong> If a destination file already exists, it is renamed with a numbered suffix (e.g. <code>photo (1).jpg</code>) and checked again immediately before moving.</li>
                <li><strong>Atomic Confirmation vs. Individual Moves:</strong> The preview creates zero folders. Once confirmed, moves happen individually using <code>shutil.move()</code>; errors on a single locked item do not rewind earlier successful moves.</li>
                <li><strong>Ordinary Directory Prerequisite:</strong> Destination logic requires ordinary folders. The utility should not be used on target paths containing junction-redirected category folders.</li>
              </ul>
            </div>

            <!-- 04. Inspect the Python Code -->
            <div style="margin-bottom: 3rem;">
              <h2 class="detail-section-title">
                <span style="color:var(--accent-steel);">04.</span> {code_title}
              </h2>
              <p style="color: var(--text-secondary); line-height: 1.6; margin-bottom: 1rem;">
                {code_sub}
              </p>

              <pre class="ufo-code-container"><code><span style="color:#7ee787;">def</span> <span style="color:#d2a8ff;">scan_folder</span>(target: Path) -&gt; ScanResult:
    <span style="color:#8b949e;"># Scan only immediate children and create a preview plan</span>
    plans, skipped, unknown_files = [], [], []
    script_path = Path(__file__).resolve()

    <span style="color:#ff7b72;">for</span> item <span style="color:#ff7b72;">in</span> target.iterdir():
        <span style="color:#ff7b72;">if</span> is_link_or_junction(item):
            skipped.append((item, <span style="color:#a5d6ff;">"symbolic link or junction"</span>))
            <span style="color:#ff7b72;">continue</span>
        <span style="color:#ff7b72;">if</span> item.resolve() == script_path:
            skipped.append((item, <span style="color:#a5d6ff;">"the running Python script"</span>))
            <span style="color:#ff7b72;">continue</span>
        <span style="color:#ff7b72;">if</span> item.is_dir():
            <span style="color:#ff7b72;">if</span> is_category_folder(item):
                skipped.append((item, <span style="color:#a5d6ff;">"protected category folder"</span>))
            <span style="color:#ff7b72;">else</span>:
                dest = available_destination(existing_category_folder(target, FOLDER_CATEGORY) / item.name, reserved)
                plans.append(MovePlan(item, FOLDER_CATEGORY, dest))
            <span style="color:#ff7b72;">continue</span>
        <span style="color:#ff7b72;">if</span> item.suffix.casefold() <span style="color:#ff7b72;">in</span> TEMPORARY_EXTENSIONS:
            skipped.append((item, <span style="color:#a5d6ff;">"temporary or incomplete download"</span>))
            <span style="color:#ff7b72;">continue</span>

        category = category_for_file(item) <span style="color:#ff7b72;">or</span> UNCATEGORISED_CATEGORY
        dest = available_destination(existing_category_folder(target, category) / item.name, reserved)
        plans.append(MovePlan(item, category, dest))

    <span style="color:#ff7b72;">return</span> ScanResult(plans, skipped, unknown_files)

<span style="color:#7ee787;">def</span> <span style="color:#d2a8ff;">main</span>() -&gt; <span style="color:#79c0ff;">None</span>:
    target = choose_target_folder()
    <span style="color:#ff7b72;">if</span> target <span style="color:#ff7b72;">is</span> <span style="color:#79c0ff;">None</span>: <span style="color:#ff7b72;">return</span>
    result = scan_folder(target)
    print_preview(target, result)
    <span style="color:#ff7b72;">if</span> <span style="color:#ff7b72;">not</span> result.plans: <span style="color:#ff7b72;">return</span>

    answer = input(<span style="color:#a5d6ff;">"\nDo you want to organize this folder? [Y] Yes / [N] No: "</span>)
    <span style="color:#ff7b72;">if</span> answer.strip().casefold() != <span style="color:#a5d6ff;">"y"</span>:
        print(<span style="color:#a5d6ff;">"No changes were made."</span>)
        <span style="color:#ff7b72;">return</span>

    apply_plans(target, result.plans)
    print(<span style="color:#a5d6ff;">"\nFinished."</span>)</code></pre>

              <div style="margin-top: 1rem;">
                <a href="https://github.com/Kunal-Bhai-Patel/Universal-File-Organizer/blob/main/file_organizer.py" target="_blank" rel="noopener noreferrer" class="btn btn-secondary btn-sm">
                  Inspect Full file_organizer.py on GitHub ↗
                </a>
              </div>
            </div>

            <!-- 05. Running from Source & Building -->
            <div style="margin-bottom: 2rem;">
              <h2 class="detail-section-title">
                <span style="color:var(--accent-steel);">05.</span> {build_title}
              </h2>
              <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 1rem; margin-top: 1rem;">
                <div style="background: var(--bg-surface); border: 1px solid var(--border-subtle); border-radius: var(--radius-sm); padding: 1.25rem;">
                  <strong style="color: var(--text-primary); display: block; margin-bottom: 0.5rem;">Run with Python</strong>
                  <pre style="background:#0d1117; color:#7ee787; padding:0.65rem 0.85rem; border-radius:var(--radius-sm); font-family:var(--font-mono); font-size:0.85rem; margin:0.5rem 0;">py file_organizer.py</pre>
                  <span style="font-size: 0.82rem; color: var(--text-secondary);">Runs directly using standard library only.</span>
                </div>
                <div style="background: var(--bg-surface); border: 1px solid var(--border-subtle); border-radius: var(--radius-sm); padding: 1.25rem;">
                  <strong style="color: var(--text-primary); display: block; margin-bottom: 0.5rem;">Run Unit Tests</strong>
                  <pre style="background:#0d1117; color:#7ee787; padding:0.65rem 0.85rem; border-radius:var(--radius-sm); font-family:var(--font-mono); font-size:0.85rem; margin:0.5rem 0;">py -m unittest -v</pre>
                  <span style="font-size: 0.82rem; color: var(--text-secondary);">Executes 13 unit tests in isolated temporary folders.</span>
                </div>
                <div style="background: var(--bg-surface); border: 1px solid var(--border-subtle); border-radius: var(--radius-sm); padding: 1.25rem;">
                  <strong style="color: var(--text-primary); display: block; margin-bottom: 0.5rem;">Build Executable</strong>
                  <pre style="background:#0d1117; color:#7ee787; padding:0.65rem 0.85rem; border-radius:var(--radius-sm); font-family:var(--font-mono); font-size:0.85rem; margin:0.5rem 0;">.\\build_exe.ps1</pre>
                  <span style="font-size: 0.82rem; color: var(--text-secondary);">Bundles Python 3.13 &amp; tkinter via PyInstaller into dist/UniversalFileOrganizer.exe.</span>
                </div>
              </div>
            </div>

          </div>

          <!-- Sidebar Column -->
          <aside class="detail-sidebar">
            <!-- Specifications Table -->
            <div class="sidebar-box">
              <h3 class="sidebar-box-title">{p_tmpl['specs_label']}</h3>
              <table class="specs-table">
                <tbody>
                  {specs_table_html}
                </tbody>
              </table>
            </div>

            <!-- Direct Download & Release Box -->
            <div class="sidebar-box" style="border-left: 3px solid var(--accent-steel);">
              <h3 class="sidebar-box-title">Download & Source</h3>
              <p style="font-size: 0.85rem; color: var(--text-secondary); line-height: 1.6; margin-bottom: 1rem;">
                Download the verified standalone executable for Windows (64-bit) or inspect the Python source repository on GitHub.
              </p>
              <a href="https://github.com/Kunal-Bhai-Patel/Universal-File-Organizer/releases/download/v1.0.0/UniversalFileOrganizer.exe" 
                 class="btn btn-primary btn-sm" style="width: 100%; margin-bottom: 0.65rem;">
                ⬇ Download v1.0.0 EXE
              </a>
              <a href="https://github.com/Kunal-Bhai-Patel/Universal-File-Organizer" 
                 target="_blank" rel="noopener noreferrer" class="btn btn-secondary btn-sm" style="width: 100%; margin-bottom: 0.65rem;">
                🐙 GitHub Repository ↗
              </a>
              <a href="https://github.com/Kunal-Bhai-Patel/Universal-File-Organizer/releases/tag/v1.0.0" 
                 target="_blank" rel="noopener noreferrer" class="btn btn-secondary btn-sm" style="width: 100%;">
                🏷️ Release Notes (v1.0.0) ↗
              </a>
            </div>

            <!-- Classification & Meta -->
            <div class="sidebar-box">
              <h3 class="sidebar-box-title">{p_tmpl['classification_title']}</h3>
              <div style="font-size: 0.88rem; color: var(--text-secondary); display: flex; flex-direction: column; gap: 0.5rem;">
                <div><strong>{p_tmpl['category_label']}</strong> {project['category_label'][lang]}</div>
                <div><strong>{p_tmpl['organization_label']}</strong> {project['organization']}</div>
                <div><strong>{p_tmpl['timeline_label']}</strong> {project['period']}</div>
                <div><strong>Author:</strong> Kunal Bhai Patel</div>
              </div>
            </div>

            <!-- Contact Box -->
            <div class="sidebar-box">
              <h3 class="sidebar-box-title">{"Feedback & Inquiries" if lang == "en" else "Rückfragen & Kontakt"}</h3>
              <p style="font-size: 0.88rem; color: var(--text-secondary); margin-bottom: 1rem; line-height: 1.6;">
                {"Interested in code customization, automation workflows, or collaboration?" if lang == "en" else "Interesse an Anpassungen, Automatisierungsskripten oder technischem Austausch?"}
              </p>
              <a href="{pfx}{lang}/contact/" class="btn btn-secondary btn-sm" style="width: 100%;">
                {trans['nav']['contact']} →
              </a>
            </div>
          </aside>
        </div>
      </div>
    </section>
    """

    return render_html_shell(
        title=f"{p_title} | {site['site_name']}",
        description=p_oneliner,
        lang=lang,
        content=content,
        site=site,
        trans=trans,
        current_page=f"project-{project['id']}",
        depth=3
    )

def generate_man_energy_detail(site, trans, project, lang):
    """Generates the dedicated MAN Energy Solutions industrial experience detail page with 3 images, 7 in-depth points, and bilingual manual coverage."""
    pfx = get_base_prefix(3)
    m = trans["man_energy_case_study"]
    ov = m["overview"]
    p_tmpl = trans["project_template"]
    p_title = project["title"][lang]
    p_oneliner = project["one_liner"][lang]
    
    # Specs rows
    specs_rows = []
    for spec in project["content"][lang]["specs"]:
        specs_rows.append(f"""
        <tr>
          <td class="spec-key">{spec['key']}</td>
          <td class="spec-val">{spec['value']}</td>
        </tr>
        """)
    specs_table_html = "".join(specs_rows)

    # 7 Core Points HTML
    points_html = []
    for pt in m["points"]:
        points_html.append(f"""
        <div class="ufo-step-card">
          <div class="ufo-step-header">
            <span class="ufo-step-badge">{pt['num']}</span>
            <h3 class="ufo-step-title">{pt['title']}</h3>
          </div>
          <p style="color: var(--text-secondary); line-height: 1.72; margin: 0; font-size: 0.96rem;">
            {pt['text']}
          </p>
        </div>
        """)
    points_str = "\n".join(points_html)

    # 3 Illustrative Images HTML
    images_html = []
    for img in m["images"]:
        images_html.append(f"""
        <figure class="photo-card" style="margin-bottom: 2rem;">
          <div class="photo-card-media contain-technical" data-lightbox>
            <img src="{pfx}{img['src']}" alt="{img['alt']}" loading="lazy" data-zoomable />
          </div>
          <figcaption style="padding: 0.85rem 1rem; background: var(--bg-surface); border-top: 1px solid var(--border-subtle); display: flex; flex-direction: column; gap: 0.35rem;">
            <strong style="color: var(--text-primary); font-size: 0.92rem;">{img['title']}</strong>
            <span style="color: var(--text-secondary); font-size: 0.84rem; line-height: 1.45;">{img['caption']}</span>
            <span style="font-family: var(--font-mono); font-size: 0.72rem; color: var(--text-muted); font-style: italic;">{img['disclaimer']}</span>
          </figcaption>
        </figure>
        """)
    images_str = "\n".join(images_html)

    content = f"""
    <div class="container" style="padding-top: 1.5rem; padding-bottom: 0.5rem;">
      <a href="{pfx}{lang}/research/" class="back-link">{m['back_to_research']}</a>
    </div>

    <!-- Hero Header -->
    <header class="detail-hero">
      <div class="container">
        <div class="project-kicker-row">
          <span class="kicker">{m['kicker']}</span>
          <span class="project-status-badge">{project['status'][lang]}</span>
        </div>
        <h1 class="detail-title">{m['title']}</h1>
        <p class="detail-lead" style="max-width: 820px;">{m['lead']}</p>
        <div class="card-tags" style="margin-top: 1rem;">
          {"".join([f'<span class="tag-pill">{t}</span>' for t in project['tags'][:5]])}
        </div>
      </div>
    </header>

    <!-- Main Content & Layout -->
    <section class="section">
      <div class="container">
        
        <!-- Recruiter Overview Card -->
        <div class="rio-overview-card" style="margin-bottom: 2.75rem;">
          <div class="rio-overview-header">
            <span class="rio-overview-badge">{ov['badge']}</span>
            <span class="rio-overview-meta">{m['meta_period']}</span>
          </div>
          <div class="rio-overview-grid">
            <div class="rio-overview-item">
              <span class="rio-overview-label">{ov['company_label']}</span>
              <span class="rio-overview-val">{ov['company']}</span>
            </div>
            <div class="rio-overview-item">
              <span class="rio-overview-label">{ov['role_label']}</span>
              <span class="rio-overview-val">{ov['role']}</span>
            </div>
            <div class="rio-overview-item">
              <span class="rio-overview-label">{ov['location_label']}</span>
              <span class="rio-overview-val">{ov['location']}</span>
            </div>
            <div class="rio-overview-item">
              <span class="rio-overview-label">{ov['systems_label']}</span>
              <span class="rio-overview-val">{ov['systems']}</span>
            </div>
            <div class="rio-overview-item rio-overview-span">
              <span class="rio-overview-label">{ov['deliverables_label']}</span>
              <span class="rio-overview-val">{ov['deliverables']}</span>
            </div>
          </div>
        </div>

        <div class="detail-layout">
          <!-- Main Narrative Column -->
          <div class="detail-main">
            
            <div style="margin-bottom: 2.5rem;">
              <h2 class="detail-section-title">
                {"Experimental Role & Engineering Responsibilities" if lang == "en" else "Aufgabenschwerpunkte & Ingenieurpraxis"}
              </h2>
              <p style="color: var(--text-secondary); line-height: 1.7; margin-bottom: 1.5rem;">
                {project['content'][lang]['approach']}
              </p>
              
              {points_str}
            </div>

            <!-- Technical Visuals Showcase -->
            <div style="margin-bottom: 2.5rem;">
              <h2 class="detail-section-title">
                {"Laboratory & Documentation Visuals" if lang == "en" else "Versuchsstands- & Dokumentationsabbildungen"}
              </h2>
              <p style="color: var(--text-secondary); line-height: 1.6; margin-bottom: 1.5rem; font-size: 0.92rem;">
                {"The following visual representations illustrate the engineering test bench configuration, the process monitoring environment, and the bilingual documentation workflow developed during this research engagement." if lang == "en" else "Die nachfolgenden Darstellungen veranschaulichen den Aufbau des Hochdruck-Prüfstands, die Prozessüberwachungsumgebung sowie die Struktur der zweisprachigen Prüfstandsdokumentation."}
              </p>
              
              {images_str}
            </div>

            <!-- Summary & Engineering Takeaway -->
            <div class="callout" style="border-left: 4px solid var(--accent-steel); margin-top: 2rem;">
              <strong style="font-size: 1.05rem; display: block; color: var(--text-primary); margin-bottom: 0.5rem;">
                {"Key Engineering Takeaway" if lang == "en" else "Zentrale Erkenntnisse"}
              </strong>
              <p style="color: var(--text-secondary); line-height: 1.68; margin: 0; font-size: 0.92rem;">
                {project['content'][lang]['lessons']}
              </p>
            </div>

          </div>

          <!-- Sidebar Column -->
          <aside class="detail-sidebar">
            <div class="sidebar-box">
              <h3 class="sidebar-box-title">{p_tmpl['specs_label']}</h3>
              <table class="specs-table">
                <tbody>
                  {specs_table_html}
                </tbody>
              </table>
            </div>

            <div class="sidebar-box">
              <h3 class="sidebar-box-title">{p_tmpl['classification_title']}</h3>
              <div style="font-size: 0.88rem; color: var(--text-secondary); display: flex; flex-direction: column; gap: 0.5rem;">
                <div><strong>{p_tmpl['category_label']}</strong> {project['category_label'][lang]}</div>
                <div><strong>{p_tmpl['organization_label']}</strong> {project['organization']}</div>
                <div><strong>{p_tmpl['timeline_label']}</strong> {project['period']}</div>
                <div><strong>Author:</strong> Kunal Bhai Patel</div>
              </div>
            </div>

            <div class="sidebar-box" style="border-left: 3px solid var(--accent-steel);">
              <h3 class="sidebar-box-title">{"Related Research & Projects" if lang == "en" else "Verwandte Projekte"}</h3>
              <div style="display: flex; flex-direction: column; gap: 0.65rem; margin-top: 0.75rem;">
                <a href="{pfx}{lang}/projects/rio-sio/" class="btn btn-secondary btn-sm" style="width: 100%; text-align: left;">
                  🔬 Rio sio Research Project →
                </a>
                <a href="{pfx}{lang}/research/" class="btn btn-secondary btn-sm" style="width: 100%; text-align: left;">
                  📊 Research & Development →
                </a>
                <a href="{pfx}{lang}/projects/" class="btn btn-secondary btn-sm" style="width: 100%; text-align: left;">
                  🛠️ All Engineering Projects →
                </a>
              </div>
            </div>
          </aside>
        </div>

      </div>
    </section>
    """

    return render_html_shell(
        title=f"{p_title} | {site['site_name']}",
        description=p_oneliner,
        lang=lang,
        content=content,
        site=site,
        trans=trans,
        current_page=f"project-{project['id']}",
        depth=3
    )


def generate_cobotic_inspection_detail(site, trans, project, lang):
    """Generates the dedicated Cobotic Inspection scientific publication case study page
    with 'The Micro-Detective' video explainer as the hero element, multi-angle collimated metrology principles,
    direct access to the official SPIE DOI, and comprehensive bilingual coverage."""
    pfx = get_base_prefix(3)
    c_page = trans["cobotic_inspection_page"]
    ov = c_page["overview"]
    vid = c_page["hero_video"]
    act = c_page["actions"]
    p_tmpl = trans["project_template"]
    p_title = project["title"][lang]
    p_oneliner = project["one_liner"][lang]

    # Specs rows
    specs_rows = []
    for spec in project["content"][lang]["specs"]:
        specs_rows.append(f"""
        <tr>
          <td class="spec-key">{spec['key']}</td>
          <td class="spec-val">{spec['value']}</td>
        </tr>
        """)
    specs_table_html = "".join(specs_rows)

    # 4 Core Metrology Pillars HTML
    pillars_html = []
    for pt in c_page["pillars"]:
        pillars_html.append(f"""
        <div class="ufo-step-card">
          <div class="ufo-step-header">
            <span class="ufo-step-badge">{pt['num']}</span>
            <h3 class="ufo-step-title">{pt['title']}</h3>
          </div>
          <p style="color: var(--text-secondary); line-height: 1.72; margin: 0; font-size: 0.96rem;">
            {pt['text']}
          </p>
        </div>
        """)
    pillars_str = "\n".join(pillars_html)

    # Key contributions list
    contrib_items = "".join([f"<li>{c}</li>" for c in project["content"][lang].get("contributions", [])])

    html_content = f"""
    <div class="container" style="padding-top: 1.5rem; padding-bottom: 0.5rem;">
      <a href="{pfx}{lang}/research/" class="back-link">{c_page['back_to_research']}</a>
    </div>

    <!-- Hero Header -->
    <header class="detail-hero" style="border-bottom: none; padding-bottom: 1.25rem;">
      <div class="container">
        <div class="project-kicker-row">
          <span class="kicker">{c_page['kicker']}</span>
          <span class="project-status-badge">{project['status'][lang]}</span>
        </div>
        <h1 class="detail-title">{c_page['title']}</h1>
        <p class="detail-lead" style="max-width: 860px;">{c_page['lead']}</p>
        <div class="card-tags" style="margin-top: 1rem;">
          {"".join([f'<span class="tag-pill">{t}</span>' for t in project['tags'][:6]])}
        </div>
      </div>
    </header>

    <!-- Hero Video Showcase: The Micro-Detective -->
    <section class="section" style="padding-top: 0.5rem; padding-bottom: 2.5rem;">
      <div class="container">
        
        <figure class="video-showcase" id="micro-video" style="margin: 0.5rem auto 2rem; max-width: 960px;">
          <div class="video-frame" style="box-shadow: 0 20px 48px rgba(0, 0, 0, 0.35), 0 0 24px rgba(120, 150, 175, 0.12);">
            <video class="autoplay-when-visible" controls playsinline preload="metadata" poster="{pfx}media/research/rio-sio/micro_detective_poster.jpg" aria-label="{vid['video_label']}">
              <source src="{pfx}media/research/rio-sio/The_Micro-Detective.mp4" type="video/mp4" />
              Your browser cannot play this video.
            </video>
          </div>
          <figcaption class="video-meta" style="padding-top: 1rem;">
            <span class="video-meta-title">{vid['title']} — {vid['video_label']}</span>
            <span class="video-meta-tag">{vid['badge']}</span>
          </figcaption>
          <div class="supporting-copy" style="max-width: 880px; margin: 1rem auto 0; text-align: center;">
            <p style="color: var(--text-secondary); font-size: 0.94rem; line-height: 1.65;">{vid['copy']}</p>
          </div>
        </figure>

        <!-- Action Gateway Card -->
        <div class="callout" style="display: flex; flex-direction: column; gap: 1.25rem; max-width: 960px; margin: 0 auto; background: var(--bg-surface); border: 1px solid var(--border-medium); border-left: 4px solid var(--accent-steel); padding: 1.5rem 1.75rem; border-radius: var(--radius-md);">
          <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 1rem;">
            <div>
              <span class="kicker" style="font-size: 0.74rem; letter-spacing: 0.08em; text-transform: uppercase; color: var(--accent-steel); font-family: var(--font-mono); font-weight: 600;">{c_page['kicker']}</span>
              <h3 style="margin: 0.25rem 0 0; font-size: 1.15rem; color: var(--text-primary);">{c_page['title']}</h3>
            </div>
            <div style="display: flex; flex-wrap: wrap; gap: 0.75rem;">
              <a class="btn btn-primary btn-sm" href="https://doi.org/10.1117/12.3111698" rel="noopener noreferrer" target="_blank" style="font-weight: 600;">
                {act['primary_doi']}
              </a>
              <a class="btn btn-secondary btn-sm" href="{pfx}{lang}/projects/rio-sio/">
                {act['secondary_rio']}
              </a>
            </div>
          </div>
          <p style="margin: 0; color: var(--text-muted); font-size: 0.82rem; line-height: 1.5; font-family: var(--font-mono);">
            {act['doi_notice']}
          </p>
        </div>

      </div>
    </section>

    <!-- Main Content & Layout -->
    <section class="section" style="padding-top: 0;">
      <div class="container">
        
        <!-- Recruiter Overview Card -->
        <div class="rio-overview-card" style="margin-bottom: 2.75rem;">
          <div class="rio-overview-header">
            <span class="rio-overview-badge">{ov['badge']}</span>
            <span class="rio-overview-meta">{c_page['meta_period']}</span>
          </div>
          <div class="rio-overview-grid">
            <div class="rio-overview-item">
              <span class="rio-overview-label">{ov['venue_label']}</span>
              <span class="rio-overview-val">{ov['venue']}</span>
            </div>
            <div class="rio-overview-item">
              <span class="rio-overview-label">{ov['proceedings_label']}</span>
              <span class="rio-overview-val">{ov['proceedings']}</span>
            </div>
            <div class="rio-overview-item">
              <span class="rio-overview-label">{ov['doi_label']}</span>
              <span class="rio-overview-val"><a href="https://doi.org/10.1117/12.3111698" target="_blank" rel="noopener noreferrer" style="color: var(--accent-steel); text-decoration: underline;">{ov['doi']} ↗</a></span>
            </div>
            <div class="rio-overview-item">
              <span class="rio-overview-label">{ov['institution_label']}</span>
              <span class="rio-overview-val">{ov['institution']}</span>
            </div>
            <div class="rio-overview-item">
              <span class="rio-overview-label">{ov['resolution_label']}</span>
              <span class="rio-overview-val">{ov['resolution']}</span>
            </div>
            <div class="rio-overview-item">
              <span class="rio-overview-label">{ov['peer_review_label']}</span>
              <span class="rio-overview-val">{ov['peer_review']}</span>
            </div>
            <div class="rio-overview-item rio-overview-span">
              <span class="rio-overview-label">{ov['authors_label']}</span>
              <span class="rio-overview-val">{ov['authors']}</span>
            </div>
          </div>
        </div>

        <div class="detail-layout">
          <!-- Main Narrative Column -->
          <div class="detail-main">
            
            <!-- Section 1: Problem & Approach -->
            <div style="margin-bottom: 2.5rem;">
              <h2 class="detail-section-title">
                {"Research Context & Optical Metrology Challenge" if lang == "en" else "Wissenschaftlicher Kontext & Messtechnische Herausforderung"}
              </h2>
              <p style="color: var(--text-secondary); line-height: 1.72; margin-bottom: 1.25rem;">
                {project['content'][lang]['problem']}
              </p>
              <p style="color: var(--text-secondary); line-height: 1.72; margin-bottom: 1.5rem;">
                {project['content'][lang]['approach']}
              </p>
              
              <div style="margin-top: 1.5rem; margin-bottom: 1.75rem;">
                <h3 style="font-size: 1.05rem; margin-bottom: 0.75rem; color: var(--text-primary);">
                  {"Key Engineering Contributions" if lang == "en" else "Ingenieurtechnische Kernbeiträge"}
                </h3>
                <ul class="contributions-list" style="padding-left: 1.25rem; color: var(--text-secondary); line-height: 1.7;">
                  {contrib_items}
                </ul>
              </div>
            </div>

            <!-- Section 2: 4 Core Principles -->
            <div style="margin-bottom: 2.5rem;">
              <h2 class="detail-section-title">
                {"Core Metrology & Robotics Breakdown" if lang == "en" else "Messtechnische Grundlagen & Roboterkinematik"}
              </h2>
              <p style="color: var(--text-secondary); line-height: 1.6; margin-bottom: 1.5rem; font-size: 0.92rem;">
                {"The published research paper establishes four core pillars combining physical optics, spatial robotic manipulation, and micro-defect classification:" if lang == "en" else "Die wissenschaftliche Publikation gliedert sich in vier zentrale Säulen aus technischer Optik, mechatronischer Roboterführung und mikrotopografischer Fehlererkennung:"}
              </p>
              
              {pillars_str}
            </div>

            <!-- Section 3: Laboratory & Poster Documentation Visuals -->
            <div style="margin-bottom: 2.5rem;">
              <h2 class="detail-section-title">
                {"Laboratory Evidence & Research Visuals" if lang == "en" else "Versuchsaufbau & Dokumentationsabbildungen"}
              </h2>
              
              <figure class="photo-card" style="margin-bottom: 2rem;">
                <div class="photo-card-media contain-technical" data-lightbox>
                  <img src="{pfx}media/research/rio-sio/20250506_172924.jpg" alt="University research poster presentation" loading="lazy" data-zoomable />
                </div>
                <figcaption style="padding: 0.85rem 1rem; background: var(--bg-surface); border-top: 1px solid var(--border-subtle); display: flex; flex-direction: column; gap: 0.35rem;">
                  <strong style="color: var(--text-primary); font-size: 0.92rem;">{"Research Poster Presentation · TH Deggendorf" if lang == "en" else "Präsentationsposter · TH Deggendorf"}</strong>
                  <span style="color: var(--text-secondary); font-size: 0.84rem; line-height: 1.45;">{"University symposium presentation displaying the robotic optical surface inspection station and experimental results." if lang == "en" else "Hochschul-Präsentationsposter mit der robotergestützten optischen Inspektionszelle und Versuchsergebnissen."}</span>
                </figcaption>
              </figure>

              <figure class="photo-card" style="margin-bottom: 2rem;">
                <div class="photo-card-media contain-technical" data-lightbox>
                  <img src="{pfx}media/research/rio-sio/mirror0_375wave1706.jpg" alt="Optical surface defect measurement" loading="lazy" data-zoomable />
                </div>
                <figcaption style="padding: 0.85rem 1rem; background: var(--bg-surface); border-top: 1px solid var(--border-subtle); display: flex; flex-direction: column; gap: 0.35rem;">
                  <strong style="color: var(--text-primary); font-size: 0.92rem;">{"Optical Surface Micro-Imperfection Signature (~6 µm)" if lang == "en" else "Mikroskopische Oberflächendefekterkennung (~6 µm)"}</strong>
                  <span style="color: var(--text-secondary); font-size: 0.84rem; line-height: 1.45;">{"Empirical defect signature captured under multi-angle collimated illumination, demonstrating high-contrast detection." if lang == "en" else "Experimenteller Fehlernachweis unter Mehrwinkel-Kollimationsbeleuchtung mit extrem hohem Streulichtkontrast."}</span>
                </figcaption>
              </figure>
            </div>

            <!-- Section 4: Academic Citation -->
            <div style="margin-bottom: 2.5rem;">
              <h2 class="detail-section-title">{c_page['citation']['title']}</h2>
              <p style="color: var(--text-secondary); line-height: 1.6; margin-bottom: 1rem; font-size: 0.92rem;">
                {c_page['citation']['lead']}
              </p>
              <div style="background: var(--bg-surface-subtle); border: 1px solid var(--border-medium); border-radius: var(--radius-sm); padding: 1.25rem; font-family: var(--font-mono); font-size: 0.85rem; color: var(--text-primary); line-height: 1.6; word-break: break-word;">
                {c_page['citation']['text']}
              </div>
              <div style="margin-top: 1rem;">
                <a class="btn btn-primary btn-sm" href="https://doi.org/10.1117/12.3111698" rel="noopener noreferrer" target="_blank">
                  {act['primary_doi']}
                </a>
              </div>
            </div>

            <!-- Summary & Engineering Takeaway -->
            <div class="callout" style="border-left: 4px solid var(--accent-steel); margin-top: 2rem;">
              <strong style="font-size: 1.05rem; display: block; color: var(--text-primary); margin-bottom: 0.5rem;">
                {"Key Engineering Takeaway" if lang == "en" else "Zentrale Erkenntnisse"}
              </strong>
              <p style="color: var(--text-secondary); line-height: 1.68; margin: 0; font-size: 0.92rem;">
                {project['content'][lang]['lessons']}
              </p>
            </div>

          </div>

          <!-- Sidebar Column -->
          <aside class="detail-sidebar">
            <div class="sidebar-box">
              <h3 class="sidebar-box-title">{p_tmpl['specs_label']}</h3>
              <table class="specs-table">
                <tbody>
                  {specs_table_html}
                </tbody>
              </table>
            </div>

            <div class="sidebar-box">
              <h3 class="sidebar-box-title">{p_tmpl['classification_title']}</h3>
              <div style="font-size: 0.88rem; color: var(--text-secondary); display: flex; flex-direction: column; gap: 0.5rem;">
                <div><strong>{p_tmpl['category_label']}</strong> {project['category_label'][lang]}</div>
                <div><strong>{p_tmpl['organization_label']}</strong> {project['organization']}</div>
                <div><strong>{p_tmpl['timeline_label']}</strong> {project['period']}</div>
                <div><strong>DOI:</strong> <a href="https://doi.org/10.1117/12.3111698" target="_blank" rel="noopener noreferrer" style="color:var(--accent-steel);">10.1117/12.3111698 ↗</a></div>
                <div><strong>Co-Author:</strong> Kunal Bhai Patel</div>
              </div>
            </div>

            <div class="sidebar-box" style="border-left: 3px solid var(--accent-steel);">
              <h3 class="sidebar-box-title">{"Official Publication Gateway" if lang == "en" else "Publikationszugang"}</h3>
              <p style="font-size: 0.85rem; color: var(--text-secondary); line-height: 1.5; margin-bottom: 1rem;">
                {"Access the full peer-reviewed proceedings paper directly on the SPIE Digital Library." if lang == "en" else "Greifen Sie direkt in der SPIE Digital Library auf die vollständige begutachtete Publikation zu."}
              </p>
              <a href="https://doi.org/10.1117/12.3111698" target="_blank" rel="noopener noreferrer" class="btn btn-primary btn-sm" style="width: 100%; text-align: center; justify-content: center;">
                📄 SPIE Digital Library (DOI ↗)
              </a>
            </div>

            <div class="sidebar-box">
              <h3 class="sidebar-box-title">{"Related Research & Projects" if lang == "en" else "Verwandte Projekte"}</h3>
              <div style="display: flex; flex-direction: column; gap: 0.65rem; margin-top: 0.75rem;">
                <a href="{pfx}{lang}/projects/rio-sio/" class="btn btn-secondary btn-sm" style="width: 100%; text-align: left;">
                  🔬 Rio sio Research Project →
                </a>
                <a href="{pfx}downloads/Rio_sio_FMEA_Case_Study.pdf" target="_blank" class="btn btn-secondary btn-sm" style="width: 100%; text-align: left;">
                  📑 Process FMEA Case Study (PDF ↗)
                </a>
                <a href="{pfx}{lang}/projects/man-energy/" class="btn btn-secondary btn-sm" style="width: 100%; text-align: left;">
                  ⚡ MAN Energy Test Bench →
                </a>
                <a href="{pfx}{lang}/research/" class="btn btn-secondary btn-sm" style="width: 100%; text-align: left;">
                  📊 Research & Development →
                </a>
              </div>
            </div>
          </aside>
        </div>

      </div>
    </section>
    """

    return render_html_shell(
        title=f"{p_title} | {site['site_name']}",
        description=p_oneliner,
        lang=lang,
        content=html_content,
        site=site,
        trans=trans,
        current_page=f"project-{project['id']}",
        depth=3
    )


def generate_project_detail(site, trans, project, lang):
    """Generates an individual project case study page."""
    if project["id"] == "rio-sio":
        return generate_rio_sio_detail(site, trans, project, lang)
    if project["id"] == "universal-file-organizer":
        return generate_ufo_detail(site, trans, project, lang)
    if project["id"] == "man-energy":
        return generate_man_energy_detail(site, trans, project, lang)
    if project["id"] == "cobotic-inspection":
        return generate_cobotic_inspection_detail(site, trans, project, lang)
    if project["id"] == "industrial-testbench":
        return generate_industrial_testbench_detail(site, trans, project, lang, render_html_shell)

    pfx = get_base_prefix(3)
    p_content = project["content"][lang]
    p_tmpl = trans["project_template"]
    p_id = project["id"]
    p_title = project["title"][lang]
    p_oneliner = project["one_liner"][lang]
    p_status = project["status"][lang]
    
    # Render specifications rows
    specs_rows = []
    for spec in p_content["specs"]:
        specs_rows.append(f"""
        <tr>
          <td class="spec-key">{spec['key']}</td>
          <td class="spec-val">{spec['value']}</td>
        </tr>
        """)
    specs_table_html = "".join(specs_rows)

    # Render contributions
    contrib_items = "".join([f"<li>{c}</li>" for c in p_content.get("contributions", [])])

    # Render external links
    links_html = []
    for link in project.get("links", []):
        if link.get("verified"):
            links_html.append(f"""
            <a href="{link['url']}" target="_blank" rel="noopener noreferrer" class="btn btn-secondary btn-sm" style="width:100%; justify-content:flex-start; margin-bottom:0.5rem;">
              📄 {link['label']} ↗
            </a>
            """)
        else:
            links_html.append(f"""
            <div class="btn btn-outline btn-sm btn-disabled" style="width:100%; justify-content:flex-start; margin-bottom:0.5rem; text-align:left;">
              📄 {link['label']}<br>
              <span style="font-size:0.72rem; color:var(--text-muted); display:block;">{link.get('notice', '')}</span>
            </div>
            """)
    links_block = "".join(links_html) if links_html else f'<p style="font-size:0.85rem; color:var(--text-muted);">{"Documentation available upon request." if lang == "en" else "Dokumentation auf Anfrage erhältlich."}</p>'

    # Precision SVG Schematic with illustrative note
    detail_schematic_svg = render_schematic(p_id, lang, is_detail=True)
    schematic_caption_title = p_tmpl['schematic_caption_title']
    schematic_caption_sub = p_tmpl['schematic_caption_sub']

    # Project Concept Hero Image & Documentation Notice Banner
    hero_image_html = ""
    if project.get("image"):
        caption_title = project.get("image_caption", {}).get(lang, p_title)
        disclaimer_text = project.get("concept_disclaimer", {}).get(lang, "Illustrative concept visual (AI-assisted). Detailed documentation in progress." if lang == "en" else "Illustrative Konzeptdarstellung (KI-unterstützt). Ausführliche Dokumentation in Arbeit.")
        hero_image_html = f"""
        <figure class="photo-card" style="margin-bottom: 2rem;">
          <div class="photo-card-media contain-technical" data-lightbox>
            <img src="{pfx}{project['image']}" alt="{p_title}" loading="eager" data-zoomable />
          </div>
          <figcaption style="padding: 0.85rem 1.25rem; background: var(--bg-surface); border-top: 1px solid var(--border-subtle); display: flex; flex-direction: column; gap: 0.35rem;">
            <strong style="color: var(--text-primary); font-size: 0.95rem;">{caption_title}</strong>
            <span style="font-family: var(--font-mono); font-size: 0.74rem; color: var(--accent-steel); font-style: italic;">{disclaimer_text}</span>
          </figcaption>
        </figure>
        """

    wip_banner_html = ""
    if project.get("is_concept"):
        wip_title = "Project Build & Documentation in Progress" if lang == "en" else "Hardware-Aufbau & Dokumentation in Arbeit"
        wip_desc = ("The photograph above represents an illustrative concept design of this maker build. "
                    "The physical hardware prototype, CAD assemblies, and step-by-step engineering documentation "
                    "are currently being finalized in the workshop and will be published here shortly.") if lang == "en" else (
                    "Die obige Abbildung ist eine illustrative Konzeptdarstellung dieses Projekts. "
                    "Der physische Hardware-Aufbau, CAD-Baugruppen und die ausführliche technische Schritt-für-Schritt-Dokumentation "
                    "werden derzeit in der Werkstatt finalisiert und in Kürze hier veröffentlicht.")
        wip_banner_html = f"""
        <div class="project-wip-notice">
          <div class="project-wip-icon">🛠️</div>
          <div class="project-wip-content">
            <strong>{wip_title}</strong>
            <p>{wip_desc}</p>
          </div>
        </div>
        """

    content = f"""
    <!-- Project Detail Hero -->
    <section class="detail-hero">
      <div class="container">
        <a href="{pfx}{lang}/projects/" class="back-link">{p_tmpl['back_to_projects']}</a>

        <div class="detail-badge-group">
          <span class="hero-pill" style="margin-bottom:0;">{project['category_label'][lang]}</span>
          <span class="project-status-badge">{p_status}</span>
        </div>

        <h1 class="detail-title">{p_title}</h1>
        <p class="detail-one-liner">{p_oneliner}</p>

        <div class="detail-meta-bar">
          <div><strong>Status:</strong> {p_status}</div>
          <div><strong>{p_tmpl['timeline_label']}</strong> {project['period']}</div>
          <div><strong>{p_tmpl['organization_label']}</strong> {project['organization']}</div>
        </div>
      </div>
    </section>

    <!-- Detail Main Content -->
    <section class="container">
      <div class="detail-layout">
        <!-- Main Column -->
        <div class="detail-main">
          {hero_image_html}
          {wip_banner_html}

          <!-- 1. Problem Statement -->
          <div>
            <h2 class="detail-section-title">
              <span style="color:var(--accent-steel);">01.</span> {p_tmpl['problem_label']}
            </h2>
            <p>{p_content['problem']}</p>
          </div>

          <!-- 2. Approach & Architecture -->
          <div>
            <h2 class="detail-section-title">
              <span style="color:var(--accent-steel);">02.</span> {p_tmpl['approach_label']}
            </h2>
            <p style="margin-bottom: 1.35rem;">{p_content['approach']}</p>

            <h4 style="font-size: 1rem; margin-bottom: 0.75rem; color: var(--text-primary);">{p_tmpl['contributions_title']}</h4>
            <ul class="contribution-list">
              {contrib_items}
            </ul>
          </div>

          <!-- 3. Engineering Problems & Iterations -->
          <div>
            <h2 class="detail-section-title">
              <span style="color:var(--accent-steel);">03.</span> {p_tmpl['iterations_label']}
            </h2>
            <p>{p_content['iterations']}</p>
          </div>

          <!-- 4. Results & Verification -->
          <div>
            <h2 class="detail-section-title">
              <span style="color:var(--accent-steel);">04.</span> {p_tmpl['results_label']}
            </h2>
            <p>{p_content['results']}</p>
          </div>

          <!-- 5. Lessons Learned -->
          <div>
            <h2 class="detail-section-title">
              <span style="color:var(--accent-steel);">05.</span> {p_tmpl['lessons_label']}
            </h2>
            <p>{p_content['lessons']}</p>
          </div>

          <!-- 6. Schematic / Architectural Gallery -->
          <div>
            <h2 class="detail-section-title">
              <span style="color:var(--accent-steel);">06.</span> {p_tmpl['gallery_label']}
            </h2>
            <div class="detail-schematic-container">
              {detail_schematic_svg}
              <div class="schematic-caption">
                <span>{schematic_caption_title}</span>
                <span>{schematic_caption_sub}</span>
              </div>
            </div>
          </div>
        </div>

        <!-- Sidebar Column -->
        <aside class="detail-sidebar">
          <!-- Specifications Table -->
          <div class="sidebar-box">
            <h3 class="sidebar-box-title">{p_tmpl['specs_label']}</h3>
            <table class="specs-table">
              <tbody>
                {specs_table_html}
              </tbody>
            </table>
          </div>

          <!-- Classification & Meta -->
          <div class="sidebar-box">
            <h3 class="sidebar-box-title">{p_tmpl['classification_title']}</h3>
            <div style="font-size: 0.88rem; color: var(--text-secondary); display: flex; flex-direction: column; gap: 0.5rem;">
              <div><strong>{p_tmpl['category_label']}</strong> {project['category_label'][lang]}</div>
              <div><strong>{p_tmpl['organization_label']}</strong> {project['organization']}</div>
              <div><strong>{p_tmpl['timeline_label']}</strong> {project['period']}</div>
            </div>
          </div>

          <!-- Publications & References -->
          <div class="sidebar-box">
            <h3 class="sidebar-box-title">{p_tmpl['publications_title']}</h3>
            {links_block}
          </div>

          <!-- Tags -->
          <div class="sidebar-box">
            <h3 class="sidebar-box-title">{p_tmpl['tags_title']}</h3>
            <div class="card-tags">
              {"".join([f'<span class="tag-pill">{t}</span>' for t in project['tags']])}
            </div>
          </div>
        </aside>
      </div>
    </section>
    """

    return render_html_shell(
        title=f"{p_title} | {site['site_name']}",
        description=p_oneliner,
        lang=lang,
        content=content,
        site=site,
        trans=trans,
        current_page=f"project-{p_id}",
        depth=3
    )

def generate_root_redirect():
    """Generates root index.html with language auto-detection."""
    return """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta http-equiv="refresh" content="0; url=en/">
  <title>Kunal Bhai Patel — Engineer & Maker</title>
  <script>
    (function() {
      var saved = localStorage.getItem('kunal_portfolio_lang');
      var lang = saved || (navigator.language && navigator.language.toLowerCase().startsWith('de') ? 'de' : 'en');
      window.location.replace(lang + '/');
    })();
  </script>
</head>
<body style="background:#101418; color:#f3f4f2; font-family:sans-serif; text-align:center; padding:5rem 1rem;">
  <p>Redirecting to Kunal Bhai Patel portfolio... / Weiterleitung zum Portfolio...</p>
  <p><a href="en/" style="color:#7896ad;">English</a> · <a href="de/" style="color:#7896ad;">Deutsch</a></p>
</body>
</html>
"""

def generate_404(site):
    """Generates a clean 404.html page for GitHub Pages."""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Page Not Found | {site['site_name']}</title>
  <link rel="stylesheet" href="css/style.css">
</head>
<body style="background: var(--bg-canvas); color: var(--text-primary); font-family: var(--font-sans); display: flex; align-items: center; justify-content: center; min-height: 100vh; text-align: center; padding: 2rem;">
  <div>
    <h1 style="font-size: 3rem; margin-bottom: 1rem; color: var(--accent-steel);">404</h1>
    <h2 style="font-size: 1.5rem; margin-bottom: 1.5rem;">Page Not Found / Seite nicht gefunden</h2>
    <p style="max-width: 520px; margin-bottom: 2rem; color: var(--text-secondary);">
      The requested route does not exist. You may return to the English or German homepage below.<br><br>
      Die angeforderte Seite existiert nicht. Sie können zur englischen oder deutschen Startseite zurückkehren.
    </p>
    <div style="display: flex; justify-content: center; gap: 1rem;">
      <a href="en/" class="btn btn-primary">English Homepage</a>
      <a href="de/" class="btn btn-secondary">Deutsche Startseite</a>
    </div>
  </div>
</body>
</html>
"""

def build_site():
    print("=== Starting Kunal Bhai Patel Portfolio Static Build ===")
    
    # 1. Ensure dist exists
    DIST_DIR.mkdir(parents=True, exist_ok=True)

    # 2. Copy static assets (css, js, media)
    css_dist = DIST_DIR / "css"
    js_dist = DIST_DIR / "js"
    css_dist.mkdir(parents=True, exist_ok=True)
    js_dist.mkdir(parents=True, exist_ok=True)
    
    shutil.copy(SRC_DIR / "css" / "style.css", css_dist / "style.css")
    for js_file in (SRC_DIR / "js").glob("*.js"):
        shutil.copy(js_file, js_dist / js_file.name)
    
    public_dir = BASE_DIR / "public"
    if public_dir.exists():
        for item in public_dir.iterdir():
            if item.is_dir():
                shutil.copytree(item, DIST_DIR / item.name, dirs_exist_ok=True)
            else:
                shutil.copy(item, DIST_DIR / item.name)
        print("✓ Copied public assets to dist/")
    print("✓ Copied CSS and JS to dist/")

    # 3. Load structured content
    site = load_json(CONTENT_DIR / "site.json")
    trans_en = load_json(CONTENT_DIR / "translations" / "en.json")
    trans_de = load_json(CONTENT_DIR / "translations" / "de.json")

    # Load all project definitions
    project_files = glob.glob(str(CONTENT_DIR / "projects" / "*.json"))
    projects = [load_json(f) for f in project_files]
    projects.sort(key=lambda p: (not p.get("featured", False), p["id"]))
    print(f"✓ Loaded {len(projects)} structured project files")

    # Load all certificate definitions sorted newest first by completion_date_iso
    cert_files = glob.glob(str(CONTENT_DIR / "certificates" / "*.json"))
    certificates = [load_json(f) for f in cert_files]
    certificates.sort(key=lambda c: c.get("completion_date_iso", ""), reverse=True)
    print(f"✓ Loaded {len(certificates)} structured certificate files")

    # 4. Generate root index.html (redirector) and 404.html
    with open(DIST_DIR / "index.html", "w", encoding="utf-8") as f:
        f.write(generate_root_redirect())
    with open(DIST_DIR / "404.html", "w", encoding="utf-8") as f:
        f.write(generate_404(site))
    print("✓ Generated root redirector index.html and 404.html")

    # 5. Generate dedicated pages for EN and DE
    en_dir = DIST_DIR / "en"
    de_dir = DIST_DIR / "de"
    en_dir.mkdir(parents=True, exist_ok=True)
    de_dir.mkdir(parents=True, exist_ok=True)

    # 5.1 Homepages (/en/, /de/)
    with open(en_dir / "index.html", "w", encoding="utf-8") as f:
        f.write(generate_homepage(site, trans_en, projects, certificates, "en"))
    with open(de_dir / "index.html", "w", encoding="utf-8") as f:
        f.write(generate_homepage(site, trans_de, projects, certificates, "de"))
    print("✓ Generated EN and DE Homepages (/en/, /de/)")

    # 5.2 Projects Pages (/en/projects/, /de/projects/)
    en_proj_dir = en_dir / "projects"
    de_proj_dir = de_dir / "projects"
    en_proj_dir.mkdir(parents=True, exist_ok=True)
    de_proj_dir.mkdir(parents=True, exist_ok=True)

    with open(en_proj_dir / "index.html", "w", encoding="utf-8") as f:
        f.write(generate_projects_page(site, trans_en, projects, "en"))
    with open(de_proj_dir / "index.html", "w", encoding="utf-8") as f:
        f.write(generate_projects_page(site, trans_de, projects, "de"))
    print("✓ Generated EN and DE Projects Pages (/en/projects/, /de/projects/)")

    # 5.3 Research Pages (/en/research/, /de/research/)
    en_res_dir = en_dir / "research"
    de_res_dir = de_dir / "research"
    en_res_dir.mkdir(parents=True, exist_ok=True)
    de_res_dir.mkdir(parents=True, exist_ok=True)

    with open(en_res_dir / "index.html", "w", encoding="utf-8") as f:
        f.write(generate_research_page(site, trans_en, "en"))
    with open(de_res_dir / "index.html", "w", encoding="utf-8") as f:
        f.write(generate_research_page(site, trans_de, "de"))
    print("✓ Generated EN and DE Research Pages (/en/research/, /de/research/)")

    # 5.3b Certificates Overview & Detail Pages (/en/certificates/, /de/certificates/)
    en_cert_dir = en_dir / "certificates"
    de_cert_dir = de_dir / "certificates"
    en_cert_dir.mkdir(parents=True, exist_ok=True)
    de_cert_dir.mkdir(parents=True, exist_ok=True)

    with open(en_cert_dir / "index.html", "w", encoding="utf-8") as f:
        f.write(generate_certificates_overview_page(site, trans_en, certificates, "en"))
    with open(de_cert_dir / "index.html", "w", encoding="utf-8") as f:
        f.write(generate_certificates_overview_page(site, trans_de, certificates, "de"))
    print("✓ Generated EN and DE Certificates Overview Pages (/en/certificates/, /de/certificates/)")

    for cert in certificates:
        c_id = cert["id"]
        c_en_dir = en_cert_dir / c_id
        c_de_dir = de_cert_dir / c_id
        c_en_dir.mkdir(parents=True, exist_ok=True)
        c_de_dir.mkdir(parents=True, exist_ok=True)
        with open(c_en_dir / "index.html", "w", encoding="utf-8") as f:
            f.write(generate_certificate_detail_page(site, trans_en, cert, "en"))
        with open(c_de_dir / "index.html", "w", encoding="utf-8") as f:
            f.write(generate_certificate_detail_page(site, trans_de, cert, "de"))
    print(f"✓ Generated bilingual detail pages for {len(certificates)} certificate(s)")

    # 5.4 About Pages (/en/about/, /de/about/)
    en_abt_dir = en_dir / "about"
    de_abt_dir = de_dir / "about"
    en_abt_dir.mkdir(parents=True, exist_ok=True)
    de_abt_dir.mkdir(parents=True, exist_ok=True)

    with open(en_abt_dir / "index.html", "w", encoding="utf-8") as f:
        f.write(generate_about_page(site, trans_en, "en"))
    with open(de_abt_dir / "index.html", "w", encoding="utf-8") as f:
        f.write(generate_about_page(site, trans_de, "de"))
    print("✓ Generated EN and DE About Pages (/en/about/, /de/about/)")

    # 5.5 Contact Pages (/en/contact/, /de/contact/)
    en_con_dir = en_dir / "contact"
    de_con_dir = de_dir / "contact"
    en_con_dir.mkdir(parents=True, exist_ok=True)
    de_con_dir.mkdir(parents=True, exist_ok=True)

    with open(en_con_dir / "index.html", "w", encoding="utf-8") as f:
        f.write(generate_contact_page(site, trans_en, "en"))
    with open(de_con_dir / "index.html", "w", encoding="utf-8") as f:
        f.write(generate_contact_page(site, trans_de, "de"))
    print("✓ Generated EN and DE Contact Pages (/en/contact/, /de/contact/)")

    # 6. Generate project detail pages for all 6 projects
    for proj in projects:
        p_id = proj["id"]
        # Generate for en
        p_en_dir = en_proj_dir / p_id
        p_en_dir.mkdir(parents=True, exist_ok=True)
        with open(p_en_dir / "index.html", "w", encoding="utf-8") as f:
            f.write(generate_project_detail(site, trans_en, proj, "en"))

        # Generate for de
        p_de_dir = de_proj_dir / p_id
        p_de_dir.mkdir(parents=True, exist_ok=True)
        with open(p_de_dir / "index.html", "w", encoding="utf-8") as f:
            f.write(generate_project_detail(site, trans_de, proj, "de"))

        # Also support /research/man-energy/ route
        if p_id == "man-energy":
            man_en_res = en_res_dir / "man-energy"
            man_de_res = de_res_dir / "man-energy"
            man_en_res.mkdir(parents=True, exist_ok=True)
            man_de_res.mkdir(parents=True, exist_ok=True)
            with open(man_en_res / "index.html", "w", encoding="utf-8") as f:
                f.write(generate_project_detail(site, trans_en, proj, "en"))
            with open(man_de_res / "index.html", "w", encoding="utf-8") as f:
                f.write(generate_project_detail(site, trans_de, proj, "de"))

        # Also support /research/cobotic-inspection/ route
        if p_id == "cobotic-inspection":
            c_en_res = en_res_dir / "cobotic-inspection"
            c_de_res = de_res_dir / "cobotic-inspection"
            c_en_res.mkdir(parents=True, exist_ok=True)
            c_de_res.mkdir(parents=True, exist_ok=True)
            with open(c_en_res / "index.html", "w", encoding="utf-8") as f:
                f.write(generate_project_detail(site, trans_en, proj, "en"))
            with open(c_de_res / "index.html", "w", encoding="utf-8") as f:
                f.write(generate_project_detail(site, trans_de, proj, "de"))
            
    print(f"✓ Generated bilingual project detail pages for {len(projects)} projects (including Rio sio, Plottu, HDD enclosure, Home server, 3D printing, Local AI, Universal File Organizer, MAN Energy Solutions)")

    # 7. Add .nojekyll for GitHub Pages
    with open(DIST_DIR / ".nojekyll", "w", encoding="utf-8") as f:
        f.write("")
    print("✓ Created .nojekyll for GitHub Pages")

    print("\n=== Static Build Succeeded! Output directory: dist/ ===")

if __name__ == "__main__":
    build_site()
