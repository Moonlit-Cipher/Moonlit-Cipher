#!/usr/bin/env python3
"""Build comic book README assets from member data.

Generates raw SVG files - no external dependencies needed.
"""

import os
import math

os.makedirs("assets/comic/cards", exist_ok=True)
os.makedirs("assets/comic", exist_ok=True)

BASE_PALETTE = {
    "bg": "#090713",
    "dark": "#171126",
    "purple": "#7546C8",
    "light_purple": "#A78BFA",
    "light": "#F4F0FF",
    "yellow": "#FFD93D",
}

MEMBERS = [
    # (handle, title, role, specialties, ctf_years, speech_bubble, accent_color, visual_motif)
    ("TraceHanami", "Shadow Strategist", "Founder & Team Leader",
     "Digital Forensics, ICS", 3, "Here's the plan.", "#E74C3C", "hooded-shadow"),
    ("NOV@", "Cipher Weaver", "Member",
     "Cryptography, Misc", 2, "Every code cracks.", "#2ECC71", "spiderweb"),
    ("ZER0LOG0N", "Signal Seeker", "Member",
     "Web, Web3, OSINT", 3, "I hear a signal!", "#3498DB", "antennae"),
    ("Whatever", "Binary Breaker", "Member",
     "Pwn, Reversing", 3, "Segfault? Good.", "#F1C40F", "skull-binary"),
    ("BlackFairy", "Cryptic Seer", "Member",
     "Cryptography, OSINT, Misc", 2, "I saw that coming.", "#9B59B6", "crystal-ball"),
    ("CyberNova", "Web Pathfinder", "Member",
     "Web, Misc", 1, "Found a way in!", "#3498DB", "web-pattern"),
    ("Stark", "Evidence Keeper", "Member",
     "Forensics, Cryptography", 1, "Nothing stays deleted.", "#E67E22", "evidence"),
    ("Dhars", "Pattern Seeker", "Member",
     "Misc, Cryptography", 1, "There's a pattern!", "#95A5A6", "geometric-pattern"),
]

# ── SVG drawing helper ────────────────────────────────────────────────────────

def svg(tag, **kwargs):
    """Generate an SVG tag string."""
    attrs = " ".join(f'{k}="{v}"' for k, v in kwargs.items())
    return f"<{tag} {attrs}/>"


def rounded_rect(x, y, w, h, r=10, fill=None, stroke="#7546C8", stroke_w=2):
    """Return SVG rounded rect string."""
    if fill:
        return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" ry="{r}" fill="{fill}"/>'
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" ry="{r}" fill="none" stroke="{stroke}" stroke-width="{stroke_w}"/>'


def speech_bubble(x, y, w, h, label, fill="#F4F0FF", stroke="#7546C8", stroke_w=1.5):
    """Return SVG speech bubble (rect + triangle at bottom centre)."""
    body = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" ry="8" fill="{fill}" stroke="{stroke}" stroke-width="{stroke_w}"/>'
    points = f'<polygon points="{x + w/2},{y + h} {x},{y + h + 10} {x + w},{y + h + 10}" fill="{fill}" stroke="{stroke}" stroke-width="{stroke_w}"/>'
    return f"{body}{points}"


def circle(cx, cy, r, fill):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}"/>'


def line(x1, y1, x2, y2, stroke="#7546C8", stroke_w=2):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{stroke_w}"/>'


def text(x, y, content, font_size, fill, font_weight=None, text_anchor=None):
    attrs = f' x="{x}" y="{y}" font-size="{font_size}" fill="{fill}"'
    if font_weight:
        attrs += f' font-weight="{font_weight}"'
    if text_anchor:
        attrs += f' text-anchor="{text_anchor}"'
    return f"<text{attrs}>{content}</text>"


def poly(points, fill=None, stroke="#7546C8", stroke_w=1):
    """points is a list of (x,y) tuples."""
    p = " ".join(f"{x},{y}" for x, y in points)
    if fill:
        return f'<polygon points="{p}" fill="{fill}" stroke="{stroke}" stroke-width="{stroke_w}"/>'
    return f'<polygon points="{p}" stroke="{stroke}" stroke-width="{stroke_w}"/>'


def defs_circle(cx, cy, r, fill):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}"/>'


# ── Visual motif drawers (return SVG string fragments) ───────────────────────

def draw_hooded_shadow(cx, cy, w, h, accent):
    """TraceHanami: hooded silhouette with glowing eye."""
    parts = []
    # head/hood ellipse
    parts.append(circle(cx + w/2, cy + h/3, w/2.5, accent))
    # hood shadow fold
    parts.append(poly([
        (cx + w/4, cy + h/3),
        (cx + 3*w/4, cy + h/3),
        (cx + w/2, cy + 2*h/3),
    ], fill=accent))
    # glowing eye
    parts.append(circle(cx + w/2, cy + h/3 + 10, 5, "#FFD93D"))
    return "\n".join(parts)


def draw_spiderweb(cx, cy, w, h, accent):
    """NOV@: spiderweb pattern with @ center."""
    parts = []
    center_x, center_y = cx + w/2, cy + h/2
    # central @
    parts.append(text(center_x, center_y, "@", min(w, h)//2, "#F4F0FF", text_anchor="middle"))
    # web lines
    for i in range(8):
        angle = i * 45
        rad = w/2 - 10
        x1 = center_x + int(rad * math.cos(math.pi * angle / 180))
        y1 = center_y + int(rad * math.sin(math.pi * angle / 180))
        x2 = center_x + int((w/2 - 20) * math.cos(math.pi * angle / 180))
        y2 = center_y + int((h/2 - 20) * math.sin(math.pi * angle / 180))
        parts.append(line(x1, y1, x2, y2, accent))
    return "\n".join(parts)


def draw_antennae(cx, cy, w, h, accent):
    """ZER0LOG0N: signal seeker with antennae."""
    parts = []
    # head
    parts.append(circle(cx + w/2, cy + h/3, w/2.2, accent))
    # antennae
    parts.append(line(cx + w/2 - 15, cy + h/3, cx + w/2 - 35, cy + h/6 - 20, accent, 2))
    parts.append(line(cx + w/2 + 15, cy + h/3, cx + w/2 + 35, cy + h/6 - 20, accent, 2))
    # signal dots
    parts.append(circle(cx + w/2, cy + h/3 - 30, 3, "#FFD93D"))
    parts.append(circle(cx + w/2, cy + h/3 - 45, 3, "#FFD93D"))
    parts.append(circle(cx + w/2, cy + h/3 - 60, 3, "#FFD93D"))
    return "\n".join(parts)


def draw_skull_binary(cx, cy, w, h, accent):
    """Whatever: binary-breaker skull."""
    parts = []
    # skull outline
    parts.append(f'<path d="M{cx + w/2} {cy} C{cx + w} {cy} {cx + w} {cy + h} C{cx + w} {cy + h} {cx + w/2} {cy + h} C{cx} {cy + h} {cx} {cy + h} C{cx} {cy} {cx + w/2} {cy}" fill="{accent}"/>')
    # eye sockets
    parts.append(circle(cx + w/2 - 20, cy + h/3, 6, "#FFD93D"))
    parts.append(circle(cx + w/2 + 20, cy + h/3, 6, "#FFD93D"))
    # grin
    parts.append(f'<path d="M{cx + w/2 - 15} {cy + 2*h/3} A{15} {15} 0 1 0 {cx + w/2 + 15} {cy + 2*h/3}" fill="#FFD93D"/>')
    # binary digits
    for i in range(6):
        parts.append(text(cx + 15 + i * 25, cy + h/2, "0101", 8, "#F4F0FF", text_anchor="start"))
    return "\n".join(parts)


def draw_crystal_ball(cx, cy, w, h, accent):
    """BlackFairy: cryptic seer with crystal ball."""
    parts = []
    # crystal ball
    parts.append(circle(cx + w/2, cy + 3*h/4, w/3, accent))
    # sparkles
    for i in range(4):
        ang = i * 90
        px = cx + w/2 + int((w/3 - 5) * math.cos(math.pi * ang / 180))
        py = cy + 3*h/4 + int((w/3 - 5) * math.sin(math.pi * ang / 180))
        parts.append(line(px, py, px, py - 8, accent, 1))
    # face silhouette below
    parts.append(f'<path d="M{cx + w/4} {cy + h/2} L{cx + 3*w/4} {cy + h/2} L{cx + w/2} {cy + 3*h/4} Z" fill="{accent}"/>')
    return "\n".join(parts)


def draw_web_pattern(cx, cy, w, h, accent):
    """CyberNova: web pathfinder."""
    parts = []
    # central hub
    parts.append(circle(cx + w/2, cy + h/2, min(w, h)//5, "#F4F0FF"))
    # web lines
    for i in range(8):
        angle = i * 45
        x1 = cx + w/2 + int((w/2 - 15) * math.cos(math.pi * angle / 180))
        y1 = cy + h/2 + int((h/2 - 15) * math.sin(math.pi * angle / 180))
        x2 = cx + w/2 + int((w/2 - 30) * math.cos(math.pi * angle / 180))
        y2 = cy + h/2 + int((h/2 - 30) * math.sin(math.pi * angle / 180))
        parts.append(line(x1, y1, x2, y2, accent, 1))
    # node circles
    for i in range(4):
        t = (i + 1) / 5.0
        lx = cx + w/2 + int((w/2 - 30) * t)
        ly = cy + h/2 + int((h/2 - 30) * t)
        parts.append(circle(lx, ly, 4, "#FFD93D"))
    return "\n".join(parts)


def draw_evidence(cx, cy, w, h, accent):
    """Stark: evidence keeper."""
    parts = []
    # evidence bag
    parts.append(f'<path d="M{cx + w/2} {cy} L{cx + w} {cy + h/3} L{cx} {cy + h/3} Z" fill="{accent}"/>')
    # evidence tag
    parts.append(f'<rect x="{cx + w/3}" y="{cy + h/4}" width="{w/3}" height="{h/6}" rx="3" fill="#FFD93D"/>')
    # fingerprint dots
    for i in range(3):
        parts.append(circle(cx + w/4 + i*w/6, cy + 2*h/3 - 10, 3, "#FFD93D"))
    return "\n".join(parts)


def draw_geometric_pattern(cx, cy, w, h, accent):
    """Dhars: pattern seeker."""
    parts = []
    tile_w, tile_h = w/4, h/4
    for gy in range(4):
        for gx in range(4):
            px, py = cx + gx * tile_w, cy + gy * tile_h
            if (gy + gx) % 2 == 0:
                parts.append(f'<rect x="{px}" y="{py}" width="{tile_w}" height="{tile_h}" fill="{accent}"/>')
            else:
                parts.append(f'<rect x="{px}" y="{py}" width="{tile_w}" height="{tile_h}" fill="#F4F0FF"/>')
    # overlay lines
    for i in range(5):
        parts.append(line(cx + 10, cy + i * h/5, cx + w - 10, cy + i * h/5, accent, 1))
    return "\n".join(parts)


# ── Member card ────────────────────────────────────────────────────────────────

def build_member_card(handle, title, role, specialties, ctf_years,
                      bubble_text, accent, motif_name):
    """Generate SVG for a single hero card. Returns full SVG string."""
    card_w, card_h = 200, 280
    svg_parts = []

    # SVG root with viewBox
    svg_parts.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {card_w} {card_h}" font-family="Verdana, sans-serif">')

    # background
    svg_parts.append(svg("rect", x=0, y=0, width=card_w, height=card_h, fill=BASE_PALETTE["bg"]))

    # main outline
    svg_parts.append(rounded_rect(5, 5, card_w - 10, card_h - 10, r=10,
                                   fill=None, stroke="#7546C8", stroke_w=2))

    # motif area (top 40%)
    motif_w = card_w - 20
    motif_h = (card_h - 20) * 0.4
    motif_x, motif_y = 10, 10

    # Draw motif based on name
    motif_funcs = {
        "hooded-shadow": draw_hooded_shadow,
        "spiderweb": draw_spiderweb,
        "antennae": draw_antennae,
        "skull-binary": draw_skull_binary,
        "crystal-ball": draw_crystal_ball,
        "web-pattern": draw_web_pattern,
        "evidence": draw_evidence,
        "geometric-pattern": draw_geometric_pattern,
    }
    fn = motif_funcs.get(motif_name, lambda *a: "")
    motif_svg = fn(motif_x, motif_y, motif_w, motif_h, accent)
    if motif_svg:
        svg_parts.append(motif_svg)

    # speech bubble at bottom
    sb_y = motif_y + motif_h + 8
    svg_parts.append(speech_bubble(10, sb_y, card_w - 20, 40, bubble_text, fill=accent))

    # name + title
    name_y = sb_y + 40 + 6
    svg_parts.append(text(15, name_y, handle, 16, accent, font_weight="bold", text_anchor="start"))
    title_y = name_y + 18
    svg_parts.append(text(15, title_y, title, 11, "#A78BFA", font_weight="normal", text_anchor="start"))

    # specialities & years
    spec_y = title_y + 16
    svg_parts.append(text(15, spec_y, specialties, 9, "#7546C8", font_weight="normal", text_anchor="start"))
    years_y = spec_y + 14
    svg_parts.append(text(15, years_y, f"CTF {ctf_years}+", 9, "#7546C8", font_weight="normal", text_anchor="start"))

    # Accent stripe bottom
    svg_parts.append(svg("rect", x=0, y=card_h - 5, width=card_w, height=5, fill=accent))

    # Halftone bottom texture
    svg_parts.append(svg("rect", x=0, y=card_h - 30, width=card_w, height=30, fill="#7546C8"))
    # halftone pattern as circles
    for y in range(0, 30, 8):
        for x in range(0, card_w, 8):
            svg_parts.append(f'<circle cx="{x + 4}" cy="{y + 4}" r="2" fill="#7546C8" />')

    svg_parts.append("</svg>")
    return "\n".join(svg_parts)


# ── Cover page ────────────────────────────────────────────────────────────────

def build_cover(width=600, height=350):
    """Generate cover SVG with all 8 heroes."""
    parts = []
    # SVG root
    parts.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" font-family="Verdana, sans-serif">')
    # background
    parts.append(svg("rect", x=0, y=0, width=width, height=height, fill=BASE_PALETTE["bg"]))
    # title banner
    parts.append(svg("rect", x=0, y=0, width=width, height=50, fill="#171126"))
    # tagline
    parts.append(text(20, 75, "Beyond the visible. Beyond the known.", 14, "#A78BFA"))

    # arrange members in an arc
    n = len(MEMBERS)
    radius = 80
    center_x, center_y = width / 2, height / 2 + 20
    start_angle = -60

    # We need math imported at module level or passed in
    global math
    import math

    for i, m in enumerate(MEMBERS):
        handle, title, role, specialties, ctf_years, speech_bubble, accent, motif_name = m
        angle = start_angle + i * (130 / (n - 1)) if n > 1 else 0
        ax = center_x + radius * math.cos(math.pi * angle / 180)
        ay = center_y + radius * math.sin(math.pi * angle / 180)

        card_w_inner, card_h_inner = 110, 150
        # card outline
        parts.append(rounded_rect(ax - card_w_inner/2, ay - card_h_inner/2,
                                   card_w_inner, card_h_inner, r=6,
                                   fill="#090713", stroke=accent, stroke_w=2))
        # motif
        motif_funcs = {
            "hooded-shadow": draw_hooded_shadow,
            "spiderweb": draw_spiderweb,
            "antennae": draw_antennae,
            "skull-binary": draw_skull_binary,
            "crystal-ball": draw_crystal_ball,
            "web-pattern": draw_web_pattern,
            "evidence": draw_evidence,
            "geometric-pattern": draw_geometric_pattern,
        }
        fn = motif_funcs.get(motif_name, lambda *a: "")
        # scale motif for cover
        motif_svg = fn(ax - 50, ay - 30, 100, 80, accent)
        if motif_svg:
            parts.append(motif_svg)
        # speech bubble fragment
        sb_y = ay + 45
        parts.append(svg("rect", x=ax - 30, y=sb_y, width=60, height=25, rx=4, fill=accent))
        # handle label
        parts.append(text(ax, sb_y + 18, handle, 10, accent, font_weight="bold",
                         text_anchor="middle"))

    # bottom caption
    parts.append(text(20, height - 20, "MoonlitCipher Collective", 12, "#7546C8"))

    parts.append("</svg>")
    return "\n".join(parts)


# ── 4-panel story ─────────────────────────────────────────────────────────────

def build_story():
    """Generate the 4-panel story SVG."""
    panel_w, panel_h = 350, 240
    width = panel_w * 4
    height = panel_h
    parts = []
    # SVG root
    parts.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" font-family="Verdana, sans-serif">')
    parts.append(svg("rect", x=0, y=0, width=width, height=height, fill=BASE_PALETTE["bg"]))
    parts.append(svg("rect", x=0, y=0, width=width, height=height, fill="none"))

    phases = ["locked", "assemble", "skills", "captured"]
    outline = "#7546C8"

    for idx, phase in enumerate(phases):
        px = idx * panel_w

# panel outline
        parts.append(rounded_rect(px + 20, 20, panel_w - 40, panel_h - 40, r=10,
                                   fill=None, stroke=outline, stroke_w=2))

        if phase == "locked":
            parts.append(text(panel_w / 2 + px, panel_h / 2, "🔒 LOCKED", 60, "#FFD93D",
                             text_anchor="middle", font_weight="bold"))
            parts.append(text(panel_w / 2 + px, panel_h / 2 + 40, "The flag is sealed", 16,
                             "#7546C8", text_anchor="middle"))

        elif phase == "assemble":
            parts.append(text(panel_w / 2 + px, 40, "The Team Assembles", 20, "#FFD93D",
                             text_anchor="middle", font_weight="bold"))
            # member silhouettes in a row
            n = len(MEMBERS)
            gap = (panel_w - 60 - 80 * n) / (n + 1) if n > 1 else 0
            for i, m in enumerate(MEMBERS):
                handle = m[0]
                x = 30 + gap + i * (80 + gap) + px
                # mini card
                parts.append(rounded_rect(x + 5, panel_h/2 + 20, 50, 80, r=4, fill="#E74C3C"))
                parts.append(text(x + 25, panel_h/2 + 95, handle[:2], 9, "#F4F0FF",
                                 text_anchor="center"))

        elif phase == "skills":
            parts.append(text(panel_w / 2 + px, 40, "Each Uses a Skill", 20, "#FFD93D",
                             text_anchor="middle", font_weight="bold"))
            skills = ["FOR", "CRYPTO", "WEB", "PWN", "FOR", "CRYPTO", "OSINT", "MISC"]
            for i, skill in enumerate(skills[:n]):
                x = 30 + i * (panel_w - 60) / n + px
                parts.append(rounded_rect(x + 5, panel_h/2 - 10, 40, 20, r=3, fill="#9B59B6"))
                parts.append(text(x + 25, panel_h/2, skill, 8, "#F4F0FF",
                                 text_anchor="center"))

        elif phase == "captured":
            parts.append(text(panel_w / 2 + px, panel_h / 2 - 40, "Flag Captured! ✓", 24, "#2ECC71",
                             text_anchor="middle", font_weight="bold"))
            parts.append(text(panel_w / 2 + px, panel_h / 2 + 20, "The code broke.", 16,
                             "#7546C8", text_anchor="middle"))

    parts.append("</svg>")
    return "\n".join(parts)


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    # ── 1. Individual member cards ──────────────────────────────────────
    motif_funcs = {
        "hooded-shadow": draw_hooded_shadow,
        "spiderweb": draw_spiderweb,
        "antennae": draw_antennae,
        "skull-binary": draw_skull_binary,
        "crystal-ball": draw_crystal_ball,
        "web-pattern": draw_web_pattern,
        "evidence": draw_evidence,
        "geometric-pattern": draw_geometric_pattern,
    }

    for i, m in enumerate(MEMBERS):
        handle, title, role, specialties, ctf_years, speech_bubble, accent, motif_name = m
        svg_content = build_member_card(handle, title, role, specialties, ctf_years,
                                        speech_bubble, accent, motif_name)
        # handle @ in filename
        fname = f"assets/comic/cards/{handle.replace('@', 'at')}.svg"
        with open(fname, "w") as f:
            f.write(svg_content)
        print(f"Wrote {fname}")

    # ── 2. Cover page ───────────────────────────────────────────────────
    cover_svg = build_cover()
    with open("assets/comic/cover.svg", "w") as f:
        f.write(cover_svg)
    print("Wrote assets/comic/cover.svg")

    # ── 3. 4-panel story ────────────────────────────────────────────────
    story_svg = build_story()
    with open("assets/comic/story.svg", "w") as f:
        f.write(story_svg)
    print("Wrote assets/comic/story.svg")

    print("\nBuild complete.")


if __name__ == "__main__":
    main()