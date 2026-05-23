"""Regenerate slide-11 in proper Microsoft Fluent style using gpt-image-2 edit.

Inputs:
  - Style reference (slide-12 which has clean Fluent glass cards)
  - Accurate Minnan geographic map
  - 2 reference photos (25_龙海产区入口, 27_协会专访杨梅筐)
"""
import base64
import json
import os
import time
from pathlib import Path
import requests

API_KEY = os.environ["GUOAN_API_KEY"]
API_BASE = os.environ.get("GUOAN_API_BASE", "https://api.openai.com")
MODEL = os.environ.get("GUOAN_MODEL", "gpt-image-1")
SIZE = os.environ.get("GUOAN_IMAGE_SIZE", "2048x1152")

SLIDE_DIR = Path(os.environ.get("GUOAN_SLIDE_DIR", "./slides"))
PHOTO_DIR = Path(os.environ.get("GUOAN_PHOTO_DIR", "./photos"))
# Base map image (previously PIL-composed slide that contains the accurate geographic map)
MAP_IMG = Path(os.environ.get("GUOAN_MAP_BASE", SLIDE_DIR / "slide-11-prephotos-backup.png"))

prompt = (
    "Redraw the SECOND input image (a slide titled '闽南三地·团结共渡难关' with a Minnan "
    "geographic map and 3 city cards) to EXACTLY match the Microsoft Fluent visual style of the "
    "FIRST input image. The FIRST image is the style reference: light Mica gradient background "
    "(soft white + very pale blue), deep navy headline with a small red accent bar, Microsoft "
    "Build logo top-left, page indicator top-right, frosted acrylic glass cards with subtle drop "
    "shadows, soft 3D depth, premium aesthetic.\n\n"
    "STRICT REQUIREMENTS for the redrawn slide:\n"
    "• Preserve the geographic map of Minnan EXACTLY (Zhangzhou southwest with large land area, "
    "Xiamen central coast with islands, Quanzhou northeast — do NOT change positions).\n"
    "• Keep all the same content: title '闽南三地·团结共渡难关', subtitle '资源对接·厦门×漳州×泉州 "
    "协同就位', 3 city cards (厦门 Xiamen/核心引荐, 漳州 Zhangzhou/产业核心, 泉州 Quanzhou/"
    "制造支撑) with their bullet points, bottom navy banner '闽南一家亲·软硬协同·共渡杨梅产业之困'.\n"
    "• Render the map area as a beautiful frosted acrylic glass panel with 3D depth, soft shadows, "
    "rounded corners. The map itself can be stylized in clean blue-cyan Fluent palette with "
    "glowing colored city pin markers (Xiamen=blue, Zhangzhou=red, Quanzhou=gold) and subtle "
    "triangular light arcs connecting the cities.\n"
    "• Render each of the 3 city cards as a separate frosted acrylic glass card with color-coded "
    "role tag at top, large deep navy city name, divider line, then bullets — premium 3D depth.\n"
    "• Add the 3rd and 4th input images (real photos of Longhai entrance and association basket) "
    "as 2 small rounded-corner glass thumbnails at the bottom-LEFT of the map glass panel (NOT "
    "covering the map itself).\n"
    "• Top-left: '■ Microsoft Build' brand. Top-right: '11/14' page indicator with dot row.\n"
    "\n"
    "The final result MUST look like the same Fluent style as the FIRST reference image — same "
    "light bright atmosphere, same glass card depth, same Chinese typography quality. No dark "
    "backgrounds. 16:9, 2048x1152."
)

# Pick a clean Fluent reference (slide-12 has good Fluent feel)
style_ref = SLIDE_DIR / "slide-12-prephotos-backup.png"
if not style_ref.exists():
    style_ref = SLIDE_DIR / "slide-08.png"

photo25 = next(p for p in PHOTO_DIR.iterdir() if p.name.startswith("25_"))
photo27 = next(p for p in PHOTO_DIR.iterdir() if p.name.startswith("27_"))

print(f"style ref: {style_ref.name}")
print(f"map: {MAP_IMG.name}")
print(f"photo 25: {photo25.name}")
print(f"photo 27: {photo27.name}")


def build_files():
    return [
        ("image[]", (style_ref.name, open(style_ref, "rb"), "image/png")),
        ("image[]", (MAP_IMG.name, open(MAP_IMG, "rb"), "image/png")),
        ("image[]", (photo25.name, open(photo25, "rb"), "image/jpeg" if photo25.suffix == ".jpg" else "image/png")),
        ("image[]", (photo27.name, open(photo27, "rb"), "image/jpeg" if photo27.suffix == ".jpg" else "image/png")),
    ]


url = f"{API_BASE.rstrip('/')}/v1/images/edits"
headers = {"Authorization": f"Bearer {API_KEY}"}
data = {"model": MODEL, "prompt": prompt, "size": SIZE, "n": "1"}
out = SLIDE_DIR / "slide-11-fluent-v2.png"

for attempt in range(1, 4):
    print(f"attempt {attempt}...")
    try:
        t0 = time.monotonic()
        r = requests.post(url, headers=headers, data=data, files=build_files(), timeout=600)
        print(f"  status {r.status_code} in {time.monotonic() - t0:.1f}s")
        if r.status_code != 200:
            print(f"  body: {r.text[:400]}")
            time.sleep(15 * attempt)
            continue
        resp = r.json()
        item = resp.get("data", [{}])[0]
        b64 = item.get("b64_json")
        if b64:
            img_bytes = base64.b64decode(b64.split(",", 1)[-1])
            out.write_bytes(img_bytes)
            print(f"  saved {out.name} ({len(img_bytes) // 1024} KB)")
            break
        elif item.get("url"):
            img_bytes = requests.get(item["url"], timeout=120).content
            out.write_bytes(img_bytes)
            print(f"  saved {out.name} ({len(img_bytes) // 1024} KB)")
            break
        else:
            print("  no image returned")
    except Exception as e:
        print(f"  error: {e}")
        time.sleep(15 * attempt)
