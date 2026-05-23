"""Compose slide-11 in Microsoft Fluent glass style:
- Take user's accurate Minnan map, recolor to Fluent palette
- Frame in deep glass panel, add glowing city pins, triangle light-arc connections
- Match the look of other AI-generated slides (light Mica bg, deep navy text, Microsoft Build branding)
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

# Env vars:
#   GUOAN_MAP_SRC   -- source map image (any accurate geographic map of the target region)
#   GUOAN_OUT       -- output path (default: ./slide-11.png)
#   GUOAN_FONT      -- TTF/OTF/TTC font with CJK support
W, H = 2048, 1152
OUT = os.environ.get("GUOAN_OUT", "./slide-11.png")
MAP_SRC = os.environ.get("GUOAN_MAP_SRC", "./map.png")
FONT_PATH = os.environ.get("GUOAN_FONT", "/System/Library/Fonts/Hiragino Sans GB.ttc")


def font(size, bold=True):
    return ImageFont.truetype(FONT_PATH, size, index=2 if bold else 0)


# ============================================================================
# 1. Mica gradient background (matches slide-08 etc.)
# ============================================================================
bg = Image.new("RGB", (W, H), (245, 248, 253))
draw = ImageDraw.Draw(bg)
# Diagonal soft gradient — top-left brighter, bottom-right slightly bluer
for y in range(0, H, 2):
    t = y / H
    r = int(248 - 14 * t)
    g = int(250 - 10 * t)
    b = int(254 - 2 * t)
    draw.rectangle([0, y, W, y + 2], fill=(r, g, b))
# Top-right soft blue halo
halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(halo).ellipse([W - 700, -200, W + 200, 500], fill=(180, 200, 250, 90))
halo = halo.filter(ImageFilter.GaussianBlur(120))
bg = bg.convert("RGBA")
bg.alpha_composite(halo)

# ============================================================================
# 2. Header (title + page number + microsoft brand)
# ============================================================================
draw = ImageDraw.Draw(bg)
TITLE_NAVY = (16, 36, 78)
ACCENT_RED = (220, 53, 69)
SUB_GRAY = (108, 122, 148)

# Left accent bar
draw.rectangle([72, 70, 88, 132], fill=(58, 96, 200))
draw.text((110, 58), "闽南三地 · 团结共渡难关", fill=TITLE_NAVY, font=font(68))
draw.text((114, 144), "资源对接 · 厦门 × 漳州 × 泉州 协同就位", fill=SUB_GRAY, font=font(30, bold=False))

# Page indicator top-right (mimic slide-08 style: "11/14")
draw.text((W - 220, 70), "11/14", fill=SUB_GRAY, font=font(34, bold=False))
# Decorative dot row under page num
for i in range(11):
    cx = W - 220 + i * 18
    cy = 130
    fill = (58, 96, 200) if i == 10 else (210, 220, 235)
    draw.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=fill)

# Microsoft Build small brand top-right
draw.text((W - 320, 35), "■  Microsoft Build", fill=(70, 90, 130), font=font(20, bold=False))


# ============================================================================
# 3. Glass panel containing the map (left ~62%)
# ============================================================================
PX0, PY0, PX1, PY1 = 70, 220, 1240, 990  # panel rect

# Soft drop shadow
shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(shadow).rounded_rectangle(
    [PX0 + 6, PY0 + 14, PX1 + 6, PY1 + 14], radius=32, fill=(20, 40, 90, 80)
)
shadow = shadow.filter(ImageFilter.GaussianBlur(18))
bg.alpha_composite(shadow)

# Panel itself: deep glass gradient
panel = Image.new("RGBA", (PX1 - PX0, PY1 - PY0), (255, 255, 255, 0))
pd = ImageDraw.Draw(panel)
# fill with gradient navy
for y in range(panel.size[1]):
    t = y / panel.size[1]
    r = int(232 + (215 - 232) * t)
    g = int(240 + (228 - 240) * t)
    b = int(252 + (245 - 252) * t)
    pd.rectangle([0, y, panel.size[0], y + 1], fill=(r, g, b, 235))
# Rounded mask
pmask = Image.new("L", panel.size, 0)
ImageDraw.Draw(pmask).rounded_rectangle([0, 0, panel.size[0], panel.size[1]], radius=32, fill=255)
panel.putalpha(pmask)
# subtle inner border
pd2 = ImageDraw.Draw(panel)
pd2.rounded_rectangle(
    [1, 1, panel.size[0] - 1, panel.size[1] - 1],
    radius=32, outline=(255, 255, 255, 220), width=2,
)
bg.alpha_composite(panel, (PX0, PY0))

# Panel caption (top-left of panel)
draw = ImageDraw.Draw(bg)
draw.text((PX0 + 36, PY0 + 30), "厦漳泉 · 协同地理网络", fill=TITLE_NAVY, font=font(34))
draw.text(
    (PX0 + 36, PY0 + 76),
    "Xiamen × Zhangzhou × Quanzhou Collaboration",
    fill=SUB_GRAY,
    font=font(22, bold=False),
)
# accent line
draw.line([PX0 + 36, PY0 + 116, PX0 + 360, PY0 + 116], fill=(58, 96, 200), width=3)


# ============================================================================
# 4. Recolor the source map to a Fluent blue palette + add glow
# ============================================================================
src_map = Image.open(MAP_SRC).convert("RGBA")

# Crop to remove the original title banner (top ~13%) and legend (bottom-right ~12%)
sm_w, sm_h = src_map.size
crop_top = int(sm_h * 0.13)
crop_bottom = sm_h - int(sm_h * 0.02)
crop_right = sm_w - int(sm_w * 0.02)
src_map = src_map.crop((0, crop_top, crop_right, crop_bottom))

# Recolor: green land -> teal/blue; light blue ocean -> deeper translucent navy
pixels = src_map.load()
wm, hm = src_map.size
for y in range(hm):
    for x in range(wm):
        r, g, b, a = pixels[x, y]
        # Green-ish land (green dominant, lighter)
        if g > r + 5 and g > b - 5 and g > 140:
            # Map green -> teal/cyan blue (Fluent style)
            new_r = int(120 + (r - 180) * 0.3)
            new_g = int(180 + (g - 220) * 0.3)
            new_b = int(220 + (b - 200) * 0.3)
            pixels[x, y] = (
                max(60, min(180, new_r)),
                max(140, min(220, new_g)),
                max(200, min(255, new_b)),
                a,
            )
        # Blue ocean (blue dominant, light)
        elif b > r + 10 and b > 200:
            new_r = int(r * 0.55)
            new_g = int(g * 0.6)
            new_b = int(min(255, b * 0.85))
            pixels[x, y] = (new_r, new_g, new_b, a)

# Fit map into panel interior (below caption)
MAP_AREA_X0 = PX0 + 50
MAP_AREA_Y0 = PY0 + 150
MAP_AREA_X1 = PX1 - 50
MAP_AREA_Y1 = PY1 - 110
target_w = MAP_AREA_X1 - MAP_AREA_X0
target_h = MAP_AREA_Y1 - MAP_AREA_Y0
ratio = min(target_w / wm, target_h / hm)
new_w, new_h = int(wm * ratio), int(hm * ratio)
map_resized = src_map.resize((new_w, new_h), Image.LANCZOS)

map_x = MAP_AREA_X0 + (target_w - new_w) // 2
map_y = MAP_AREA_Y0 + (target_h - new_h) // 2
bg.alpha_composite(map_resized, (map_x, map_y))


# ============================================================================
# 5. Glowing city pins + triangle light arcs
# ============================================================================
# Approximate positions on the cropped+resized map.
# Source positions (in cropped original coords, pre-resize):
#   Zhangzhou (~south-west, large): around (480, 760) of original 1448 wide x 1086 tall
#   Xiamen (center, with islands):  around (770, 615)
#   Quanzhou (north-east):          around (970, 360)
# After top-crop of 13% and right-crop of 2%, height becomes ~0.85*original.
# Y in cropped = original_y - crop_top (= 141 px). X unchanged but right is cut.

def to_canvas(orig_x, orig_y):
    cropped_x = orig_x
    cropped_y = orig_y - crop_top
    cx = map_x + int(cropped_x * ratio)
    cy = map_y + int(cropped_y * ratio)
    return cx, cy

pts = {
    "厦门": to_canvas(770, 670),       # central, sits on coast
    "漳州": to_canvas(480, 825),       # southwest
    "泉州": to_canvas(970, 460),       # northeast
}
city_colors = {
    "厦门": (58, 96, 200),    # blue
    "漳州": (220, 53, 69),    # red
    "泉州": (210, 145, 50),   # gold
}

# Triangle arc connections (under pins, glowing)
arcs_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ald = ImageDraw.Draw(arcs_layer)
pairs = [("厦门", "漳州"), ("厦门", "泉州"), ("漳州", "泉州")]

def quad_curve(p0, p1, sag=0.18):
    """Draw a quadratic-curve arc between p0 and p1."""
    mx = (p0[0] + p1[0]) / 2
    my = (p0[1] + p1[1]) / 2
    dx = p1[0] - p0[0]
    dy = p1[1] - p0[1]
    # perpendicular offset
    length = max(1, math.hypot(dx, dy))
    nx, ny = -dy / length, dx / length
    cp = (mx + nx * length * sag, my + ny * length * sag)
    pts_curve = []
    for i in range(60):
        t = i / 59
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * cp[0] + t**2 * p1[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * cp[1] + t**2 * p1[1]
        pts_curve.append((x, y))
    return pts_curve

for a, b in pairs:
    curve = quad_curve(pts[a], pts[b])
    # Wide glow first
    for i in range(len(curve) - 1):
        ald.line([curve[i], curve[i + 1]], fill=(255, 200, 80, 90), width=14)
arcs_blur = arcs_layer.filter(ImageFilter.GaussianBlur(6))
bg.alpha_composite(arcs_blur)
# Sharper highlight line on top
arcs2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
a2d = ImageDraw.Draw(arcs2)
for a, b in pairs:
    curve = quad_curve(pts[a], pts[b])
    for i in range(len(curve) - 1):
        a2d.line([curve[i], curve[i + 1]], fill=(255, 215, 110, 240), width=4)
bg.alpha_composite(arcs2)

# City glow pins
for name, (cx, cy) in pts.items():
    color = city_colors[name]
    # Outer glow halo
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([cx - 60, cy - 60, cx + 60, cy + 60], fill=color + (110,))
    glow = glow.filter(ImageFilter.GaussianBlur(20))
    bg.alpha_composite(glow)
    # Inner solid pin
    pd3 = ImageDraw.Draw(bg)
    pd3.ellipse([cx - 18, cy - 18, cx + 18, cy + 18], fill=color + (255,), outline=(255, 255, 255, 255), width=4)
    pd3.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=(255, 255, 255, 255))
    # City label above pin
    label_font = font(34, bold=True)
    bbox = pd3.textbbox((0, 0), name, font=label_font)
    tw = bbox[2] - bbox[0]
    # Background pill behind label
    lx0 = cx - tw // 2 - 14
    lx1 = cx + tw // 2 + 14
    ly0 = cy - 78
    ly1 = cy - 30
    pill = Image.new("RGBA", (lx1 - lx0, ly1 - ly0), (0, 0, 0, 0))
    pdd = ImageDraw.Draw(pill)
    pdd.rounded_rectangle([0, 0, pill.size[0], pill.size[1]], radius=14, fill=color + (235,))
    bg.alpha_composite(pill, (lx0, ly0))
    pd3 = ImageDraw.Draw(bg)
    pd3.text((cx - tw // 2, ly0 + 4), name, fill=(255, 255, 255), font=label_font)


# ============================================================================
# 6. Right column: 3 city cards (Fluent glass style with 3D-look stripe)
# ============================================================================
cards_x = 1290
cards_w = 690
cards_top = 220
card_h = 230
gap = 28

cities_info = [
    {
        "emoji": "🏙",
        "name": "厦门 Xiamen",
        "role": "核心引荐",
        "color": (58, 96, 200),
        "items": ["核心引荐人（关键人脉）", "团队大本营 · 软件 AI 中枢"],
    },
    {
        "emoji": "🌾",
        "name": "漳州 Zhangzhou",
        "role": "产业核心",
        "color": (220, 53, 69),
        "items": [
            "漳州农业局 + 市场监管局",
            "漳州杨梅协会（会长亲属）",
            "一线果农资源直连",
        ],
    },
    {
        "emoji": "🔒",
        "name": "泉州 Quanzhou",
        "role": "制造支撑",
        "color": (210, 145, 50),
        "items": ["鞋服卡扣厂商", "封签锁扣供应链支撑"],
    },
]

for i, c in enumerate(cities_info):
    y0 = cards_top + i * (card_h + gap)
    y1 = y0 + card_h

    # Drop shadow
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle(
        [cards_x + 4, y0 + 10, cards_x + cards_w + 4, y1 + 10],
        radius=24, fill=(20, 40, 90, 70),
    )
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    bg.alpha_composite(sh)

    # Card body (gradient white → very light blue)
    cc = Image.new("RGBA", (cards_w, card_h), (0, 0, 0, 0))
    ccd = ImageDraw.Draw(cc)
    for yy in range(card_h):
        t = yy / card_h
        r = int(255 - 18 * t)
        g = int(255 - 12 * t)
        b = int(255 - 4 * t)
        ccd.rectangle([0, yy, cards_w, yy + 1], fill=(r, g, b, 240))
    cmask = Image.new("L", (cards_w, card_h), 0)
    ImageDraw.Draw(cmask).rounded_rectangle([0, 0, cards_w, card_h], radius=24, fill=255)
    cc.putalpha(cmask)
    # Left thick accent stripe (color-coded per city)
    ccd2 = ImageDraw.Draw(cc)
    ccd2.rectangle([0, 0, 10, card_h], fill=c["color"] + (255,))
    # Top highlight line (glassy)
    ccd2.line([14, 1, cards_w - 14, 1], fill=(255, 255, 255, 200), width=1)
    bg.alpha_composite(cc, (cards_x, y0))

    # Card content
    d = ImageDraw.Draw(bg)
    # Color tag pill (city role)
    role_font = font(22, bold=True)
    rb = d.textbbox((0, 0), c["role"], font=role_font)
    rw = rb[2] - rb[0]
    px0 = cards_x + 36
    py0 = y0 + 28
    pill = Image.new("RGBA", (rw + 28, 38), (0, 0, 0, 0))
    ImageDraw.Draw(pill).rounded_rectangle([0, 0, pill.size[0], pill.size[1]], radius=10, fill=c["color"] + (235,))
    bg.alpha_composite(pill, (px0, py0))
    d = ImageDraw.Draw(bg)
    d.text((px0 + 14, py0 + 4), c["role"], fill=(255, 255, 255), font=role_font)

    # City name
    d.text((cards_x + 36, y0 + 76), c["name"], fill=TITLE_NAVY, font=font(38))

    # Divider
    d.line(
        [cards_x + 36, y0 + 132, cards_x + cards_w - 30, y0 + 132],
        fill=(220, 226, 238), width=2,
    )

    # Items
    for j, item in enumerate(c["items"]):
        d.text(
            (cards_x + 36, y0 + 144 + j * 32),
            f"·  {item}",
            fill=(60, 72, 96),
            font=font(24, bold=False),
        )


# ============================================================================
# 7. Bottom quote bar (deep navy with gradient)
# ============================================================================
qy0, qy1 = 1010, 1090
qx0, qx1 = 70, W - 70

# gradient navy
qc = Image.new("RGBA", (qx1 - qx0, qy1 - qy0), (0, 0, 0, 0))
qcd = ImageDraw.Draw(qc)
for yy in range(qc.size[1]):
    t = yy / qc.size[1]
    r = int(16 + (40 - 16) * t)
    g = int(36 + (70 - 36) * t)
    b = int(78 + (140 - 78) * t)
    qcd.rectangle([0, yy, qc.size[0], yy + 1], fill=(r, g, b, 245))
qmask = Image.new("L", qc.size, 0)
ImageDraw.Draw(qmask).rounded_rectangle([0, 0, qc.size[0], qc.size[1]], radius=22, fill=255)
qc.putalpha(qmask)
bg.alpha_composite(qc, (qx0, qy0))

# Glow accent on left of quote bar
glow_b = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(glow_b).ellipse([qx0 - 100, qy0 - 50, qx0 + 250, qy1 + 50], fill=(110, 160, 255, 80))
glow_b = glow_b.filter(ImageFilter.GaussianBlur(60))
bg.alpha_composite(glow_b)

qdraw = ImageDraw.Draw(bg)
quote = "闽南一家亲  ·  软硬协同  ·  共渡杨梅产业之困"
qfont = font(40)
bbox = qdraw.textbbox((0, 0), quote, font=qfont)
tw = bbox[2] - bbox[0]
qdraw.text((qx0 + (qx1 - qx0 - tw) // 2, qy0 + 16), quote, fill=(255, 255, 255), font=qfont)


# Save
bg.convert("RGB").save(OUT, "PNG", optimize=True)
print(f"Saved {OUT}")
