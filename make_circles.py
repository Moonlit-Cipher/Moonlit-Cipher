"""Run from the profile folder: pip install pillow && python make_circles.py"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps
readme = Path("README.md"); text = readme.read_text(encoding="utf-8")
for p in list(Path("assets/avatars").iterdir()):
    if p.suffix.lower() not in {".png",".jpg",".jpeg"} or p.stem.endswith("-circle"): continue
    im = ImageOps.fit(Image.open(p).convert("RGBA"), (600,600))
    mask = Image.new("L",(600,600),0); ImageDraw.Draw(mask).ellipse((0,0,599,599),fill=255)
    im.putalpha(mask)
    ImageDraw.Draw(im).ellipse((4,4,595,595),outline=(184,154,90,255),width=8)
    new = p.with_name(p.stem+"-circle.png"); im.save(new)
    text = text.replace(p.as_posix(), new.as_posix())
readme.write_text(text, encoding="utf-8")
