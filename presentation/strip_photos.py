"""
Replace the random Sebastian Bennett person-photos in the Canva template
with project-relevant images (our screenshots) or a neutral abstract block.

Run from project root, AFTER edit_template.py:
    python presentation/strip_photos.py
"""
from __future__ import annotations

import io
import shutil
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent
INPUT = ROOT / "Sentinel_AI_Slides_v2.pptx"
OUTPUT = ROOT / "Sentinel_AI_Slides_v3.pptx"
SHOTS = ROOT / "screenshots"


def make_neutral_abstract(w: int = 1600, h: int = 1200) -> bytes:
    """
    Generate a soft forest-green-to-cream abstract gradient.
    Returned as raw JPEG bytes.
    """
    img = Image.new("RGB", (w, h), (255, 244, 218))  # cream
    draw = ImageDraw.Draw(img)

    # Soft forest blob
    forest = (55, 109, 80)
    # Several translucent circles for organic gradient feel
    overlay = Image.new("RGBA", (w, h), (255, 244, 218, 0))
    od = ImageDraw.Draw(overlay)
    od.ellipse([-w * 0.3, -h * 0.4, w * 0.7, h * 0.8], fill=forest + (110,))
    od.ellipse([w * 0.35, h * 0.2, w * 1.4, h * 1.2], fill=(184, 80, 66, 80))  # warm
    od.ellipse([w * 0.1, h * 0.5, w * 0.6, h * 1.1], fill=(212, 160, 23, 60))  # gold

    overlay = overlay.filter(ImageFilter.GaussianBlur(radius=120))
    img.paste(overlay, (0, 0), overlay)

    # Subtle grain
    img = img.filter(ImageFilter.SMOOTH_MORE)

    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=85)
    return buf.getvalue()


def screenshot_to_jpeg_bytes(path: Path, max_w: int = 2000) -> bytes:
    """Convert a PNG screenshot to JPEG bytes (smaller file size)."""
    img = Image.open(path).convert("RGB")
    if img.width > max_w:
        ratio = max_w / img.width
        img = img.resize((max_w, int(img.height * ratio)), Image.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=88)
    return buf.getvalue()


def main() -> None:
    if not INPUT.exists():
        raise FileNotFoundError(f"{INPUT} not found — run edit_template.py first")

    # Build replacement bytes
    neutral = make_neutral_abstract()

    ablation_jpg = screenshot_to_jpeg_bytes(SHOTS / "ablation_chart.png") \
        if (SHOTS / "ablation_chart.png").exists() else neutral
    kaggle_jpg = screenshot_to_jpeg_bytes(SHOTS / "kaggle_leaderboard.png") \
        if (SHOTS / "kaggle_leaderboard.png").exists() else neutral
    masked_jpg = screenshot_to_jpeg_bytes(SHOTS / "masked_distress_demo.png") \
        if (SHOTS / "masked_distress_demo.png").exists() else neutral

    # Map of media filename -> replacement bytes
    replacements: dict[str, bytes] = {
        # Slides 2, 4, 5, 6, 7, 10 — neutral abstract block
        "ppt/media/image5.jpeg":  neutral,  # slide 2
        "ppt/media/image9.jpeg":  neutral,  # slide 4
        "ppt/media/image12.jpeg": neutral,  # slide 5
        "ppt/media/image13.jpeg": neutral,  # slide 6
        "ppt/media/image14.jpeg": neutral,  # slide 6
        "ppt/media/image15.jpeg": neutral,  # slide 7
        "ppt/media/image16.jpeg": neutral,  # slide 7
        "ppt/media/image25.jpeg": neutral,  # slide 10

        # Slide 9 (Conclusion) — three project screenshots in the photo slots
        "ppt/media/image22.jpeg": kaggle_jpg,  # top-right large slot
        "ppt/media/image23.jpeg": ablation_jpg,  # bottom-left smaller slot
        "ppt/media/image24.jpeg": masked_jpg,    # bottom-right smaller slot
    }

    # Stream-copy the zip, replacing only the targeted media entries
    with zipfile.ZipFile(INPUT, "r") as zin, \
         zipfile.ZipFile(OUTPUT, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.namelist():
            data = zin.read(item)
            if item in replacements:
                data = replacements[item]
                print(f"  replaced {item} ({len(data):,} bytes)")
            zout.writestr(item, data)

    print(f"\nWrote {OUTPUT} ({OUTPUT.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
