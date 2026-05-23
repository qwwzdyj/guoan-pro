"""果安扣 Pro · 后端代理
- 保护 API Key（不下发到客户端）
- 接收前端上传的封签照片
- 调用 yunwu.ai gpt-5.5 视觉模型进行 C/T 线判读
- 返回结构化判定结果
"""

import base64
import json
import os
import re
import sys
import threading
import time
from urllib.parse import urlparse

from flask import Flask, request, jsonify
import requests

API_BASE = os.environ.get("GUOAN_API_BASE", "https://yunwu.ai/v1").rstrip("/")
API_KEY = os.environ["GUOAN_API_KEY"]
MODEL = os.environ.get("GUOAN_MODEL", "gpt-5.5")

PROMPT = """你是「果安扣 Pro」食品安全检测 AI 判读助手。
图片是一张「果安扣 Pro 二联快检鲜果安全封签」的实拍照片。封签上有两条胶体金免疫层析试纸：
1. 甜蜜素（cyclamate）试纸
2. 脱氢乙酸钠（sodium dehydroacetate）试纸

胶体金双联判读规则：
- 阴性（negative，安全）：C 线 + T 线 均显色（出现两条红线）
- 阳性（positive，违规检出）：仅 C 线显色（无 T 线）
- 无效（invalid）：C 线不显色

请严格按下列 JSON Schema 输出（仅输出 JSON，不要任何其它说明、Markdown、```等）：

{
  "ok": true,
  "valid": true,
  "environment_light_calibrated": true,
  "tianmisu":  { "status": "negative" | "positive" | "invalid", "value": "未检出" | "阳性" | "无效",
                  "confidence": 0.0~1.0, "description": "C 线 + T 线均显色" },
  "tuoqing":   { "status": "negative" | "positive" | "invalid", "value": "未检出" | "阳性" | "无效",
                  "confidence": 0.0~1.0, "description": "..." },
  "verdict":   "safe" | "review" | "unsafe",
  "summary":   "一句话结论（中文，<= 40 字）"
}

判定规则：
- 两项都 negative → safe
- 任一 positive 或 invalid → unsafe
- 置信度低于 0.6 的任意一项 → review
"""

app = Flask(__name__)

# ============================================================================
# 扫码计数器（按批次持久化）
# ============================================================================
COUNTER_FILE = os.environ.get("GUOAN_COUNTER", "/var/lib/guoan/scan_counts.json")
_counter_lock = threading.Lock()


def _read_counters() -> dict:
    try:
        with open(COUNTER_FILE) as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def _write_counters(d: dict) -> None:
    os.makedirs(os.path.dirname(COUNTER_FILE), exist_ok=True)
    tmp = COUNTER_FILE + ".tmp"
    with open(tmp, "w") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
    os.replace(tmp, COUNTER_FILE)


@app.get("/api/scan")
def scan_counter():
    """前端进入溯源页时调用一次，递增该批次的扫码计数。
    通过 ?incr=0 可仅查询当前值不递增。"""
    batch = (request.args.get("batch") or "DEFAULT").strip()[:64]
    incr = request.args.get("incr", "1") != "0"
    now = int(time.time())
    with _counter_lock:
        d = _read_counters()
        node = d.get(batch) or {"count": 0, "first_seen": now, "last_seen": now}
        if incr:
            node["count"] += 1
            node["last_seen"] = now
            if not node.get("first_seen"):
                node["first_seen"] = now
            d[batch] = node
            _write_counters(d)
        node = d.get(batch) or node
    return jsonify({
        "ok": True,
        "batch": batch,
        "count": node["count"],
        "first_seen": node.get("first_seen"),
        "last_seen": node.get("last_seen"),
    })


def _strip_data_url(s: str) -> str:
    if not s:
        return s
    if s.startswith("data:"):
        return s.split(",", 1)[1]
    return s


@app.get("/api/health")
def health():
    return jsonify({"ok": True, "model": MODEL, "base": API_BASE, "ts": int(time.time())})


@app.post("/api/analyze")
def analyze():
    try:
        payload = request.get_json(force=True, silent=True) or {}
    except Exception:
        payload = {}

    img_b64 = _strip_data_url(payload.get("image") or "")
    batch = payload.get("batch") or "UNKNOWN"

    if not img_b64:
        return jsonify({"ok": False, "error": "missing image"}), 400
    if len(img_b64) > 12 * 1024 * 1024:   # ~9 MB raw
        return jsonify({"ok": False, "error": "image too large"}), 413

    upstream_body = {
        "model": MODEL,
        "messages": [{
            "role": "user",
            "content": [
                {"type": "text", "text": PROMPT + f"\n\n本次封签编号：{batch}"},
                {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{img_b64}"}}
            ]
        }],
        "temperature": 0.1,
        "response_format": {"type": "json_object"}
    }

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
    }

    try:
        t0 = time.time()
        r = requests.post(f"{API_BASE}/chat/completions", headers=headers, json=upstream_body, timeout=90)
        dt = round(time.time() - t0, 2)
    except requests.RequestException as e:
        return jsonify({"ok": False, "error": f"upstream network error: {e}"}), 502

    if r.status_code != 200:
        msg = r.text[:500]
        return jsonify({"ok": False, "error": f"upstream HTTP {r.status_code}: {msg}"}), 502

    raw = r.json()
    try:
        content = raw["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError):
        return jsonify({"ok": False, "error": "unexpected upstream shape", "raw": raw}), 502

    parsed = _safe_parse_json(content)
    if parsed is None:
        sys.stderr.write(f"[AI-RAW-FAIL] batch={batch} content={content[:800]}\n"); sys.stderr.flush()
        return jsonify({"ok": False, "error": "model output not JSON", "raw_text": content[:600]}), 502

    parsed.setdefault("ok", True)
    parsed.setdefault("model", MODEL)
    parsed["_latency_s"] = dt

    # 把 AI 实际输出原文打到 journal，方便后台审计
    try:
        sys.stderr.write(f"[AI-OUT] batch={batch} latency={dt}s verdict={parsed.get('verdict')} "
                         f"tianmisu={(parsed.get('tianmisu') or {}).get('status')} "
                         f"tuoqing={(parsed.get('tuoqing') or {}).get('status')} "
                         f"summary={parsed.get('summary','')[:120]}\n")
        sys.stderr.write(f"[AI-OUT-RAW] {json.dumps(parsed, ensure_ascii=False)}\n")
        sys.stderr.flush()
    except Exception:
        pass

    return jsonify(parsed)


def _safe_parse_json(s: str):
    s = (s or "").strip()
    # strip code fence if any
    m = re.search(r"```(?:json)?\s*(.+?)```", s, re.S | re.I)
    if m:
        s = m.group(1).strip()
    try:
        return json.loads(s)
    except json.JSONDecodeError:
        pass
    # try first {...} block
    m = re.search(r"\{.*\}", s, re.S)
    if m:
        try:
            return json.loads(m.group(0))
        except json.JSONDecodeError:
            return None
    return None


if __name__ == "__main__":
    port = int(os.environ.get("GUOAN_PORT", 8765))
    app.run(host="127.0.0.1", port=port, debug=False, threaded=True)
