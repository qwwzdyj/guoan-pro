"""Use gpt-image-2 image-edit endpoint to integrate event photos into existing slides.

POST {api_base}/v1/images/edits with multipart/form-data:
  - model: gpt-image-2
  - image[]: existing slide + reference photos (PNG/JPG)
  - prompt: how to integrate them
  - size: 2048x1152
  - n: 1
"""
import argparse
import base64
import json
import os
import sys
import time
from pathlib import Path

import requests

# Env vars (with sensible defaults):
#   GUOAN_API_KEY     -- bearer token for the image-edit endpoint
#   GUOAN_API_BASE    -- base URL (default: https://api.openai.com)
#   GUOAN_MODEL       -- image model id (default: gpt-image-1)
#   GUOAN_IMAGE_SIZE  -- output size (default: 2048x1152)
#   GUOAN_SLIDE_DIR   -- directory containing slide-NN.png + slide-NN-prephotos-backup.png
#   GUOAN_PHOTO_DIR   -- directory of source photos named NN_*.jpg|png

API_KEY = os.environ["GUOAN_API_KEY"]
API_BASE = os.environ.get("GUOAN_API_BASE", "https://api.openai.com")
MODEL = os.environ.get("GUOAN_MODEL", "gpt-image-1")
SIZE = os.environ.get("GUOAN_IMAGE_SIZE", "2048x1152")

SLIDE_DIR = Path(os.environ.get("GUOAN_SLIDE_DIR", "./slides"))
PHOTO_DIR = Path(os.environ.get("GUOAN_PHOTO_DIR", "./photos"))

PHOTOS = {n[:2]: n for n in (p.name for p in PHOTO_DIR.iterdir())
          if n.endswith((".jpg", ".png")) and n[:2].isdigit()}


def edit_slide(slide_num: int, photo_nums: list[str], prompt: str, out_path: Path,
               max_retries: int = 3) -> bool:
    slide_path = SLIDE_DIR / f"slide-{slide_num:02d}-prephotos-backup.png"
    if not slide_path.exists():
        slide_path = SLIDE_DIR / f"slide-{slide_num:02d}.png"

    files = [("image[]", (slide_path.name, open(slide_path, "rb"), "image/png"))]
    for pn in photo_nums:
        pp = PHOTO_DIR / PHOTOS[pn.zfill(2)]
        mime = "image/png" if pp.suffix.lower() == ".png" else "image/jpeg"
        files.append(("image[]", (pp.name, open(pp, "rb"), mime)))

    data = {
        "model": MODEL,
        "prompt": prompt,
        "size": SIZE,
        "n": "1",
    }

    url = f"{API_BASE.rstrip('/')}/v1/images/edits"
    headers = {"Authorization": f"Bearer {API_KEY}"}

    for attempt in range(1, max_retries + 1):
        print(f"[slide-{slide_num:02d}] attempt {attempt}...")
        try:
            # rebuild file handles each attempt because they get consumed
            handles = [("image[]", (slide_path.name, open(slide_path, "rb"), "image/png"))]
            for pn in photo_nums:
                pp = PHOTO_DIR / PHOTOS[pn.zfill(2)]
                mime = "image/png" if pp.suffix.lower() == ".png" else "image/jpeg"
                handles.append(("image[]", (pp.name, open(pp, "rb"), mime)))
            t0 = time.monotonic()
            r = requests.post(url, headers=headers, data=data, files=handles, timeout=600)
            elapsed = time.monotonic() - t0
            print(f"  status {r.status_code} in {elapsed:.1f}s")
            if r.status_code != 200:
                print(f"  body: {r.text[:400]}")
                time.sleep(15 * attempt)
                continue
            resp = r.json()
            item = resp.get("data", [{}])[0]
            b64 = item.get("b64_json")
            if not b64:
                img_url = item.get("url")
                if img_url:
                    print(f"  fetching url...")
                    img_bytes = requests.get(img_url, timeout=120).content
                    out_path.write_bytes(img_bytes)
                    print(f"  saved {out_path.name} ({len(img_bytes)//1024} KB)")
                    return True
                print(f"  no image in response: {json.dumps(resp)[:300]}")
                return False
            img_bytes = base64.b64decode(b64.split(",", 1)[-1])
            out_path.write_bytes(img_bytes)
            print(f"  saved {out_path.name} ({len(img_bytes)//1024} KB)")
            return True
        except Exception as e:
            print(f"  error: {e}")
            time.sleep(15 * attempt)
    return False


# ---------- per-slide prompts ----------
JOBS = {
    2: {
        "photos": ["04", "06", "11"],
        "prompt": (
            "Edit the first input image (a Microsoft Fluent style slide with a large question mark "
            "and warning icon on the left half) by REPLACING that question-mark+warning icon area "
            "with a clean collage of three evidence photographs (provided as the 2nd–4th input images). "
            "Keep the slide's overall layout, light Mica background, deep navy title, and the right-side "
            "info cards EXACTLY unchanged. The three photos should appear as floating rounded glass "
            "cards with soft drop shadows on the left half of the slide (one large photo on top, two "
            "smaller side-by-side below). Maintain the slide's clean Microsoft Fluent aesthetic. "
            "Do NOT add any text labels on the photos. 16:9 layout, 2048x1152 px."
        ),
    },
    4: {
        "photos": ["01", "06", "14", "16"],
        "prompt": (
            "Edit the first input image (a Microsoft Fluent slide titled '这，不是果农的错' showing a "
            "5-step supply chain) by integrating the 4 provided event photographs (2nd–5th images) "
            "as small evidence thumbnails INSIDE the icon area of the first 4 chain cards (果农 / "
            "批发商 / 批发市场 / 各地经销商). Replace the 3D illustrations at the top of each chain "
            "card with the corresponding real photograph, rendered as rounded-corner glass thumbnails "
            "that match the slide's light Fluent style. The 5th card (消费者) stays as-is. Keep all "
            "text, numbers, the conclusion banner, and the 人物背书 card on the top-right EXACTLY "
            "unchanged. No new text labels. 16:9, 2048x1152."
        ),
    },
    5: {
        "photos": ["24", "17", "22"],
        "prompt": (
            "Edit the first input image (a Microsoft Fluent slide '现有应对，为什么不够？' with 3 "
            "horizontal cards: 市场抽检 / 一品一码 / 政府应对) by integrating the 3 provided photos "
            "(2nd–4th images) as small evidence thumbnails inside the TOP icon area of each card. "
            "Photo order: 市场抽检 ← 现场执法检测; 一品一码 ← 不泡水标语直播间; 政府应对 ← 官方通报长图. "
            "Render each thumbnail as a small rounded-corner glass card replacing or sitting beside "
            "the existing 3D illustration. Keep all card text, bullet points, the bottom blue '信任' "
            "banner, and the overall light Mica background unchanged. No new text labels. 2048x1152."
        ),
    },
    3: {
        "photos": ["15", "19", "20"],
        "prompt": (
            "Edit the first input image (a Microsoft Fluent data slide '真正的损失，不是 540 斤' "
            "with big number cards at top, a bar chart on the left, and 3 small right-side chart "
            "cards) by REPLACING the 3 right-side small chart cards (currently showing 预计销量下降 "
            "/ 退货风险 / 滞销风险敞口图) with the 3 provided real screenshots (2nd–4th images, "
            "stacked vertically). Each replacement should be a rounded-corner glass card matching "
            "the slide style. Keep ALL other elements unchanged: title, 4 big number cards, bar "
            "chart, bottom 销毁的是杨梅 quote banner, page indicator. No new text labels. 2048x1152."
        ),
    },
    11: {
        "photos": ["25", "27"],
        "prompt": (
            "Edit the first input image (a Microsoft Fluent slide '闽南三地·团结共渡难关' showing "
            "a Minnan geographic map on the left and 3 city cards on the right) by adding the 2 "
            "provided photos (2nd-3rd images) as small evidence thumbnails in the LOWER-RIGHT "
            "corner of the map panel (between the map and the bottom blue quote bar). Render as "
            "small rounded-corner glass cards (~200x140 each) side-by-side. Keep the map (Xiamen "
            "/ Zhangzhou / Quanzhou positions), the 3 city cards on the right, and the bottom "
            "blue quote banner EXACTLY unchanged. No new text labels. 2048x1152."
        ),
    },
    12: {
        "photos": ["12", "03"],
        "prompt": (
            "Edit the first input image (a Microsoft Fluent slide '根源剖析·浙江做对了什么？' "
            "with a left card '冷链短板' and a right card '种植瓶颈') by adding 2 provided photos "
            "(2nd-3rd images) as small accent thumbnails: photo #1 (12_批发市场筐装杨梅) at the "
            "bottom of the LEFT card; photo #2 (03_枝头杨梅特写) at the bottom of the RIGHT card. "
            "Each ~220x150 px rounded glass card. Keep all text, bullet points, the bottom 现阶段 "
            "果安扣 conclusion banner, and overall layout unchanged. No new text. 2048x1152."
        ),
    },
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("slides", nargs="+", type=int, help="slide numbers to edit")
    parser.add_argument("--out-suffix", default="-photo-edit", help="output suffix")
    args = parser.parse_args()
    for n in args.slides:
        if n not in JOBS:
            print(f"[slide-{n:02d}] no job defined, skipping")
            continue
        job = JOBS[n]
        out = SLIDE_DIR / f"slide-{n:02d}{args.out_suffix}.png"
        ok = edit_slide(n, job["photos"], job["prompt"], out)
        print(f"[slide-{n:02d}] {'OK' if ok else 'FAIL'}")


if __name__ == "__main__":
    main()
