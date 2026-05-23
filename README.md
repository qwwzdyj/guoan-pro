# 果安扣 Pro · GuoAn Pro

> **Rebuilding fresh-fruit trust with a dual-loop closed system** — blockchain-anchored provenance to lock the past, and on-spot AI test-strip inspection to verify the present.

A hackathon-grade reference implementation born out of the Zhangzhou yangmei "pesticide-soak" trust crisis. Ships a working mobile-first demo, an end-to-end Microsoft-Fluent-styled AI presentation pipeline, and the production deployment glue (nginx + systemd + Cloudflare Tunnel).

![status](https://img.shields.io/badge/status-hackathon%20demo-blue) ![license](https://img.shields.io/badge/license-MIT-green) ![python](https://img.shields.io/badge/python-3.10%2B-3776AB) ![ai](https://img.shields.io/badge/AI-GPT--Vision%20%2B%20gpt--image--1-8A2BE2)

---

## 🎯 The Problem

In May 2026, hundreds of jin of Zhangzhou yangmei were destroyed after wholesalers were caught soaking the fruit in **sodium dehydroacetate** (preservative) and **cyclamate** (sweetener). The damage was never the destroyed batch — it was the trust collapse that will haunt growers for years.

Existing remedies fall short:

| Mechanism             | Weakness                                                                 |
| --------------------- | ------------------------------------------------------------------------ |
| Market spot-checks    | Coverage gaps; results arrive after the bad batch has shipped            |
| "One-product-one-QR"  | Merchants self-author the data — a tamperable digital flyer              |
| Government bulletins  | Reactive; rebuilds nothing on the consumer side                          |

**The real bug is trust, and that's what this project rebuilds.**

---

## 💡 The Solution: A Dual-Core Closed Loop

### ① QR + Blockchain — *lock the past*

Every retail package is bound to a unique on-chain QR identity. Each link in the supply chain (orchard pick → cooperative pack → cold-chain transit → shelf placement) is forced to write timestamped, signed events to the ledger. No one — including the brand owner — can edit history.

> Traditional 一品一码 is a merchant's editable flyer. Ours is the supply chain's *immutable archive*.

### ② AI-Powered Colloidal-Gold Twin Test — *verify the present*

A tamper-evident lock-clip seal (`果安扣 Pro`) ships with an integrated **dual colloidal-gold immunochromatographic strip** that detects exactly the two molecules in the Zhangzhou incident:

- **Cyclamate** (sweetener)
- **Sodium dehydroacetate** (preservative)

The consumer scans the QR, swabs the fruit, drops the sample, then snaps a photo. A vision LLM (GPT-4o / GPT-5-class) does the C/T-line reading:

| Pattern              | Verdict                       |
| -------------------- | ----------------------------- |
| C + T both colored   | **Negative** (safe)           |
| C only (T missing)   | **Positive** (non-compliant)  |
| C missing            | **Invalid** test              |

The model also runs an **environment-light calibration** pass — it locates a printed reference patch on the seal, white-balances against it, and *then* judges the strip. This is what makes supermarket fluorescent light, outdoor sun, and warm restaurant LEDs all judgeable from the same JSON-schema'd response.

---

## 🏗️ Repository Layout

```
.
├── web/                      # Mobile demo: HTML/JS frontend + Flask backend
│   ├── index.html            # Tailwind + jsQR + camera capture UI
│   ├── app.js                # client logic (scan → upload → render verdict)
│   ├── backend.py            # Flask proxy that hides the API key & calls the vision model
│   ├── make_qr.py            # generates printable QR / label / seal-strip artwork
│   ├── deploy.sh             # one-shot nginx subpath injector
│   ├── deploy2.sh            # full deploy: frontend + backend + systemd + reverse proxy
│   ├── guoan-backend.service # systemd unit for the Flask proxy
│   └── cloudflared.service   # Cloudflare quick-tunnel unit
│
├── scripts/                  # AI presentation pipeline (the deck you saw at the demo)
│   ├── edit_slide.py         # gpt-image-1 image-edit pipeline — fuses real photos
│   │                         #   into AI-generated slides while preserving layout
│   ├── edit_slide11_v2.py    # one-off: redraw a slide in Fluent style from a style ref
│   ├── compose_slide11.py    # pure-PIL Fluent slide composer (no API needed)
│   └── add_photos.py         # local-only PIL overlay (offline fallback)
│
├── .env.example              # env-var template (API keys, paths, fonts)
├── requirements.txt
├── LICENSE                   # MIT
└── README.md
```

---

## 🚀 Quick Start

### Run the mobile demo locally

```bash
git clone https://github.com/<your-org>/guoan-pro
cd guoan-pro
cp .env.example .env && $EDITOR .env       # fill in GUOAN_API_KEY / GUOAN_API_BASE
pip install -r requirements.txt
set -a; source .env; set +a
python3 web/backend.py                     # → http://127.0.0.1:8765
# Then serve web/index.html with any static server (or open via deploy.sh in prod)
```

The frontend talks to the backend at `/api/judge` (POST a base64 frame). The backend forwards to your configured vision model and returns a strict JSON envelope:

```json
{
  "ok": true, "valid": true, "environment_light_calibrated": true,
  "tianmisu":   { "status": "negative", "value": "未检出" },
  "tuoqing":    { "status": "negative", "value": "未检出" },
  "risk_level": "safe",
  "explanation": "Both strips show clear C and T lines under calibrated lighting."
}
```

### Generate the Fluent-style pitch deck

```bash
# 1. Drop your slide-NN.png base images into ./slides
# 2. Drop reference photos as NN_*.jpg into ./photos
# 3. Configure jobs inside scripts/edit_slide.py (JOBS dict — slide → photos + prompt)
export GUOAN_API_KEY=sk-...                # OpenAI-compatible key
export GUOAN_MODEL=gpt-image-1
python3 scripts/edit_slide.py 2 4 5        # edits slides 2/4/5 in parallel
```

Each call ships the existing slide + N reference photos to `/v1/images/edits`, then writes `slide-NN-photo-edit.png` next to the original. Drop the result into your slide deck (or use `python-pptx` to re-assemble).

### Deploy to a single VM

```bash
# On your build machine
rsync -avz web/ user@host:/tmp/guoan-upload/

# On the server (Ubuntu 22.04+, sudo)
sudo bash /tmp/guoan-upload/deploy2.sh
```

`deploy2.sh` will:

1. Install Flask & requests
2. Stage `index.html`, `app.js`, `backend.py` under `/var/www/guoan`
3. Install + start `guoan-backend.service` (systemd)
4. Inject a `^~ /guoan/api/` reverse-proxy block into your nginx site
5. Smoke-test `127.0.0.1:8765/api/health`

`cloudflared.service` is included for instant HTTPS demo URLs.

---

## 🧠 Technical Highlights

- **Trust-grade pipeline, not just a UI demo.** A vision LLM judges the strip *and* re-judges the same image under a calibrated white-balance pass — same prompt, two passes, divergence triggers an `invalid` verdict.
- **API key never reaches the client.** Frontend talks only to the local Flask proxy; the proxy holds the bearer token from a systemd `Environment=` line.
- **gpt-image-1 multi-image edit endpoint** drives the deck. The pipeline feeds (base slide + N reference photos) and asks the model to fuse them while preserving layout. Falls back to pure PIL when the API budget is gone.
- **Microsoft Fluent design language** end-to-end — Mica gradient backgrounds, acrylic frosted-glass cards, deep-navy + accent-red palette, consistent typography across both web UI and slide deck.
- **Deployable in one command** — `deploy2.sh` is idempotent and only touches its own nginx block (`^~ /guoan/`, leaves the rest of your config alone).

---

## 🛠️ Tech Stack

| Layer       | Stack                                                       |
| ----------- | ----------------------------------------------------------- |
| Frontend    | HTML + Tailwind CSS (CDN) + vanilla JS + jsQR + getUserMedia |
| Backend     | Python 3.10+, Flask, requests                               |
| AI          | OpenAI-compatible vision model (GPT-4o / GPT-5 family)      |
| Deck gen    | `gpt-image-1` image-edit endpoint, Pillow, python-pptx       |
| Infra       | nginx (subpath isolation), systemd, Cloudflare Tunnel       |
| Crypto / ID | QR (Reed-Solomon ECC-H) → on-chain anchor (out of scope here) |

---

## 🗺️ Roadmap

- [ ] On-chain anchoring (current demo stops at QR; ledger writes are stubbed)
- [ ] Edge-side test-strip CV for offline / no-network checkouts
- [ ] Multi-tenant per-orchard onboarding portal
- [ ] Cold-chain telemetry ingestion (温度 / 湿度 / 路径)
- [ ] Open dataset of calibrated colloidal-gold strip photographs

---

## 🤝 Contributing

PRs welcome. Please:

1. Open an issue describing the change.
2. Keep PRs scoped — UI / backend / deck / infra in separate PRs.
3. Don't commit anything under `photos/`, `slides/`, or `*.pptx` (already gitignored).
4. Don't paste API keys in code, ever — `.env` only.

---

## 📜 License

[MIT](./LICENSE).

The reference photographs of the 2026 Zhangzhou incident are **not** included in this repository for copyright reasons; sources are cited at runtime through the upstream news coverage. If you need them for testing, fetch them yourself under your jurisdiction's fair-use terms.

---

## 🙏 Acknowledgments

- Microsoft Fluent Design System for the visual language.
- OpenAI `gpt-image-1` image-edit endpoint — the bit that made the deck pipeline work.
- The fruit growers of southern Fujian — this project exists because of you.
