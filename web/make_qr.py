"""生成果安扣 Pro demo 二维码（用于印在封签上 / 打印演示）

生成 3 个文件：
- qr.png          清晰可印的高分辨率二维码（纯黑白）
- qr-label.png    带标签的演示版（果安扣 logo + 编号 + 二维码）
- qr-strip.png    封签贴纸样式（仿真打印模板，含「果安扣 Pro」标识）
"""
from PIL import Image, ImageDraw, ImageFont
import qrcode
from qrcode.constants import ERROR_CORRECT_H

import os

URL = os.environ.get("GUOAN_QR_URL", "https://example.com/guoan/")
OUT_DIR = os.environ.get("GUOAN_QR_OUT", ".")
SERIAL = os.environ.get("GUOAN_QR_SERIAL", "GA240518001")

FONT_BOLD = os.environ.get("GUOAN_FONT", "/System/Library/Fonts/Hiragino Sans GB.ttc")
FONT_REG  = FONT_BOLD


def font(size, bold=True):
    return ImageFont.truetype(FONT_BOLD, size, index=2 if bold else 0)


def make_qr(url, box_size=20, border=2):
    qr = qrcode.QRCode(
        version=None,
        error_correction=ERROR_CORRECT_H,
        box_size=box_size,
        border=border,
    )
    qr.add_data(url)
    qr.make(fit=True)
    return qr.make_image(fill_color="#0f1e3d", back_color="white").convert("RGB")


# ----- 1) 纯净二维码 (qr.png) -----
qr_img = make_qr(URL, box_size=24, border=2)
qr_img.save(f"{OUT_DIR}/qr.png", dpi=(600, 600))
print(f"qr.png         {qr_img.size}")


# ----- 2) 带标签版 (qr-label.png) -----
W, H = 1200, 1400
canvas = Image.new("RGB", (W, H), "white")
draw = ImageDraw.Draw(canvas)
# 顶部品牌
draw.text((W // 2, 60), "果安扣 Pro", fill="#0f1e3d", font=font(74), anchor="ma")
draw.text((W // 2, 150), "鲜果信任溯源 · Hackathon Demo", fill="#6c7a94", font=font(28, bold=False), anchor="ma")
# 红色分隔条
draw.rectangle([W // 2 - 60, 200, W // 2 + 60, 208], fill="#dc3545")
# QR 居中
qr_small = make_qr(URL, box_size=16, border=2)
qx = (W - qr_small.size[0]) // 2
canvas.paste(qr_small, (qx, 240))
# 编号
draw.text((W // 2, 240 + qr_small.size[1] + 30), f"封签编号  {SERIAL}", fill="#0f1e3d", font=font(40), anchor="ma")
draw.text((W // 2, 240 + qr_small.size[1] + 90), URL, fill="#6c7a94", font=font(24, bold=False), anchor="ma")
draw.text((W // 2, H - 60), "扫码查看完整溯源 · AI 试纸快检", fill="#6c7a94", font=font(28, bold=False), anchor="ma")
canvas.save(f"{OUT_DIR}/qr-label.png", dpi=(600, 600))
print(f"qr-label.png   {canvas.size}")


# ----- 3) 封签贴纸样式 (qr-strip.png) -----
# 模拟一张可以贴在杨梅果篮上的二联快检封签
SW, SH = 800, 1600
strip = Image.new("RGB", (SW, SH), "white")
sd = ImageDraw.Draw(strip)
# 外框
sd.rounded_rectangle([20, 20, SW - 20, SH - 20], radius=40, outline="#102450", width=4)
# 顶部标题区
sd.text((SW // 2, 70), "果安扣 Pro", fill="#0f1e3d", font=font(64), anchor="ma")
sd.text((SW // 2, 150), "二联快检鲜果安全封签", fill="#6c7a94", font=font(24, bold=False), anchor="ma")
sd.line([60, 200, SW - 60, 200], fill="#e0e6f0", width=2)

# QR 区
qr_sticker = make_qr(URL, box_size=14, border=2)
sw_qr = qr_sticker.size[0]
strip.paste(qr_sticker, ((SW - sw_qr) // 2, 240))

# 编号 + 红色印章
sd.text((SW // 2, 240 + sw_qr + 25), SERIAL, fill="#0f1e3d", font=font(36), anchor="ma")
sd.text((SW // 2, 240 + sw_qr + 80), "扫码查看链上档案", fill="#dc3545", font=font(24), anchor="ma")
sd.line([60, 240 + sw_qr + 130, SW - 60, 240 + sw_qr + 130], fill="#e0e6f0", width=2)

# 两条试纸窗口（仿真）
strip_top = 240 + sw_qr + 170


def draw_test_window(y, label, positive=False):
    sd.rounded_rectangle([60, y, SW - 60, y + 220], radius=20, fill="#f4f7fc")
    sd.text((80, y + 24), label, fill="#0f1e3d", font=font(28))
    # 试纸盒
    sd.rounded_rectangle([80, y + 80, SW - 80, y + 200], radius=12, fill="white")
    # C 线
    sd.rectangle([180, y + 130, 320, y + 142], fill="#dc3545")
    sd.text((180, y + 152), "C", fill="#6c7a94", font=font(18, bold=False))
    # T 线
    if not positive:
        sd.rectangle([420, y + 130, 560, y + 142], fill="#dc3545")
    sd.text((420, y + 152), "T", fill="#6c7a94", font=font(18, bold=False))
    # 滴样孔
    sd.ellipse([SW - 130, y + 130, SW - 90, y + 170], outline="#102450", width=2)


draw_test_window(strip_top, "甜蜜素")
draw_test_window(strip_top + 240, "脱氢乙酸钠")

# 底部说明
foot_y = SH - 200
sd.text((SW // 2, foot_y), "一次性锁扣 · 破坏无效", fill="#0f1e3d", font=font(24), anchor="ma")
sd.text((SW // 2, foot_y + 50), "区块链溯源 + AI 胶体金快检", fill="#dc3545", font=font(22), anchor="ma")
sd.text((SW // 2, foot_y + 100), URL, fill="#9aa3b8", font=font(18, bold=False), anchor="ma")

strip.save(f"{OUT_DIR}/qr-strip.png", dpi=(600, 600))
print(f"qr-strip.png   {strip.size}")

print(f"\nURL encoded: {URL}")
