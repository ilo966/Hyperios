#!/usr/bin/env python3
"""Build a starter MIUI icon-theme MTZ with original, simple artwork."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from PIL import Image, ImageDraw, ImageFont
import io

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dist"
SIZE = 192

APPS = {
    "com.android.dialer": ("Phone", "#28C76F", "P"),
    "com.android.contacts": ("Contacts", "#20A4F3", "C"),
    "com.android.mms": ("Messages", "#2698F5", "M"),
    "com.android.settings": ("Settings", "#7D8795", "S"),
    "com.android.camera": ("Camera", "#505B6B", "C"),
    "com.miui.gallery": ("Gallery", "#F59E0B", "G"),
    "com.android.chrome": ("Chrome", "#4285F4", "C"),
    "com.google.android.youtube": ("YouTube", "#F04438", "▶"),
    "com.android.vending": ("Play Store", "#20A779", "▶"),
    "com.google.android.gm": ("Gmail", "#EA4335", "M"),
    "com.google.android.apps.maps": ("Maps", "#34A853", "⌖"),
    "com.google.android.apps.photos": ("Photos", "#4285F4", "✿"),
    "com.whatsapp": ("WhatsApp", "#20B96B", "W"),
    "com.instagram.android": ("Instagram", "#C044A0", "I"),
    "com.zhiliaoapp.musically": ("TikTok", "#252525", "♪"),
    "org.telegram.messenger": ("Telegram", "#269BD8", "➤"),
    "com.discord": ("Discord", "#5865F2", "D"),
    "com.spotify.music": ("Spotify", "#1DB954", "≋"),
    "com.google.android.documentsui": ("Files", "#F4B400", "F"),
}

def font(size):
    for path in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                 "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf"):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            pass
    return ImageFont.load_default()

def icon(color, glyph):
    image = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((7, 7, SIZE-7, SIZE-7), radius=43, fill=color)
    draw.rounded_rectangle((7, 7, SIZE-7, 93), radius=43, fill=(255,255,255,24))
    f = font(82 if len(glyph) == 1 else 65)
    box = draw.textbbox((0, 0), glyph, font=f)
    x = (SIZE - (box[2] - box[0])) / 2 - box[0]
    y = (SIZE - (box[3] - box[1])) / 2 - box[1] - 4
    draw.text((x, y), glyph, font=f, fill="white")
    return image

def build():
    OUT.mkdir(exist_ok=True)
    inner = io.BytesIO()
    with ZipFile(inner, "w", ZIP_DEFLATED) as archive:
        for package, (_, color, glyph) in APPS.items():
            data = io.BytesIO()
            icon(color, glyph).save(data, format="PNG", optimize=True)
            archive.writestr(f"res/drawable-xxhdpi/{package}.png", data.getvalue())

    description = """<?xml version="1.0" encoding="UTF-8"?>
<MIUITheme>
  <title>Hyperios</title>
  <description>Classic iOS-inspired icons. Solid colors, no Liquid Glass.</description>
  <author>ilo966</author>
  <version>1</version>
  <uiVersion>14</uiVersion>
</MIUITheme>
"""
    preview = Image.new("RGB", (720, 420), "#10131B")
    draw = ImageDraw.Draw(preview)
    draw.text((28, 24), "HYPERIOS", font=font(34), fill="white")
    draw.text((30, 70), "Classic icons  |  No Liquid Glass", font=font(18), fill="#C8D0DF")
    for index, (_, (label, color, glyph)) in enumerate(APPS.items()):
        x = 30 + (index % 6) * 112
        y = 125 + (index // 6) * 112
        small = icon(color, glyph).resize((82, 82), Image.Resampling.LANCZOS)
        preview.paste(small, (x, y), small)
    preview_data = io.BytesIO()
    preview.save(preview_data, format="JPEG", quality=90)

    target = OUT / "Hyperios.mtz"
    with ZipFile(target, "w", ZIP_DEFLATED) as mtz:
        mtz.writestr("description.xml", description.encode("utf-8"))
        mtz.writestr("icons", inner.getvalue())
        mtz.writestr("preview/preview_icons_0.jpg", preview_data.getvalue())
    print(f"Built {target} with {len(APPS)} icon mappings")

if __name__ == "__main__":
    build()
