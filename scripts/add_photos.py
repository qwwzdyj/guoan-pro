"""Overlay event photos onto AI-generated slides in matching Fluent glass-card style.

Configure via env vars:
  GUOAN_PHOTO_DIR  -- directory of source photos, named NN_*.jpg|png (NN = 2-digit id)
  GUOAN_SLIDE_DIR  -- directory of slide-NN.png images to be composited
"""
import os
from PIL import Image, ImageDraw, ImageFilter
from pathlib import Path

PHOTO_DIR = Path(os.environ.get("GUOAN_PHOTO_DIR", "./photos"))
SLIDE_DIR = Path(os.environ.get("GUOAN_SLIDE_DIR", "./slides"))

PHOTOS = {n.split("_")[0]: n for n in (p.name for p in PHOTO_DIR.iterdir())
          if n.endswith((".jpg", ".png")) and n[:2].isdigit()}


def load_photo(num: str) -> Image.Image:
    key = num.zfill(2)
    return Image.open(PHOTO_DIR / PHOTOS[key]).convert("RGB")


def cover_crop(img: Image.Image, w: int, h: int) -> Image.Image:
    iw, ih = img.size
    target = w / h
    src = iw / ih
    if src > target:
        new_w = int(ih * target)
        x0 = (iw - new_w) // 2
        img = img.crop((x0, 0, x0 + new_w, ih))
    else:
        new_h = int(iw / target)
        y0 = (ih - new_h) // 2
        img = img.crop((0, y0, iw, y0 + new_h))
    return img.resize((w, h), Image.LANCZOS)


def draw_photo_card(canvas: Image.Image, photo_num: str, x: int, y: int, w: int, h: int,
                    radius: int = 18, shadow_alpha: int = 110):
    img = load_photo(photo_num)
    img = cover_crop(img, w, h)
    # mask
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w, h], radius=radius, fill=255)
    photo_rgba = img.convert("RGBA")
    photo_rgba.putalpha(mask)

    # shadow
    sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle(
        [x + 4, y + 10, x + w + 4, y + h + 10], radius=radius,
        fill=(20, 40, 90, shadow_alpha),
    )
    sh = sh.filter(ImageFilter.GaussianBlur(12))
    canvas.alpha_composite(sh)

    # backdrop white card (slight padding for "frame" look)
    pad = 6
    bg_card = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    bgm = Image.new("L", bg_card.size, 0)
    ImageDraw.Draw(bgm).rounded_rectangle([0, 0, bg_card.size[0], bg_card.size[1]],
                                          radius=radius + 4, fill=255)
    bg_fill = Image.new("RGBA", bg_card.size, (255, 255, 255, 240))
    bg_fill.putalpha(bgm)
    canvas.alpha_composite(bg_fill, (x - pad, y - pad))

    # photo
    canvas.alpha_composite(photo_rgba, (x, y))

    # thin border highlight
    ImageDraw.Draw(canvas).rounded_rectangle(
        [x, y, x + w, y + h], radius=radius,
        outline=(255, 255, 255, 200), width=2,
    )


def open_slide(num: int) -> Image.Image:
    return Image.open(SLIDE_DIR / f"slide-{num:02d}.png").convert("RGBA")


def save_slide(canvas: Image.Image, num: int):
    out = SLIDE_DIR / f"slide-{num:02d}.png"
    # backup once (if no -photos-backup exists)
    bak = SLIDE_DIR / f"slide-{num:02d}-prephotos-backup.png"
    if not bak.exists():
        Image.open(out).save(bak, "PNG")
    canvas.convert("RGB").save(out, "PNG", optimize=True)
    print(f"  saved slide-{num:02d}.png")


# ============================================================================
# SLIDE 2 — Replace the left Q-mark/warning icon area with a 3-photo evidence collage
# ============================================================================
def slide_02():
    canvas = open_slide(2)
    # Available area on left: roughly x=80-700, y=130-1020
    # Layout: 1 large photo top, 2 smaller side-by-side below
    big_x, big_y, big_w, big_h = 88, 168, 620, 420
    sm_w, sm_h = 297, 280
    sm_y = big_y + big_h + 28
    draw_photo_card(canvas, "04", big_x, big_y, big_w, big_h, radius=22, shadow_alpha=130)
    draw_photo_card(canvas, "06", big_x, sm_y, sm_w, sm_h, radius=20)
    draw_photo_card(canvas, "11", big_x + sm_w + 26, sm_y, sm_w, sm_h, radius=20)
    save_slide(canvas, 2)


# ============================================================================
# SLIDE 3 — Add a small photo strip near top-right where decoration is
# ============================================================================
def slide_03():
    canvas = open_slide(3)
    # Replace the 3 right-side chart cards (预计销量下降 / 退货风险 / 滞销风险敞口图)
    # with 3 real photos. These cards span x=~1430-1970, y=~360-880, vertical stack.
    # 3 photos vertically stacked, each ~480x150
    photo_w, photo_h = 470, 145
    x = 1480
    ys = [385, 545, 700]
    photos = ["15", "19", "20"]
    for n, y in zip(photos, ys):
        draw_photo_card(canvas, n, x, y, photo_w, photo_h, radius=14, shadow_alpha=90)
    save_slide(canvas, 3)


# ============================================================================
# SLIDE 4 — Add a strip of 4 photos right under the title (between title and chain icons)
# ============================================================================
def slide_04():
    canvas = open_slide(4)
    # Place 4 photos in a horizontal strip between title and chain icons
    # Free zone: y=200-340 across the slide, but avoid 人物背书 card at x=1450-1950
    # Use x=80-1380 for 4 photos
    photo_w, photo_h = 280, 150
    gap = 26
    x0 = 100
    y0 = 188
    photos = ["01", "06", "14", "16"]
    for i, n in enumerate(photos):
        x = x0 + i * (photo_w + gap)
        draw_photo_card(canvas, n, x, y0, photo_w, photo_h, radius=14, shadow_alpha=80)
    save_slide(canvas, 4)


# ============================================================================
# SLIDE 5 — Add a small photo on each of 3 cards (current responses)
# ============================================================================
def slide_05():
    canvas = open_slide(5)
    # 3 cards horizontal: 市场抽检 / 一品一码 / 政府应对
    # Card x positions approximate: 80-700, 720-1340, 1360-1980
    # Cards span y=~150-820 (roughly)
    # Add a photo at the top of each card, replacing the 3D icon area
    photo_w, photo_h = 200, 140
    # Inside card top area
    cards_data = [
        ("24", 200, 200),   # 市场抽检 → 现场执法检测
        ("17", 820, 200),   # 一品一码 → 不泡水标语
        ("22", 1440, 200),  # 政府应对 → 官方通报
    ]
    for n, x, y in cards_data:
        draw_photo_card(canvas, n, x, y, photo_w, photo_h, radius=14, shadow_alpha=80)
    save_slide(canvas, 5)


# ============================================================================
# SLIDE 11 — Add 2 photos to the PIL-composed Minnan map slide
# ============================================================================
def slide_11():
    canvas = open_slide(11)
    # Slide is composed by my own script. The map is on left, 3 cards on right.
    # Cards are at x=1290, cards_w=690.
    # Below 3rd card and above bottom quote bar (y=1010): y ≈ 950-1000 only, too thin.
    # Better: put 2 small photos at the bottom of the LEFT panel (map area), above the quote bar
    # Map panel ends at y=990, quote bar starts at y=1010
    # Use space inside map panel at y=860-970 if available, OR at bottom strip
    #
    # Actually the map fills most of the panel. Better approach: put photos as small thumbs
    # at the bottom-right area of the map panel itself (overlapping the legend area
    # which is now visually unimportant since I have city pins).
    #
    # Position: small photos in lower-right corner of map panel
    # Map panel: x=70-1240, y=220-990
    # Bottom-right of panel: x=900-1230, y=820-970 → 2 photos side-by-side
    photo_w, photo_h = 200, 140
    y = 815
    draw_photo_card(canvas, "25", 720, y, photo_w, photo_h, radius=14, shadow_alpha=100)
    draw_photo_card(canvas, "27", 940, y, photo_w, photo_h, radius=14, shadow_alpha=100)
    save_slide(canvas, 11)


# ============================================================================
# SLIDE 12 — Add 1 photo to each side of left/right comparison
# ============================================================================
def slide_12():
    canvas = open_slide(12)
    # Left side: 冷链短板. Right side: 种植瓶颈.
    # Two card panels, with bottom area possibly free.
    # Position: small accent photo at bottom of each card
    photo_w, photo_h = 220, 150
    # left side bottom: x=80-940, y=~720
    # right side bottom: x=1040-1900, y=~720
    draw_photo_card(canvas, "12", 110, 720, photo_w, photo_h, radius=14, shadow_alpha=100)  # 漳州批发市场筐
    draw_photo_card(canvas, "03", 1720, 720, photo_w, photo_h, radius=14, shadow_alpha=100)  # 枝头杨梅
    save_slide(canvas, 12)


if __name__ == "__main__":
    for fn in (slide_02, slide_03, slide_04, slide_05, slide_11, slide_12):
        print(f"-- {fn.__name__} --")
        fn()
    print("Done. Run pptx rebuild next.")
