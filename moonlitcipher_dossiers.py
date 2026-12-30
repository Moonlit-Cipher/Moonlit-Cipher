#!/usr/bin/env python3
"""
MoonlitCipher — Celestial Character Dossier generator
Creates eight refined 1600x760 PNG dossier illustrations from the existing
portrait URLs. Run: python moonlitcipher_dossiers.py

Requirements:
    python -m pip install pillow requests
"""

from io import BytesIO
from pathlib import Path
import math
import requests
from PIL import Image, ImageDraw, ImageFont, ImageOps

OUT = Path("moonlitcipher-dossiers")
OUT.mkdir(exist_ok=True)

W, H = 1600, 760
PURPLE = (112, 65, 176)
LILAC = (170, 137, 222)
INK = (30, 20, 48)
PAPER = (247, 243, 231)
GOLD = (207, 183, 119)
SILVER = (221, 218, 236)

MEMBERS = [
    dict(slug="001-tracehanami", record="RECORD 001  /  FOUNDING MEMBER",
         username="TRACEHANAMI", real="JESVIN BRUCE J",
         epithet="The Shadow Strategist", role="Founder & Team Leader",
         experience="03 YEARS  ·  CTF",
         skills=["DIGITAL FORENSICS", "ICS"],
         url="https://i.pinimg.com/736x/06/b8/61/06b861cfa976eddd3b1a491d31cc3afb.jpg",
         alt="Shikamaru Nara", side="right",
         github="https://github.com/TraceHanami"),
    dict(slug="002-nova", record="RECORD 002  /  ACTIVE MEMBER",
         username="NOV@", real="JERISHA FLAVIO F",
         epithet="The Cipher Weaver", role="Active Member",
         experience="02 YEARS  ·  CTF",
         skills=["CRYPTOGRAPHY", "MISCELLANEOUS"],
         url="https://so1.360tres.com/t01e5c5bb390ba85bc3.png",
         alt="Mikoto Uchiha", side="left"),
    dict(slug="003-zer0log0n", record="RECORD 003  /  ACTIVE MEMBER",
         username="ZER0LOG0N", real="SANTHOSH KUMAR S",
         epithet="The Signal Seeker", role="Active Member",
         experience="03 YEARS  ·  CTF",
         skills=["WEB EXPLOITATION", "WEB3 EXPLOITATION", "OSINT"],
         url="https://image.zeta-ai.io/profile-image/08430a38-7cb1-4e8b-9f9b-704323ddc7c3/390206e3-09e0-4aba-8286-1e8481472d63/8cbc07bc-c8ef-4b85-9d0f-05dd8f2363e5.jpeg?f=webp&q=75&w=3840",
         alt="L Lawliet", side="right"),
    dict(slug="004-whatever", record="RECORD 004  /  ACTIVE MEMBER",
         username="WHATEVER", real="ASUWATH KUMARESH V",
         epithet="The Binary Breaker", role="Active Member",
         experience="03 YEARS  ·  CTF",
         skills=["BINARY EXPLOITATION (PWN)", "REVERSE ENGINEERING"],
         url="https://distribution.faceit-cdn.net/images/5731ead6-6212-41b9-9294-f885ab0fe252.jpg",
         alt="Levi Ackerman", side="left"),
    dict(slug="005-blackfairy", record="RECORD 005  /  ACTIVE MEMBER",
         username="BLACKFAIRY", real="DEVI K",
         epithet="The Cryptic Seer", role="Active Member",
         experience="02 YEARS  ·  CTF",
         skills=["CRYPTOGRAPHY", "OSINT", "MISCELLANEOUS"],
         url="https://depor.com/resizer/v2/PSPHRAHWBFEJHNKTSO4MHRNKFI.jpg?auth=ee0e8ebbb3116030229f704ab3d242b09e908c38c686c92e7ebfada3ac6cf779&height=1200&quality=90&smart=true&width=1200",
         alt="Nezuko Kamado", side="right"),
    dict(slug="006-cybernova", record="RECORD 006  /  ACTIVE MEMBER",
         username="CYBERNOVA", real="MANTRAA K",
         epithet="The Web Pathfinder", role="Active Member",
         experience="01 YEAR  ·  CTF",
         skills=["WEB EXPLOITATION", "MISCELLANEOUS"],
         url="https://i.pinimg.com/originals/7f/39/5f/7f395f7351730d543af33f2085b15858.png",
         alt="Rukia Kuchiki", side="left"),
    dict(slug="007-stark", record="RECORD 007  /  ACTIVE MEMBER",
         username="STARK", real="JEEVITH V",
         epithet="The Evidence Keeper", role="Active Member",
         experience="01 YEAR  ·  CTF",
         skills=["DIGITAL FORENSICS", "CRYPTOGRAPHY"],
         url="https://www.looper.com/img/gallery/hunter-x-hunter-fans-sound-off-about-why-killua-is-the-star-of-the-show/l-intro-1667494654.jpg",
         alt="Killua Zoldyck", side="right"),
    dict(slug="008-dhars", record="RECORD 008  /  ACTIVE MEMBER",
         username="DHARS", real="DHARSHINI L",
         epithet="The Pattern Seeker", role="Active Member",
         experience="01 YEAR  ·  CTF",
         skills=["MISCELLANEOUS", "CRYPTOGRAPHY"],
         url="https://images.coolpfp.com/mikasa-ackerman-pfp-10.png",
         alt="Mikasa Ackerman", side="left"),
]

def font(size, bold=False, family="sans", italic=False):
    """Choose a real type family so headings, names and metadata have contrast."""
    if family == "serif":
        names = (["DejaVuSerif-BoldItalic.ttf", "DejaVuSerif-Italic.ttf"] if italic and bold else
                 ["DejaVuSerif-Italic.ttf", "LiberationSerif-Italic.ttf"] if italic else
                 ["DejaVuSerif-Bold.ttf", "LiberationSerif-Bold.ttf"] if bold else
                 ["DejaVuSerif.ttf", "LiberationSerif-Regular.ttf"])
    else:
        names = (["DejaVuSans-BoldOblique.ttf", "LiberationSans-BoldItalic.ttf"] if italic and bold else
                 ["DejaVuSans-Oblique.ttf", "LiberationSans-Italic.ttf"] if italic else
                 ["DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"] if bold else
                 ["DejaVuSans.ttf", "LiberationSans-Regular.ttf"])
    roots = [Path("/usr/share/fonts/truetype/dejavu"),
             Path("/usr/share/fonts/truetype/liberation2"),
             Path("/usr/share/fonts/TTF")]
    for root in roots:
        for name in names:
            p = root / name
            if p.exists():
                return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()

def fit_font(draw, text, max_width, size, bold=True, family="serif"):
    while size > 20:
        f = font(size, bold=bold, family=family)
        if draw.textbbox((0, 0), text, font=f)[2] <= max_width:
            return f
        size -= 1
    return font(size, bold=bold, family=family)

def tracked_text(draw, xy, text, fnt, fill, tracking=2):
    x, y = xy
    for char in text:
        draw.text((x, y), char, font=fnt, fill=fill)
        x += draw.textlength(char, font=fnt) + tracking
    return x

def get_portrait(url):
    r = requests.get(url, timeout=35, headers={"User-Agent": "Mozilla/5.0"})
    r.raise_for_status()
    im = Image.open(BytesIO(r.content)).convert("RGB")
    return im

def star(draw, x, y, radius=7, fill=(230, 211, 255)):
    draw.line((x-radius, y, x+radius, y), fill=fill, width=2)
    draw.line((x, y-radius, x, y+radius), fill=fill, width=2)
    draw.ellipse((x-2, y-2, x+2, y+2), fill=fill)

def make_card(m, portrait):
    im = Image.new("RGB", (W, H), (18, 15, 34))
    d = ImageDraw.Draw(im)

    # Faceted violet background
    d.rectangle((0, 105, W, H-45), fill=(76, 43, 121))
    step = 115
    for y in range(105, H-45, 100):
        for x in range(0, W, step):
            flip = ((x // step) + (y // 100)) % 2
            pts = [(x, y), (x+step, y), (x+step//2, y+100)]
            color = (91, 56, 145) if flip else (111, 75, 164)
            d.polygon(pts, fill=color)
            d.line(pts + [pts[0]], fill=(133, 99, 181), width=1)

    # Header strip and tiny celestial stars
    d.rectangle((0, 0, W, 105), fill=(8, 8, 16))
    for x, y in [(65,38),(180,70),(365,24),(790,55),(1010,30),(1450,60),(1530,25)]:
        star(d, x, y, 6)
    # Header ribbon
    d.rounded_rectangle((W//2-230, 17, W//2+230, 91), radius=18,
                        fill=(16, 12, 28), outline=GOLD, width=3)
    d.text((W//2, 54), "C E L E S T I A L   A R C H I V E", font=font(15, True),
           fill=PAPER, anchor="mm")

    # Portrait crop, equal visual frame
    portrait_box = (910, 90, 1530, 715) if m["side"] == "right" else (70, 90, 690, 715)
    px1, py1, px2, py2 = portrait_box
    crop = ImageOps.fit(portrait, (px2-px1, py2-py1), method=Image.Resampling.LANCZOS,
                        centering=(0.5, 0.38))
    # portrait framed with double silver/violet border
    d.rounded_rectangle((px1-13, py1-13, px2+13, py2+13), radius=24,
                        fill=(22, 15, 39), outline=SILVER, width=5)
    d.rounded_rectangle((px1-5, py1-5, px2+5, py2+5), radius=20,
                        outline=GOLD, width=2)
    im.paste(crop, (px1, py1))
    d = ImageDraw.Draw(im)

    # Ornamental paper panel, opposite portrait
    if m["side"] == "right":
        panel = (65, 155, 1035, 660)
    else:
        panel = (565, 155, 1535, 660)

    x1, y1, x2, y2 = panel
    # shadow + outer frame + paper
    d.rounded_rectangle((x1+12, y1+12, x2+12, y2+12), radius=20, fill=(24, 14, 39))
    d.rounded_rectangle(panel, radius=20, fill=(22, 15, 39), outline=(25, 17, 39), width=8)
    inner = (x1+13, y1+13, x2-13, y2-13)
    d.rounded_rectangle(inner, radius=13, fill=PAPER, outline=GOLD, width=4)
    d.rounded_rectangle((x1+24,y1+24,x2-24,y2-24), radius=9, outline=(125,94,147), width=2)

    # Editorial typography: metadata, display name, epithet and structured facts.
    tx = x1 + 48
    content_right = x2 - 48
    content_width = content_right - tx
    tracked_text(d, (tx, y1 + 31), m["record"], font(13, bold=True),
                 (111, 91, 128), tracking=1.35)

    # The callsign is the hero; use a serif display face rather than another sans line.
    name_y = y1 + 83
    name_font = fit_font(d, m["username"], content_width, 55, bold=True, family="serif")
    d.text((tx - 2, name_y), m["username"], font=name_font, fill=(91, 57, 137),
           stroke_width=0)
    name_box = d.textbbox((tx - 2, name_y), m["username"], font=name_font)
    real_y = name_box[3] + 5
    tracked_text(d, (tx + 1, real_y), m["real"], font(13, bold=True),
                 (76, 67, 79), tracking=2.1)

    epithet_y = real_y + 40
    d.text((tx, epithet_y), m["epithet"], font=font(27, family="serif", italic=True),
           fill=(128, 78, 132))
    # Small ornamental flourish and a fine divider.
    flourish_y = epithet_y + 50
    d.line((tx, flourish_y, content_right, flourish_y), fill=(190, 176, 145), width=2)
    mid = (tx + content_right) // 2
    d.polygon([(mid, flourish_y-6), (mid+6, flourish_y),
               (mid, flourish_y+6), (mid-6, flourish_y)], fill=(157, 119, 174))

    # Two information plaques replace the old form-like label/value rows.
    info_y = flourish_y + 25
    gap = 16
    col_w = (content_width - gap) // 2
    plaque_h = 90
    for px, label, value, accent in [
        (tx, "APPOINTMENT", m["role"], (111, 77, 139)),
        (tx + col_w + gap, "FIELD EXPERIENCE", m["experience"], (145, 111, 73)),
    ]:
        d.rounded_rectangle((px, info_y, px + col_w, info_y + plaque_h),
                            radius=10, fill=(239, 233, 218), outline=(211, 199, 174), width=1)
        tracked_text(d, (px + 13, info_y + 14), label, font(10, bold=True), accent, tracking=1.0)
        value_font = fit_font(d, value, col_w - 26, 16, bold=True, family="sans")
        d.text((px + 13, info_y + 45), value, font=value_font, fill=(43, 34, 54))

    # Specialisations are individual engraved-looking tags, not a plain bullet list.
    skill_y = info_y + plaque_h + 27
    tracked_text(d, (tx, skill_y), "DISCIPLINES", font(11, bold=True),
                 (111, 79, 122), tracking=1.8)
    skill_y += 31
    gap_x = 10
    pill_x = tx
    pill_y = skill_y
    for skill in m["skills"][:3]:
        sf = font(12, bold=True)
        tw = d.textlength(skill, font=sf)
        pill_w = int(tw + 30)
        if pill_x + pill_w > content_right:
            pill_x = tx
            pill_y += 37
        d.rounded_rectangle((pill_x, pill_y, pill_x + pill_w, pill_y + 34),
                            radius=14, fill=(232, 224, 239), outline=(169, 145, 185), width=1)
        d.ellipse((pill_x + 10, pill_y + 14, pill_x + 16, pill_y + 20), fill=(133, 94, 157))
        d.text((pill_x + 22, pill_y + 10), skill, font=sf, fill=(65, 49, 78))
        pill_x += pill_w + gap_x

    # bottom signature
    d.line((65, 716, W-65, 716), fill=(151, 126, 185), width=2)
    d.text((W//2, 738), "MOONLITCIPHER  ·  BEYOND THE VISIBLE. BEYOND THE KNOWN.",
           font=font(14, True), fill=(220, 211, 237), anchor="mm")

    return im

def main():
    readme_lines = [
        '<div align="center">',
        '',
        '## ✦ THE CELESTIAL ARCHIVE ✦',
        '**MOONLITCIPHER · PERSONNEL REGISTRY**',
        '<sub>EIGHT IDENTITIES · ONE CONSTELLATION</sub>',
        '',
        '</div>',
        ''
    ]
    for m in MEMBERS:
        try:
            portrait = get_portrait(m["url"])
            card = make_card(m, portrait)
            filename = m["slug"] + ".png"
            card.save(OUT / filename, optimize=True)
            readme_lines += [
                f'<p align="center"><img src="assets/character-dossiers/{filename}" width="100%" alt="{m["username"]} character dossier"/></p>',
                ''
            ]
            print(f"Created {OUT / filename}")
        except Exception as e:
            print(f"FAILED {m['username']}: {e}")
    readme_lines += [
        '<div align="center">',
        '**✦ EIGHT IDENTITIES. ONE CONSTELLATION. ✦**',
        '',
        '*Different minds. Different disciplines. One pursuit.*',
        '',
        '</div>'
    ]
    (OUT / "README-snippet.md").write_text("\n".join(readme_lines), encoding="utf-8")
    print(f"\nREADME snippet: {OUT / 'README-snippet.md'}")
    print("Copy the eight PNG files into your repository at assets/character-dossiers/.")

if __name__ == "__main__":
    main()
