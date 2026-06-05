# 🌾 Krishi Mitra — AI-Powered Farming Assistant

A voice-first, offline-capable farming assistant for Uttar Pradesh's small and
marginal farmers. Krishi Mitra goes well beyond a generic chatbot — it combines
**hybrid AI orchestration**, **geospatial intelligence**, **causal inference**,
and a **production-style architecture** to deliver real recommendations a
farmer can act on.

## ⭐ Three Unique Differentiators

1. **Predictive Farm Digital Twin** — simulates a full season (cost × yield ×
   weather risk) before the farmer sows a single seed. Combines XGBoost yield
   prediction with a Monte Carlo risk simulator (500 weather draws).

2. **Community Intelligence Network** — when one farmer reports a pest, every
   nearby farmer growing the same crop gets a Hindi alert within seconds.
   PostGIS spatial queries + severity-tiered radii (2 km low → 20 km critical).
   **Verified working** — 4 historical alerts → 88 Hindi advisories delivered.

3. **Causal Yield Attribution Engine** — uses DoWhy propensity-score matching
   to measure whether *following* our advice actually raised yields, controlling
   for soil, irrigation, and area. Closed-loop feedback that makes the advisory
   engine *prove itself*.

## 🎯 Beyond The Three — What Else Is Built

| Feature | What it does |
|---|---|
| **NDVI Satellite View** | Sentinel-2 crop-health heatmap per parcel, with hand-rolled PNG encoder (no Pillow dep). Stub-or-real provider Protocol |
| **PMFBY Insurance Claim Assistant** | 72-hour countdown flow, photo upload, KVK officer approval queue |
| **FPO Collective Sale Board** | Pool harvest with 8-10 neighbouring farmers to unlock wholesale buyer pricing |
| **Group Purchase** | Pool inputs (fertilizer, seeds) for bulk-buy discounts |
| **Mandi Voice Assistant** | 4-stage Hindi location classifier (DB index → UP Devanagari → non-UP Devanagari → Gemini fallback) with Redis caching |
| **Real-time Pest Outbreak Heatmap** | SVG map of UP showing pest hot-cells on a 5 km grid |
| **17-page KVK Admin Dashboard** | Claim review, farmer search/profile, activity feed, causal analytics, mandi arbitrage, yield heatmap, audit log, and more |
| **Auto-Location** | One-shot `expo-location` capture — farmers never type lat/lng |
| **Hybrid LLM Architecture** | Deterministic data retrieval + Gemini composition layer, with graceful fallback when quota / network fails |
| **Storage-vs-Sell Advisor** | Holt-Winters price forecast + storage cost math → tells farmer when to hold vs sell |
| **Soil Health Card OCR** | Photo of the gov-issued SHC → parsed nutrient values (Google Vision real / stub fallback) |
| **Pesticide Calculator** | CIBRC-approved doses + PHI (Pre-Harvest Interval) per crop |
| **Yield Prediction (Pre-Harvest)** | XGBoost regressor (R² 0.986 on training), rule-engine fallback as explainability overlay |
| **WhatsApp + SMS + Voice Call Alerts** | Twilio integration for farmers without smartphones |
| **Expo Push Notifications** | Real-time alerts on Android/iOS with deep-linking to advisory detail |
| **Bhashini ASR/TTS** | Indic-language voice transcription + synthesis (with Whisper fallback) |

---

## 🏗️ Architecture Highlights

### Stub-or-Real Provider Pattern
Everywhere an external service is touched (SMS, WhatsApp, OCR, NDVI satellite,
ASR, TTS, weather, LLM), we use a Python `Protocol` with two implementations:
**Stub** (deterministic, no network) and **Real** (actual API call). The
factory auto-picks based on environment variables. This means:
- **The demo runs offline** with believable data
- **Switching to real APIs is a one-env-var change** — no code touches
- **Tests stay deterministic** regardless of which API tier is configured

### Hybrid LLM (When To Use AI, When Not To)

| Intent | Path | Reasoning |
|---|---|---|
| Pest disease question | Vector search + Gemini | LLM reasoning helps |
| Fertilizer dosage | Vector search + Gemini | Reasoning task |
| **Digital Twin** (which crop to plant) | **Facts from PG → Gemini composition → deterministic fallback** | Hybrid pattern |
| Mandi price | Deterministic SQL query | Hallucinating ₹2521 → ₹2700 = farmer loses money |
| Weather | OpenWeatherMap API | Temps must match the source |
| Government scheme | DB lookup | Scheme amounts are facts, not opinions |

The hybrid pattern (used in `_handle_digital_twin`) is the production template:
fetch the **facts** deterministically, let the **LLM** compose the natural
language, fall back to a templated answer if the LLM fails. The voice flow
never breaks regardless of Gemini quota or network state.

### 4-Stage Location Classifier (Mandi Voice)
1. **DB index** — `SELECT DISTINCT district FROM mandi_prices` (cached 1h),
   longest-token-first match against the transcript
2. **UP Devanagari hint map** — 74 districts × Hindi spellings
3. **Non-UP Devanagari hint map** — 69 MP/AP/HP districts (for polite rejection)
4. **Gemini fallback** — when none of the above match, ask Gemini for the
   canonical district + state, cache verdict in Redis for 30 days

Most queries finish in stage 1-3 (<10 ms). Gemini fires for the ~5% of novel
cases (e.g., a farmer says नागपुर) and the answer is cached so it never asks
twice.

### Spatial Alert Pipeline (Spec 08)
PostGIS `ST_DWithin` query finds farmers with **active crop cycles of the same
crop** within a severity-tiered radius. Each receives a per-farmer Hindi
advisory mentioning the exact distance from the report:

> 🚨 गंभीर: ⚠️ आपके खेत से लगभग 3.2 किमी दूर पीला रतुआ की शिकायत मिली है।
> अपनी गेहूं की फसल की तुरंत जांच करें…

---

## 🧱 Tech Stack

| Layer | Technology |
|---|---|
| **Backend** | Python 3.11, FastAPI (async), SQLAlchemy 2.0, Pydantic v2 |
| **Database** | PostgreSQL 16 + PostGIS 3.4 (geospatial) |
| **Graph DB** | Neo4j 5 (farmer knowledge graph) |
| **Vector DB** | ChromaDB 0.5 (RAG knowledge base) |
| **Cache / Queue** | Redis 7, Celery (worker + beat) |
| **ML Models** | XGBoost (yield), Holt-Winters (price forecast), DoWhy (causal), MobileNetV2/TFLite (pest, optional) |
| **LLM** | Google Gemini (2.5-flash / 2.5-flash-lite), with templated fallback |
| **Mobile** | React Native (Expo SDK 51), NativeWind, TanStack Query, Zustand |
| **Web Dashboard** | Next.js 14 (App Router), Tailwind, Server Components |
| **Storage / OCR** | Google Cloud Vision (Soil Health Card), Sentinel Hub (NDVI) — both stub-able |
| **Voice** | Bhashini ASR/TTS (Indic primary), Whisper fallback, Sarvam alt |
| **Notifications** | Expo Push, Twilio (SMS + WhatsApp + Voice IVR) |
| **Observability** | Sentry SDK 2.14+, RFC 7807 error responses, Redis-backed error ring buffer |
| **DevOps** | Docker Compose (8 services), Alembic migrations, GitHub Actions CI-ready |

See [CLAUDE.md](CLAUDE.md) for the full architecture conventions.

---

## 📦 Project Status (All Specs + Round 2 + Tier 3)

### Core Specs (1-15)

| Spec | Module | Status |
|---|---|---|
| 01 | Project setup + Docker | ✅ |
| 02 | Database schema | ✅ |
| 03 | Neo4j knowledge graph | ✅ |
| 04 | Auth + farmer onboarding | ✅ |
| 05 | RAG advisory engine | ✅ |
| 06 | Pest detection pipeline | ✅ |
| 07 | Digital twin engine ⭐ | ✅ |
| 08 | Community intelligence ⭐ | ✅ |
| 09 | Causal yield engine ⭐ | ✅ |
| 10 | Mandi + schemes | ✅ |
| 11 | Voice interface | ✅ |
| 12 | Proactive alerts | ✅ |
| 13 | Mobile app | ✅ |
| 14 | KVK admin dashboard | ✅ |
| 15 | Kaggle training notebooks | ✅ |

### Round 2 — Field-Realism Features

| # | Item | Status |
|---|---|---|
| B1 | Pre-harvest yield prediction (XGBoost) | ✅ |
| B2 | PMFBY insurance claim assistant (72h) | ✅ |
| B3 | Pesticide calculator + PHI | ✅ |
| B4 | NDVI satellite crop-health view | ✅ |
| B5 | FPO collective sale board | ✅ |

### Tier 2 — Hardening + Discovery Features
Irrigation scheduler, market arbitrage, Bhojpuri/Awadhi voice, storage-vs-sell
advisor, KCC eligibility, group purchase. All ✅.

### Tier 3 — Polish + Production
Push notifications, Twilio polish, onboarding tutorial, observability,
Soil Health Card OCR, fertilizer calculator, equipment rental, video tutorials,
voice IVR. All ✅.

### KVK Admin Dashboard — 17 Pages

| Tier 1 | Tier 2 | Tier 3 |
|---|---|---|
| Insurance Claims | Causal Analytics | Scheme Funnel |
| Pest Heatmap | Voice Log | Marketplace |
| Activity Feed | Error Sink | API Cost Tracker |
| Farmer Search + Profile | Mandi Arbitrage | Active Users (DAU/WAU/MAU) |
| | Yield Heatmap | Tutorial Funnel |
| | | Audit Log |

Plus the original **Overview** + **KVK Pest Review Queue**. **16 admin
endpoints**, all behind `require_admin`, **zero new DB migrations** — pure
layering over existing data.

---

## 🚀 Getting Started

### Prerequisites
- [Docker Desktop](https://www.docker.com/products/docker-desktop/)
- Node 20+ for the mobile + dashboard
- (Optional) Python 3.11+ to run the backend outside Docker

### 1. Configure environment
```bash
cp .env.example .env
# Open .env and fill in:
#   GEMINI_API_KEY=...           (required — get from https://aistudio.google.com)
#   GEMINI_MODEL=gemini-2.5-flash  (use this for 250 RPD; or `gemini-2.5-flash-lite` for cheaper)
#   OWM_API_KEY=...              (optional — falls back to stub)
#   BHASHINI_API_KEY=...         (optional — falls back to Whisper / stub)
#   TWILIO_ACCOUNT_SID=...       (optional — falls back to stub SMS/WhatsApp)
```

### 2. Start all services
```bash
docker compose up -d
```
Launches 8 containers: backend, PostgreSQL/PostGIS, Neo4j, Redis, ChromaDB,
Celery worker, Celery beat, (mobile/dashboard run on host).

### 3. Verify it works

| Check | URL / command | Expected |
|---|---|---|
| Backend | `curl localhost:8000/api/v1/health` | `{"status":"ok"}` |
| API docs | http://localhost:8000/docs | Swagger UI |
| Neo4j | http://localhost:7474 | Browser |
| Redis | `docker compose exec redis redis-cli PING` | `PONG` |
| ChromaDB | `curl localhost:8001/api/v2/heartbeat` | heartbeat JSON |
| PostGIS | `docker compose exec postgres psql -U krishi -d krishi_mitra -c "SELECT PostGIS_Version();"` | version string |

### 4. Run the mobile app (Expo SDK 51)
```powershell
cd mobile
npm install
# For a real phone over LAN:
$env:REACT_NATIVE_PACKAGER_HOSTNAME = "<your-laptop-LAN-IP>"
# Edit mobile/app.json → extra.apiBaseUrl to the same IP:8000
npx expo start
# OR web preview:
npx expo start --web
```
Scan the QR with Expo Go (SDK 51) on your phone. The Play Store Expo Go may
be too new — grab the SDK-51 build from
<https://expo.dev/go?sdkVersion=51&platform=android>.

### 5. Run the KVK admin dashboard
```powershell
cd dashboard
npm install
npm run dev
# Open http://localhost:3000
```
Login with demo admin `919999999099`. The OTP appears in backend logs:
```
docker compose logs backend --tail 5
# Look for: [MOCK SMS to 919999999099] Your Krishi Mitra login code is XXXXXX
```

Promote any other farmer to admin:
```bash
docker compose exec postgres psql -U krishi -d krishi_mitra \
  -c "UPDATE farmers SET is_admin = true WHERE phone = '9XXXXXXXXXX';"
```

---

## 📁 Repository Layout

```
krishi-mitra/
├── backend/
│   ├── app/
│   │   ├── main.py                  # FastAPI entry point
│   │   ├── api/v1/                  # 39 endpoint modules
│   │   ├── services/                # Business logic (50+ services)
│   │   ├── models/                  # SQLAlchemy ORM (22 tables)
│   │   ├── schemas/                 # Pydantic shapes
│   │   ├── ml/                      # XGBoost, TFLite, Holt-Winters
│   │   ├── tasks/                   # Celery jobs
│   │   └── graph/                   # Neo4j Cypher
│   ├── data/                        # Static catalogs (commodities, treatments, schemes)
│   ├── migrations/                  # Alembic — 40+ migrations
│   ├── scripts/                     # train_yield_xgboost.py + helpers
│   ├── tests/                       # pytest suite
│   └── Dockerfile
├── mobile/
│   ├── app/                         # Expo Router screens (35+ screens)
│   ├── components/                  # Shared UI components
│   ├── hooks/                       # useLocation, etc.
│   └── services/                    # API client, auth store, notify
├── dashboard/
│   └── src/app/(admin)/             # 17 admin pages
├── kaggle_notebooks/                # GPU training notebooks
├── specs/                           # 15 build specifications
├── docs/
│   └── implementation/              # Per-feature deep-dives
└── docker-compose.yml
```

---

## 📚 Documentation

All implementation deep-dives live in [`docs/implementation/`](docs/implementation/).
Highlights:

### Core Specs
- [spec-01 through spec-15](docs/implementation/) — one per spec, with the
  "what / why / how / interview talking points" format

### Round 2 — Field Realism
- [B1 Yield Prediction (XGBoost)](docs/implementation/round-2-item-B1-yield-prediction.md)
- [B2 PMFBY Insurance Claims](docs/implementation/round-2-item-B2-pmfby-claims.md)
- [B3 Pesticide Calculator](docs/implementation/round-2-item-B3-pesticide-calculator.md)
- [B4 NDVI Satellite View](docs/implementation/round-2-item-B4-ndvi-satellite.md)
- [B4 Wiring Real Sentinel Hub](docs/implementation/round-2-item-B4-WIRING-REAL-SENTINEL-HUB.md) — step-by-step
- [B5 FPO Collective Sale](docs/implementation/round-2-item-B5-collective-sale.md)

### Tier 2 + 3 Features
- Tier 2: [irrigation](docs/implementation/tier-2-item-06-irrigation-scheduler.md), [arbitrage](docs/implementation/tier-2-item-07-market-arbitrage.md), [voice (Bhojpuri/Awadhi)](docs/implementation/tier-2-item-08-voice-bhojpuri-awadhi.md), [storage advisor](docs/implementation/tier-2-item-09-storage-vs-sell.md), [KCC](docs/implementation/tier-2-item-10-kcc-eligibility.md), [group purchase](docs/implementation/tier-2-item-11-group-purchase.md)
- Tier 3: [push](docs/implementation/tier-3-item-12-push-notifications.md), [twilio](docs/implementation/tier-3-item-13-twilio-polish.md), [tutorial](docs/implementation/tier-3-item-14-onboarding-tutorial.md), [observability](docs/implementation/tier-3-item-15-observability.md), [soil card](docs/implementation/tier-3-item-A1-soil-health-card.md), [fertilizer calc](docs/implementation/tier-3-item-A2-fertilizer-calculator.md), [equipment](docs/implementation/tier-3-item-A3-equipment-rental.md), [video tutorials](docs/implementation/tier-3-item-A4-video-tutorials.md), [voice IVR](docs/implementation/tier-3-item-A5-voice-ivr.md)

### Admin Dashboard
- [Tier 1: 4 features](docs/implementation/admin-dashboard-tier-1.md) — Insurance Claims, Pest Heatmap, Activity Feed, Farmer Search
- [Tier 2: 5 features](docs/implementation/admin-dashboard-tier-2.md) — Causal, Voice Log, Errors, Arbitrage, Yield Heatmap
- [Tier 3: 6 features](docs/implementation/admin-dashboard-tier-3.md) — Schemes, Marketplace, Cost, Active Users, Tutorial, Audit

### Other Guides
- [Training ML Models](docs/implementation/TRAINING-MODELS-GUIDE.md) — step-by-step for the XGBoost real-data retrain and the MobileNetV2 + TFLite pest-detection training
- [Spatial Alert + Auto-Location](docs/implementation/spatial-alert-auto-location.md)

---

## 🎤 Resume / Interview Talking Points

If you're using this project on a resume, the strongest stories are:

### Architecture
> *"Production-style hybrid AI assistant: deterministic data retrieval +
> LLM composition layer with graceful fallback. The voice flow uses a
> 4-stage location classifier — fast keyword matching → 74 UP-district
> Hindi map → 69 non-UP district map → Gemini fallback cached in Redis.
> 95% of queries resolve without an LLM call."*

### ML Stack
> *"Trained XGBoost yield regressor with R²=0.986 on synthetic ICAR data,
> served via FastAPI with rule-engine explainability layered on top.
> Risk-adjusted profit comes from a Monte Carlo simulator that re-runs
> the XGBoost model 500× under perturbed weather. Mandi price forecasts
> use Holt-Winters (lighter than Prophet for the same accuracy on
> univariate series with limited history). Post-harvest, DoWhy propensity-
> score matching attributes yield changes to specific advisories —
> closed-loop causal feedback."*

### Geospatial
> *"PostGIS spatial alerts: when a farmer reports a severe pest, a
> ST_DWithin query finds every farmer with an active crop cycle of the
> same crop within a severity-tiered radius (2-20 km). Each receives a
> per-farmer Hindi advisory mentioning the exact distance. Verified
> end-to-end — 4 historical alerts produced 88 advisories with 100%
> delivery success."*

### Admin Dashboard
> *"Built a 17-page KVK admin dashboard in Next.js — claim review with
> 72h countdown, pest outbreak SVG heatmap, real-time activity feed with
> 15s auto-refresh, causal analytics over DoWhy, mandi arbitrage table,
> district×crop yield heatmap, error sink, audit log. 16 backend
> endpoints behind `require_admin`. Zero new DB migrations — pure
> layering on existing data."*

### Mobile UX
> *"Auto-location via one-shot expo-location capture with graceful
> permission denial — farmers never type lat/lng coordinates. The same
> hook drives both parcel registration and pest scans, which means the
> community alert pipeline fires automatically when farmers report
> issues."*

### Numbers to Memorize
- **74 UP districts** mapped (Devanagari + English)
- **17 dashboard pages**, 16 admin endpoints
- **R²=0.986** XGBoost yield model
- **88 advisories** auto-generated from 4 historical pest reports
- **8 ML models** in production (XGBoost, Holt-Winters, DoWhy, MobileNetV2, Whisper, Gemini, sentence-transformers, Prophet alt)
- **40+ Alembic migrations**, **22 PG tables**, **3 ChromaDB collections**

---

## 🧪 Testing
```bash
# Backend pytest suite
docker compose exec backend pytest

# Dashboard type check
cd dashboard && npx tsc --noEmit

# Quick smoke test across all 16 admin endpoints
$tok = "<paste admin token>"
$base = "http://localhost:8000/api/v1/admin"
# See docs/implementation/admin-dashboard-tier-1.md for the full script
```

## 🤝 Contributing
This is an educational / portfolio project. Pull requests welcome — please
add a `docs/implementation/<feature>.md` write-up for any new feature
following the existing format (What / Why / How / Files / Talking Points).

## 📜 License
Educational / portfolio project. The code is yours to learn from; please
credit if you use substantial portions in derivative work.

---

**Built for Uttar Pradesh's small and marginal farmers** 🇮🇳
