#!/usr/bin/env python3
"""Draw labeled WebP placeholders. Not product photography."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "img"
FONT_PATH = "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc"
INK = (28, 25, 22)
GREEN = (26, 60, 50)
CREAM = (243, 239, 230)
SEAL = (140, 47, 42)


def font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_PATH, size, index=0)


def draw_card(path: Path, size: tuple[int, int], lines: list[tuple[str, int]]) -> None:
    image = Image.new("RGB", size, GREEN)
    draw = ImageDraw.Draw(image)
    margin = max(18, size[0] // 40)
    draw.rectangle(
        (margin, margin, size[0] - margin - 1, size[1] - margin - 1),
        fill=CREAM,
        outline=GREEN,
        width=max(2, size[0] // 400),
    )
    y = margin + size[1] * 0.16
    for text, px in lines:
        face = font(px)
        bbox = draw.textbbox((0, 0), text, font=face)
        width = bbox[2] - bbox[0]
        x = (size[0] - width) / 2
        color = SEAL if "PENDING" in text or "待" in text else INK
        draw.text((x, y), text, font=face, fill=color)
        y += px * 1.45
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, "WEBP", quality=80, method=6)
    print(f"wrote {path.relative_to(ROOT)} ({path.stat().st_size} bytes)")


def main() -> None:
    draw_card(
        OUT / "og-default.webp",
        (1200, 630),
        [
            ("FUNSTOCK", 84),
            ("OG IMAGE PLACEHOLDER", 36),
            ("素材待客戶提供", 42),
            ("Not a product photo", 28),
        ],
    )
    draw_card(
        OUT / "placeholder-wide.webp",
        (1600, 900),
        [
            ("FUNSTOCK", 92),
            ("CONTENT PENDING", 40),
            ("素材待客戶提供", 48),
            ("Not a product photo", 32),
        ],
    )
    draw_card(
        OUT / "placeholder-card.webp",
        (800, 520),
        [
            ("FUNSTOCK", 64),
            ("CASE SLOT", 32),
            ("素材待客戶提供", 36),
            ("Content pending client", 24),
        ],
    )


if __name__ == "__main__":
    main()
