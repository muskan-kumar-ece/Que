# QUEBET AI Electronics Engineer — Full System Audit & Documentation
**Generated:** April 2, 2026  
**Version:** 2.1.0  
**Status:** Active Development → MVP-Ready

---

## TABLE OF CONTENTS

1. [Feature Inventory Table](#1-feature-inventory-table)
2. [System Architecture](#2-system-architecture)
3. [API Map](#3-api-map)
4. [Pipeline Breakdown](#4-pipeline-breakdown)
5. [AI System Design](#5-ai-system-design)
6. [Data Sources](#6-data-sources)
7. [Performance System](#7-performance-system)
8. [Frontend Structure](#8-frontend-structure)
9. [Completion Status](#9-completion-status)
10. [Improvement Areas](#10-improvement-areas)
11. [Technical Requirements Document (TRD)](#11-technical-requirements-document-trd)

---

## 1. FEATURE INVENTORY TABLE

| # | Feature Name | Description | Module | Backend File + Endpoint | Frontend Page | Status | Notes |
|---|---|---|---|---|---|---|---|
| 1 | **Circuit Diagnosis** | Ranked list of failure causes with multimeter check steps | Diagnosis | `ai/diagnose_prompt.py` · `POST /diagnose` | `/analyze` | Complete | Rule engine pre-check merges before AI results |
| 2 | **Quick Check** | Instant rule-engine-only checks, no AI, <50ms | Diagnosis | `ai/rule_engine.py` · `POST /quick-check` | — | Complete | Used for LED polarity, capacitor, I2C, SPI, etc. |
| 3 | **Risk Analyzer** | Scores circuit risk 0–100; lists risk entries with severity and fixes | Risk | `ai/risk_prompt.py` · `POST /analyze` | `/risk` | Complete | Rule engine pre-populates critical risks before AI |
| 4 | **Quick Risk** | Instant rule-engine risk scan, no AI | Risk | `ai/rule_engine.py` · `POST /quick-risk` | — | Complete | Catches LED-without-resistor, LiPo-without-BMS, mains voltage |
| 5 | **Debug Guide** | Step-by-step bench debugging plan for a described problem | Debug | `ai/debug_prompt.py` · `POST /debug-guide` | `/debug` | Complete | Cached; validates `steps` array in response |
| 6 | **Component Helper** | Specs, alternatives, India availability (Robu, Evelta, Amazon) | Component | `ai/component_service.py` · `POST /component` | `/component` | Complete | Local DB first, AI fallback; 8 components in static DB |
| 7 | **Image Analysis** | Vision AI reads circuit/PCB image → components, issues, observations | Image | `ai/image_service.py` · `POST /analyze-image` | `/image` | Complete | Pillow resize to ≤1280px; jpg/png/webp; NOT cached |
| 8 | **Smart Analysis** | Unified: text + optional image → issues, risks, suggestions, improvements, score | Smart | `ai/unified_prompt.py` · `POST /analyze-smart` | `/smart` | Complete | Two AI calls (unified + suggestion engine) with 180s timeout |
| 9 | **Suggestion Engine** | Generates 2–4 component replacements & design improvements with part numbers | Smart | `ai/suggestion_service.py` · `POST /suggest` | `/smart` (embedded) | Complete | Uses `call_ai_strong()` (gpt-4o) — gpt-5-mini silently fails for nested JSON |
| 10 | **Design Score Engine** | Keyword-heuristic circuit quality score (0–100) + projected improvement | Smart | `ai/score_engine.py` (pure logic, no endpoint) | `/smart` → `ScorePanel` | Complete | High issue −20, Medium −10, Low −5, each risk −10; grade: Excellent/Good/Risky/Poor |
| 11 | **PDF Report Generator** | Professional A4 PDF with cover, score table, issues, risks, improvements | Report | `utils/report_generator.py` · `POST /generate-report` | `/smart` → "Download Report" button | Complete | Uses reportlab; binary proxy in Express; timestamped filename |
| 12 | **Rule Engine** | Pre-LLM deterministic checks for 9 component categories | Cross-cutting | `ai/rule_engine.py` | — | Complete | LED, LiPo, caps, crystal, regulator, MOSFET, I2C, SPI, GND |
| 13 | **In-Memory Cache** | SHA-256 keyed, 10-min TTL, max 200 entries with eviction | Cross-cutting | `main.py` → `_cache_get/_cache_set` | — | Complete | Image analysis is deliberately NOT cached |
| 14 | **Static Components DB** | Curated specs for 8 common parts, India pricing, common issues | Component | `ai/components_db.py` | — | Complete | LM7805, LED, NE555, L298N, BC547, ESP32, Arduino Uno, LM358 |
| 15 | **Home / Landing Page** | Product overview with feature navigation cards | UI | — | `/` | Complete | Dark circuit-board theme |
| 16 | **Progressive Loader** | Step-by-step loading indicator with substep messages | UI | — | Shared component | Complete | `ProgressiveLoader.tsx` |

---

## 2. SYSTEM ARCHITECTURE

### 2.1 Written Explanation

QUEBET is a three-tier system:

**Tier 1 — React Frontend** (`artifacts/quebet-frontend`)  
Built with React + Vite + TypeScript. Uses `wouter` for client-side routing, TailwindCSS + shadcn/ui for components, and a dark circuit-board theme. Communicates exclusively with the Express proxy — never directly with the Python API or OpenAI.

**Tier 2 — Express.js Proxy / API Server** (`artifacts/api-server`)  
Built with Fastify/Express on Node.js. Listens on port 8080. Serves the Express API, hosts all route proxying logic. Translates REST requests from the frontend into HTTP calls to the Python backend. Handles binary response routing (PDF) separately from JSON responses. All timeouts, request logging, and error formatting at this layer.

**Tier 3 — FastAPI Python Backend** (`artifacts/quebet-api`)  
Built with FastAPI + uvicorn. Listens on port 8000 (internal only). Contains all AI logic, rule engine, scoring, PDF generation, and response validation. Calls OpenAI via the Replit AI Integrations proxy rather than directly.

**AI Layer — OpenAI via Replit Integration**  
The Replit AI Integrations proxy handles authentication (API key injected as env vars). Two model tiers are used: `gpt-5-mini` for fast structured tasks and `gpt-4o` for vision, complex nested JSON (suggestion engine), and JSON recovery retries.

### 2.2 Text Diagram

```
┌──────────────────────────────────────────────────────────────┐
│                     USER BROWSER                             │
│              React + Vite SPA (wouter routing)               │
│  /  /analyze /risk /debug /component /image /smart          │
└───────────────────────────┬──────────────────────────────────┘
                            │  HTTPS (Replit proxy)
                            ▼
┌──────────────────────────────────────────────────────────────┐
│             EXPRESS.JS API SERVER  (port 8080)               │
│   /api/quebet/*  →  proxyPost() / proxyBinaryPost()          │
│   Timeouts: 5s (quick) / 60s (component) / 90s (image)      │
│             120s (diagnose/analyze/debug) / 180s (smart)     │
└───────────────────────────┬──────────────────────────────────┘
                            │  HTTP  localhost:8000
                            ▼
┌──────────────────────────────────────────────────────────────┐
│              FASTAPI PYTHON BACKEND  (port 8000)             │
│                                                              │
│  ┌─────────────┐  ┌──────────────┐  ┌──────────────────────┐│
│  │ Rule Engine │  │  In-Memory   │  │   Pydantic Request   ││
│  │ (instant)   │  │  Cache       │  │   Validation         ││
│  │ rule_engine │  │  SHA-256 key │  │   + validators.py    ││
│  │ .py         │  │  10-min TTL  │  │                      ││
│  └──────┬──────┘  └──────────────┘  └──────────────────────┘│
│         │                                                     │
│  ┌──────▼─────────────────────────────────────────────────┐  │
│  │                   AI LAYER                              │  │
│  │  call_ai()          → gpt-5-mini  (fast, text JSON)    │  │
│  │  call_ai_strong()   → gpt-4o      (complex nested JSON) │  │
│  │  call_ai_with_image()→ gpt-4o     (vision + JSON)      │  │
│  │  2-attempt retry: parse → JSON-fix → raise ValueError   │  │
│  └──────────────────────────┬─────────────────────────────┘  │
│                             │                                  │
│  ┌──────────────────────────▼─────────────────────────────┐  │
│  │               REPLIT AI INTEGRATIONS PROXY              │  │
│  │   AI_INTEGRATIONS_OPENAI_BASE_URL / API_KEY            │  │
│  └──────────────────────────┬─────────────────────────────┘  │
└─────────────────────────────┼──────────────────────────────── ┘
                              │  HTTPS
                              ▼
                      OpenAI API  (gpt-5-mini / gpt-4o)
```

### 2.3 AI Layer Detail

| Layer | Tool | Purpose |
|---|---|---|
| **Rule Engine** | `rule_engine.py` | Keyword pattern matching — zero latency, no AI |
| **Static DB** | `components_db.py` | Pre-loaded component specs — zero latency, no AI |
| **LLM (fast)** | `call_ai()` via `gpt-5-mini` | Diagnosis, risk, debug, component fallback — structured JSON |
| **LLM (strong)** | `call_ai_strong()` via `gpt-4o` | Suggestion engine — nested JSON arrays of objects |
| **Vision** | `call_ai_with_image()` via `gpt-4o` | Image analysis — multimodal input (image + text) |
| **Score Engine** | `score_engine.py` (pure Python) | Circuit quality scoring — pure keyword heuristics, no AI |
| **Report Generator** | `report_generator.py` (reportlab) | PDF assembly — pure Python, no AI |

---

## 3. API MAP

All routes are available at `/api/quebet/<route>` via Express, which proxies to `localhost:8000/<route>` on FastAPI.

| Route | Method | Express Timeout | Input Schema | Output Shape | Purpose | Service File |
|---|---|---|---|---|---|---|
| `GET /` | GET | — | none | `{ status, service, version }` | Health check | `main.py` |
| `POST /quick-check` | POST | 5s | `{ problem, components, description }` | `{ checks: [{step, expected_result}] }` | Instant rule-engine checks, no AI | `ai/rule_engine.py` |
| `POST /quick-risk` | POST | 5s | `{ components, description }` | `{ risks: [{title, severity, description, affected_components}] }` | Instant rule-engine risks, no AI | `ai/rule_engine.py` |
| `POST /diagnose` | POST | 120s | `{ problem, components, description }` | `{ issues, checks, confidence }` | AI circuit diagnosis with ranked causes | `ai/diagnose_prompt.py` |
| `POST /analyze` | POST | 120s | `{ components, description }` | `{ score (0–100), risks, fixes }` | AI risk scoring and fix recommendations | `ai/risk_prompt.py` |
| `POST /debug-guide` | POST | 120s | `{ problem, issues }` | `{ steps: [{action, tool, expected}] }` | AI step-by-step bench debugging plan | `ai/debug_prompt.py` |
| `POST /component` | POST | 60s | `{ component }` | `{ source: "database"\|"ai", data: {specs, alternatives, availability, common_issues} }` | Component specs and India sourcing | `ai/component_service.py` + `ai/components_db.py` |
| `POST /analyze-image` | POST | 90s | `{ image_data (base64 data URL), filename }` | `{ components_detected, issues, observations }` | Vision AI circuit image scan | `ai/image_service.py` |
| `POST /analyze-smart` | POST | 180s | `{ problem, components, image_data? }` | `{ issues, risks, suggestions, improvements, score: {current, improved, gain, grade}, confidence, image_used }` | Unified smart analysis (two AI calls) | `ai/unified_prompt.py` + `ai/suggestion_service.py` + `ai/score_engine.py` |
| `POST /suggest` | POST | 60s | `{ problem, components, issues[], risks[] }` | `{ improvements: [{problem, suggestion, replacement, reason}] }` | Standalone suggestion engine | `ai/suggestion_service.py` |
| `POST /generate-report` | POST | 30s | `{ issues[], risks[], suggestions[], improvements[], score: {}, confidence }` | Binary PDF bytes | Professional A4 PDF report | `utils/report_generator.py` |

### Response envelope (all JSON endpoints)

```json
{
  "success": true | false,
  "data": { ... } | null,
  "error": null | "error message string"
}
```

The `/generate-report` endpoint is the only exception — it returns raw PDF bytes with `Content-Type: application/pdf` and a `Content-Disposition: attachment` header.

---

## 4. PIPELINE BREAKDOWN

### 4.1 Diagnose Pipeline

```
POST /diagnose
    │
    ├─ Pydantic validation (problem, components, description — all required, non-empty)
    │
    ├─ Cache lookup  →  SHA-256(problem + components + description)
    │   └─ HIT → return cached result immediately
    │
    ├─ Rule Engine  →  get_rule_based_checks(components, description)
    │   └─ Keyword scan: LED, capacitor, crystal, regulator, MOSFET, I2C, SPI...
    │   └─ Produces list of deterministic {step, expected_result} check dicts
    │
    ├─ build_diagnose_prompt(problem, components, description)
    │   └─ "Expert electronics engineer" persona
    │   └─ Asks for: issues (ranked by likelihood), checks (multimeter steps), confidence
    │
    ├─ call_ai(prompt)  →  gpt-5-mini
    │   ├─ Attempt 1: send prompt → parse JSON
    │   └─ Attempt 2 (if parse fails): "fix this JSON" prompt → parse again
    │   └─ Raises: ValueError | TimeoutError | RuntimeError
    │
    ├─ validate_diagnose(ai_result)
    │   └─ Checks: issues is list, checks is list, confidence is str
    │
    ├─ Merge rule checks → prepend rule_checks to AI checks list
    │
    ├─ Cache set  →  store result for 10 minutes
    │
    └─ Return ok({ issues, checks, confidence, rule_checks_added? })
```

### 4.2 Risk Pipeline

```
POST /analyze
    │
    ├─ Pydantic validation (components, description — required, non-empty)
    │
    ├─ Cache lookup  →  SHA-256(components + description)
    │
    ├─ Rule Engine  →  get_rule_based_risks(components, description)
    │   └─ Checks: LED without resistor (high), LiPo without BMS (critical), mains voltage (critical)
    │
    ├─ build_risk_prompt(components, description)
    │   └─ Asks for: score (0–100), risks [{title, severity, description, affected_components}], fixes
    │
    ├─ call_ai(prompt)  →  gpt-5-mini
    │   └─ 2-attempt JSON retry flow
    │
    ├─ validate_analyze(ai_result)
    │   └─ Checks: score is number, risks is list, fixes is list
    │
    ├─ Merge rule risks → prepend to AI risks list
    │
    ├─ Cache set
    │
    └─ Return ok({ score, risks, fixes, rule_risks_added? })
```

### 4.3 Debug Pipeline

```
POST /debug-guide
    │
    ├─ Pydantic validation (problem, issues — required, non-empty)
    │
    ├─ Cache lookup  →  SHA-256(problem + issues)
    │
    ├─ build_debug_prompt(problem, issues)
    │   └─ Asks for: ordered steps [{action, tool, expected}]
    │
    ├─ call_ai(prompt)  →  gpt-5-mini
    │   └─ 2-attempt JSON retry flow
    │
    ├─ validate_debug_guide(ai_result)
    │   └─ Checks: steps is list
    │
    ├─ Cache set
    │
    └─ Return ok({ steps, ... })
```

### 4.4 Component Pipeline

```
POST /component
    │
    ├─ Pydantic validation (component — required, max 100 chars)
    │
    ├─ Cache lookup  →  SHA-256(component.upper())
    │
    ├─ Static DB lookup  →  COMPONENTS_DB[component.upper()]
    │   └─ HIT: return { source: "database", data: {...} }  (instant, no AI)
    │
    ├─ [DB MISS] build_component_prompt(component_name)
    │   └─ Asks AI for: name, type, description, specs[], alternatives[], availability{}, common_issues[]
    │
    ├─ call_ai(prompt)  →  gpt-5-mini
    │   └─ 2-attempt JSON retry flow
    │
    ├─ Normalise: ensure "name" key is set
    │
    ├─ Cache set
    │
    └─ Return ok({ source: "ai", data: { specs, alternatives, availability, common_issues } })
```

### 4.5 Image Analysis Pipeline

```
POST /analyze-image
    │
    ├─ Pydantic validation (image_data must start with "data:image/")
    │
    ├─ MIME check: only jpeg / jpg / png / webp accepted
    │
    ├─ Size check: approx decoded bytes must be < 10MB
    │
    ├─ Pillow resize: if longest edge > 1280px → scale down (LANCZOS), re-encode at quality 85
    │   └─ Fallback: use original if Pillow fails
    │
    ├─ build_image_analysis_prompt()
    │   └─ Asks for: components_detected[], issues[], observations[]
    │
    ├─ call_ai_with_image(processed_url, prompt)  →  gpt-4o (vision)
    │   ├─ Attempt 1: vision call → parse JSON
    │   └─ Attempt 2 (if parse fails): text-only JSON-fix call → parse again
    │
    ├─ [NOT CACHED — every image is unique]
    │
    └─ Return ok({ components_detected, issues, observations })
```

### 4.6 Smart Analysis Pipeline

```
POST /analyze-smart
    │
    ├─ Pydantic validation (problem, components — required; image_data — optional)
    │
    ├─ STEP 1: Core analysis
    │   ├─ [With image]  prepare_image() → validate + resize
    │   │                call_ai_with_image(processed_image, unified_prompt)  → gpt-4o
    │   └─ [Text only]   call_ai(unified_prompt)  → gpt-5-mini
    │       └─ unified_prompt asks for: issues[], risks[], suggestions[], confidence
    │
    ├─ STEP 2: Suggestion Engine  (non-fatal — error is logged, not surfaced)
    │   ├─ get_suggestions(problem, components, issues, risks)
    │   │   └─ _build_suggest_prompt() — asks for improvements[{problem, suggestion, replacement, reason}]
    │   │   └─ call_ai_strong(prompt)  → gpt-4o  (text-only, handles nested JSON)
    │   │       ├─ Attempt 1: gpt-4o call → parse JSON
    │   │       └─ Attempt 2 (if fails): gpt-4o JSON-fix call → parse again
    │   └─ Normalise: ensure all 4 keys present per improvement object
    │
    ├─ STEP 3: Score Engine  (pure logic, always succeeds)
    │   ├─ calculate_score(issues, risks)
    │   │   └─ keyword classify each issue → high/medium/low
    │   │   └─ deduct: high −20, medium −10, low −5, each risk −10
    │   │   └─ clamp to [0, 100], assign grade
    │   └─ calculate_improved_score(score, len(improvements))
    │       └─ +8 per improvement (≤4), +6 per improvement (>4), max +40
    │
    ├─ [NOT CACHED — smart analysis results are not reused]
    │
    └─ Return ok({
           issues, risks, suggestions, improvements,
           score: { current, improved, gain, grade },
           confidence, image_used
       })
```

---

## 5. AI SYSTEM DESIGN

### 5.1 Model Usage

| Model | Used For | Why |
|---|---|---|
| `gpt-5-mini` | `/diagnose`, `/analyze`, `/debug-guide`, `/component` (fallback) | Fast, cost-efficient, reliable for flat JSON objects |
| `gpt-4o` | `/analyze-image` (vision), suggestion engine, all JSON-fix retries | Vision capability; reliably handles nested arrays of objects |

**Critical constraint discovered during development:** `gpt-5-mini` silently returns `None` or empty content when asked for nested JSON arrays of objects (e.g., `improvements: [{...}, {...}]`). The fix was `call_ai_strong()` — which forces `gpt-4o` even for text-only calls when complex JSON structure is required.

### 5.2 Prompt Architecture

Every prompt follows this pattern:

1. **Persona declaration** — "You are a senior electronics engineer with 20+ years experience..."
2. **Context injection** — problem description, component list, and/or issues/risks
3. **Step-by-step instructions** — numbered analysis steps to guide reasoning
4. **JSON schema enforcement** — exact JSON structure shown as a template with field descriptions
5. **Hard constraint** — "Return ONLY valid JSON. No markdown, no explanation, no text outside the JSON object."

Prompts are assembled in dedicated builder files (`diagnose_prompt.py`, `risk_prompt.py`, `debug_prompt.py`, `unified_prompt.py`, `image_prompt.py`, `component_prompt.py`, `suggestion_prompt.py`). This keeps `main.py` clean and makes prompts independently testable.

### 5.3 JSON Enforcement Strategy

```
1. Direct parse:   _try_parse_json(raw) → strips ```json...``` fences, json.loads()
2. Fix retry:      send "fix this broken JSON" prompt → parse again
3. Fail:           raise ValueError with truncated raw response for logging
```

The same 2-attempt strategy is used for `call_ai()`, `call_ai_strong()`, and `call_ai_with_image()`. The JSON-fix retry prompt is text-only even for vision failures, since the image is no longer needed for repair.

### 5.4 Error Taxonomy

| Exception | HTTP Status | Trigger |
|---|---|---|
| `TimeoutError` | 504 | `timeout` in exception message |
| `ValueError` | 502 | JSON parse failure after both attempts |
| `RuntimeError` | 502 | API call failure, non-timeout |
| `RequestValidationError` | 422 | Pydantic field validation failure |
| Unexpected `Exception` | 500 | Any other unhandled error |

### 5.5 Retry and Parsing Logic — Code Reference

```python
# ai_service.py — common pattern in call_ai(), call_ai_strong(), call_ai_with_image()

raw = _ai_call(messages)           # Attempt 1
parsed = _try_parse_json(raw)
if parsed:
    return parsed                  # Success

fix_prompt = "Fix this broken JSON: " + raw
retry_raw = _ai_call(fix_prompt)   # Attempt 2
parsed_retry = _try_parse_json(retry_raw)
if parsed_retry:
    return parsed_retry            # Recovered

raise ValueError(...)              # Both attempts failed
```

---

## 6. DATA SOURCES

### 6.1 Source Overview

| Source | Type | Location | Latency | AI Required |
|---|---|---|---|---|
| **Static Components DB** | Pre-coded Python dict | `ai/components_db.py` | ~0ms | No |
| **Rule Engine** | Keyword pattern matching | `ai/rule_engine.py` | <1ms | No |
| **gpt-5-mini** | LLM inference | OpenAI via Replit proxy | 5–30s | Yes |
| **gpt-4o (text)** | LLM inference | OpenAI via Replit proxy | 10–45s | Yes |
| **gpt-4o (vision)** | Multimodal inference | OpenAI via Replit proxy | 15–60s | Yes |
| **Score Engine** | Deterministic Python logic | `ai/score_engine.py` | ~0ms | No |
| **PDF Generator** | reportlab library | `utils/report_generator.py` | <500ms | No |
| **In-Memory Cache** | Python dict with TTL | `main.py` (_CACHE) | ~0ms | No |

### 6.2 Static Components DB — 8 components

| Component | Type |
|---|---|
| LM7805 | Linear Voltage Regulator |
| LED | Light Emitting Diode |
| NE555 | Timer IC |
| L298N | H-Bridge Motor Driver |
| BC547 | NPN BJT Transistor |
| ESP32 | WiFi + Bluetooth Microcontroller |
| ARDUINO UNO | Microcontroller Development Board |
| LM358 | Dual Operational Amplifier |

Each entry includes: `type`, `description`, `specs[]`, `alternatives[]`, `availability{robu, evelta, probots, amazon, local}`, `common_issues[]`.

### 6.3 Rule Engine Coverage — 9 categories

| Category | Trigger Keywords | Output Type |
|---|---|---|
| LED polarity | `led` | Check (diagnose) |
| Missing ground | `no ground`, `ground missing`, `missing gnd` | Check (diagnose) |
| LiPo battery | `lipo`, `lithium`, `li-ion`, `18650` | Check (diagnose) + Risk |
| Electrolytic cap polarity | `electrolytic`, `capacitor`, `cap`, `uf values` | Check (diagnose) |
| Crystal / oscillator | `crystal`, `oscillator`, `xtal`, `resonator` | Check (diagnose) |
| Voltage regulator | `regulator`, `ldo`, `7805`, `ams1117`, `buck`, `boost` | Check (diagnose) |
| MOSFET / BJT | `mosfet`, `transistor`, `bjt`, `npn`, `pnp` | Check (diagnose) |
| I2C protocol | `i2c`, `sda`, `scl` | Check (diagnose) |
| SPI protocol | `spi`, `mosi`, `miso`, `sclk`, `cs` | Check (diagnose) |
| LED without resistor | `led` AND NOT `resistor` | Risk (high) |
| LiPo without protection | `lipo/li-ion` AND NOT `bms/protection` | Risk (critical) |
| Mains voltage | `mains`, `230v`, `120v`, `ac line` | Risk (critical) |

### 6.4 How Sources Combine

```
User Input → Rule Engine (instant) → AI Prompt → AI Response → Merge → Validate → Cache → Return

Rule Engine output PREPENDS to AI output:
  - /diagnose: rule_checks added BEFORE ai.checks
  - /analyze:  rule_risks  added BEFORE ai.risks

This means deterministic checks always appear first in the list,
giving them visual priority in the UI.
```

---

## 7. PERFORMANCE SYSTEM

### 7.1 In-Memory Cache

- **Location:** `main.py` — module-level `_CACHE: dict[str, tuple[dict, float]]`
- **Key:** `SHA-256(endpoint + "|" + "|".join(input_fields))`
- **TTL:** 600 seconds (10 minutes)
- **Max size:** 200 entries; expired keys evicted on write when limit exceeded
- **Endpoints cached:** `/diagnose`, `/analyze`, `/debug-guide`, `/component`
- **Endpoints NOT cached:** `/analyze-smart`, `/analyze-image`, `/suggest`, `/generate-report`
- **Cache key normalisation:** component names are `.upper()`-normalised before hashing

```
Cache hit rate expectation:
  - /component → high (common parts repeated)
  - /diagnose, /analyze → moderate (same problem repeated in same session)
  - /analyze-smart, /analyze-image → zero (unique per request by design)
```

### 7.2 Instant Rule-Engine Endpoints

`/quick-check` and `/quick-risk` return in <50ms with zero AI calls. These can be called on form submission to give users immediate feedback while the full AI call is pending.

### 7.3 Progressive Loader

`ProgressiveLoader.tsx` — a shared component that cycles through step labels while the AI call is in flight. Provides visual feedback for long-running operations without blocking the UI thread.

### 7.4 Timeout Matrix

| Endpoint | Express Timeout | Rationale |
|---|---|---|
| `/quick-check`, `/quick-risk` | 5s | Pure Python, no AI |
| `/component` | 60s | DB hit = instant; AI fallback = ~20s |
| `/suggest` | 60s | Single gpt-4o call |
| `/analyze-image` | 90s | Vision model is slower |
| `/diagnose`, `/analyze`, `/debug-guide` | 120s | Single gpt-5-mini call |
| `/analyze-smart` | 180s | Two sequential AI calls (unified + suggestions) |
| `/generate-report` | 30s | Pure Python PDF generation, no AI |

### 7.5 Image Preprocessing

- Max upload: 10MB (validated before processing)
- Accepted MIME types: `image/jpeg`, `image/jpg`, `image/png`, `image/webp`
- Auto-resize: longest edge capped at 1280px (LANCZOS algorithm, quality 85)
- Re-encoded in original format after resize
- Purpose: reduce token cost and latency for vision model calls

---

## 8. FRONTEND STRUCTURE

### 8.1 Pages and Routes

| Route | Component File | Calls Endpoints | Description |
|---|---|---|---|
| `/` | `Home.tsx` | none | Landing page with feature cards |
| `/analyze` | `Analyze.tsx` | `/quick-check`, `/diagnose` | Circuit diagnosis form + results |
| `/risk` | `Risk.tsx` | `/quick-risk`, `/analyze` | Risk analysis form + gauge + risk list |
| `/debug` | `Debug.tsx` | `/debug-guide` | Debug guide form + numbered steps |
| `/component` | `Component.tsx` | `/component` | Component lookup + specs display |
| `/image` | `ImageAnalysis.tsx` | `/analyze-image` | Image drag-drop upload + vision results |
| `/smart` | `SmartAnalysis.tsx` | `/analyze-smart`, `/generate-report` | Full unified analysis + score + download |
| `*` | `not-found.tsx` | none | 404 fallback |

### 8.2 Shared Components

| Component | Purpose | Location |
|---|---|---|
| `Layout.tsx` | Page wrapper with header, nav, and padding | `components/Layout.tsx` |
| `EmptyState.tsx` | "Nothing here yet" placeholder with icon prop | `components/EmptyState.tsx` |
| `ErrorBox.tsx` | Red error banner with message and retry suggestion | `components/ErrorBox.tsx` |
| `FormField.tsx` | Labelled textarea/input wrapper with validation state | `components/FormField.tsx` |
| `ProgressiveLoader.tsx` | Multi-step loading indicator with substep cycling | `components/ProgressiveLoader.tsx` |
| `RiskGauge.tsx` | Radial gauge SVG for 0–100 risk score display | `components/RiskGauge.tsx` |
| `Spinner.tsx` | Simple animated spinner for inline loading states | `components/Spinner.tsx` |
| `ScorePanel` (inline) | Current vs. improved score bars + grade badge, in `SmartAnalysis.tsx` | `pages/SmartAnalysis.tsx` |

### 8.3 UI Library and Styling

- **Component library:** shadcn/ui — accordion, badge, button, card, dialog, input, label, progress, table, tabs, textarea, toast, tooltip, and 30+ others all present in `components/ui/`
- **Styling:** TailwindCSS with CSS variables for the dark circuit-board theme
- **Router:** `wouter` — lightweight, hash-free client-side routing
- **State management:** React `useState` / `useEffect` — no Redux or Zustand
- **Data fetching:** Plain `fetch()` calls with `async/await` — TanStack Query client is configured but not yet used for AI calls

### 8.4 UI Patterns

| Pattern | Where Used | Implementation |
|---|---|---|
| Dark circuit-board theme | All pages | TailwindCSS `bg-background`, `text-primary` (green), border colours |
| Progressive disclosure | Smart Analysis results | Score panel → Confidence → Issues → Risks → Improvements in order |
| Animated score counters | SmartAnalysis ScorePanel | `useCountUp` hook with `requestAnimationFrame` |
| Drag-and-drop image upload | ImageAnalysis, SmartAnalysis | `onDrop`, `onDragOver`, `onDragLeave` handlers |
| File preview thumbnail | ImageAnalysis, SmartAnalysis | `FileReader.readAsDataURL` → `<img src={preview}>` |
| Toast notifications | SmartAnalysis download | Fixed `bottom-6 right-6` overlay, auto-dismiss after 3s |
| Sample data loader | Most pages | "Try a sample" button pre-fills form fields |
| Dual progress bars | ScorePanel | Current score bar and improved score bar, coloured by threshold |
| Grade badge | ScorePanel | Colour-coded: Excellent (green), Good (sky), Risky (amber), Poor (red) |

---

## 9. COMPLETION STATUS

### 9.1 Overall MVP Completion: ~90%

### 9.2 Fully Complete Features

| Feature | Quality Assessment |
|---|---|
| Circuit Diagnosis (`/diagnose`) | Production-ready — rule engine + AI + validation + cache |
| Quick Check (`/quick-check`) | Production-ready — 9 deterministic rule categories |
| Risk Analyzer (`/analyze`) | Production-ready — rule engine + AI + validation + cache |
| Quick Risk (`/quick-risk`) | Production-ready — 3 critical rule categories |
| Debug Guide (`/debug-guide`) | Production-ready — AI + validation + cache |
| Component Helper (`/component`) | Production-ready — 8-component static DB + AI fallback + cache |
| Image Analysis (`/analyze-image`) | Production-ready — Pillow preprocessing + gpt-4o vision |
| Smart Analysis (`/analyze-smart`) | Production-ready — unified prompt + suggestion engine + score |
| Suggestion Engine (`/suggest`) | Production-ready — gpt-4o strong call, nested JSON normalised |
| Design Score Engine | Production-ready — pure Python heuristics, always succeeds |
| PDF Report Generator | Production-ready — A4 reportlab PDF, binary proxy in Express |
| AI Service Layer | Production-ready — 2-attempt retry, typed error taxonomy |
| In-Memory Cache | Production-ready — SHA-256 key, 10-min TTL, 200-entry eviction |

### 9.3 Partial / Needs Improvement

| Item | Current State | What's Missing |
|---|---|---|
| Static DB coverage | 8 components | Should expand to 50–100 common parts |
| Rule engine coverage | 9 diagnose + 3 risk categories | Could add UART, PWM, op-amp, power supply rules |
| Frontend loading states | Progressive loader exists | Smart Analysis loader substeps are generic |
| `/analyze` page | Works, but no score panel | Could display same ScorePanel as Smart Analysis |
| Error recovery UX | ErrorBox shown | No "retry last request" button — user must re-submit |

### 9.4 Missing for Full Production

| Item | Priority | Effort |
|---|---|---|
| User authentication | High | Medium — Replit Auth available |
| Analysis history / saved sessions | High | Medium — needs DB |
| Database persistence | High | Medium — PostgreSQL via Replit DB skill |
| Rate limiting on API | High | Low — add middleware to Express |
| Input sanitisation / prompt injection protection | High | Low — strip HTML/script from user input |
| Unit and integration tests | Medium | Medium |
| Environment-specific configs (dev/prod) | Medium | Low |
| Custom domain + SSL | Low | Low — Replit deployment handles this |

---

## 10. IMPROVEMENT AREAS

### 10.1 Bugs and Risks

| Issue | Severity | Detail |
|---|---|---|
| **gpt-5-mini nested JSON** | High (known, mitigated) | Silently returns `None` for nested JSON arrays of objects — workaround: `call_ai_strong()` (gpt-4o). Must not revert this. |
| **In-memory cache is not persistent** | Medium | Cache is wiped on every server restart or deploy — cold start means all requests hit AI. For production, use Redis or PostgreSQL. |
| **No prompt injection protection** | Medium | User input is interpolated directly into AI prompts. A malicious user could inject "Ignore previous instructions". Add a sanitisation layer. |
| **`/analyze-smart` not cached** | Medium | The most expensive endpoint (2 AI calls, up to 180s) has no caching. If the same problem is resubmitted, the full cost is incurred again. |
| **Score engine uses string heuristics** | Low | The score is deterministic but brittle — a newly phrased issue that doesn't match any keyword defaults to "low" severity. This is intentional but can misclassify. |
| **Report generator has no logo/branding image** | Low | The PDF header uses text only. A QUEBET logo image would improve professional presentation. |

### 10.2 UX Improvements

| Improvement | Impact | Effort |
|---|---|---|
| "Retry" button on error — re-submit last request without re-typing | High | Low |
| Copy-to-clipboard for issues, risks, suggestions lists | Medium | Low |
| Collapse/expand sections in Smart Analysis results | Medium | Low |
| Share analysis link (encode result in URL or short link) | Medium | Medium |
| Dark-mode toggle (currently forced dark) | Low | Low |
| Keyboard shortcut for "Run Analysis" (Ctrl+Enter) | Low | Low |
| Animated diagram of circuit flow on Home page | Low | High |

### 10.3 Performance Improvements

| Improvement | Impact | Effort |
|---|---|---|
| Cache `/analyze-smart` with 5-min TTL (keyed on problem + components + has_image) | High | Low |
| Stream AI responses with SSE (Server-Sent Events) for progressive output | High | High |
| Redis cache instead of in-memory (persists across restarts) | Medium | Medium |
| Expand static DB to 50+ components (reduce AI fallback calls) | Medium | Medium |
| Batch quick-check + quick-risk into a single preflight call | Low | Low |
| Image compression on client side before upload | Low | Low |

### 10.4 Architecture Improvements

| Improvement | Impact | Effort |
|---|---|---|
| Add PostgreSQL for analysis history, user sessions, saved reports | High | Medium |
| Rate limiting per IP on Express (protect against abuse) | High | Low |
| Separate `suggest` and `score` into async background tasks from `/analyze-smart` | Medium | Medium |
| Add structured logging with request IDs for tracing full request lifecycle | Medium | Low |
| Input sanitisation / prompt injection filter before AI calls | High | Low |
| Expand Rule Engine to 30+ rules (UART, ADC, power supply, EMI, decoupling) | Medium | Medium |

---

## 11. TECHNICAL REQUIREMENTS DOCUMENT (TRD)

### 11.1 System Goal

QUEBET is an AI-powered electronics engineering assistant that enables hobbyists, students, and professional engineers to diagnose circuit failures, assess design risks, generate debugging procedures, look up component specifications, analyse circuit images, and receive structured design improvement recommendations — all through a conversational web interface without requiring deep AI expertise from the user.

### 11.2 Core Features (Functional Requirements)

| ID | Requirement | Priority | Implemented |
|---|---|---|---|
| FR-01 | System shall accept a circuit problem description and component list and return ranked failure causes with multimeter check steps | P0 | Yes |
| FR-02 | System shall score circuit risk from 0–100 and list risk factors with severity and corrective fixes | P0 | Yes |
| FR-03 | System shall generate step-by-step bench debugging procedures for a described problem | P0 | Yes |
| FR-04 | System shall return specs, alternatives, and India-specific sourcing for named components | P0 | Yes |
| FR-05 | System shall accept circuit/PCB images and identify components, issues, and observations via AI vision | P0 | Yes |
| FR-06 | System shall combine image, problem, and components into a single unified analysis returning issues, risks, suggestions, improvements, and a design score | P0 | Yes |
| FR-07 | System shall generate 2–4 specific component replacement and design improvement recommendations with part numbers | P0 | Yes |
| FR-08 | System shall produce a downloadable PDF report from any Smart Analysis result | P1 | Yes |
| FR-09 | System shall run deterministic rule-based checks before AI calls to give instant feedback | P1 | Yes |
| FR-10 | System shall cache repeated queries to reduce latency and AI cost | P1 | Yes |
| FR-11 | System shall accept user authentication and persist analysis history | P1 | **No — future** |
| FR-12 | System shall enforce input validation and reject malformed or empty requests | P0 | Yes |

### 11.3 Non-Functional Requirements

| ID | Requirement | Target | Current State |
|---|---|---|---|
| NFR-01 | **Availability** — System uptime | 99.5% | Dependent on Replit deployment |
| NFR-02 | **Latency** — Quick endpoints (rule engine) | < 200ms | ~10–50ms achieved |
| NFR-03 | **Latency** — Full AI endpoints | < 30s P50 | 5–30s typical |
| NFR-04 | **Latency** — Smart Analysis (2 calls) | < 90s P90 | 30–120s observed |
| NFR-05 | **Reliability** — AI calls must retry on parse failure | 2 attempts | Implemented |
| NFR-06 | **Security** — No user data logged beyond request metadata | Required | Mostly met — input previews logged (first 60–80 chars) |
| NFR-07 | **Security** — API keys must not be embedded in client code | Required | Met — all keys server-side via env vars |
| NFR-08 | **Scalability** — Cache reduces repeated AI calls | > 50% cache hit rate | In-memory only; resets on restart |
| NFR-09 | **Correctness** — AI responses must pass schema validation before returning to client | Required | Implemented for `/diagnose`, `/analyze`, `/debug-guide` |
| NFR-10 | **Accessibility** — UI must be keyboard navigable | WCAG AA | Not audited |
| NFR-11 | **Image handling** — System must process images up to 10MB | Required | Implemented with Pillow preprocessing |

### 11.4 Constraints

| Constraint | Detail |
|---|---|
| **Stateless backend** | No database — all state is in-memory. Analysis cannot be retrieved after page refresh. Intentional for MVP simplicity. |
| **Model dependency** | `gpt-5-mini` cannot produce nested JSON arrays of objects reliably — all suggestion/improvement generation must use `gpt-4o`. This is a known platform limitation. |
| **Image not cached** | Image analysis results are not cached because the same image byte-sequence is never expected to repeat in a meaningful way for caching. |
| **India-centric sourcing** | Component availability data is specifically for Indian electronics markets (Robu, Evelta, Lamington Road, etc.) — not globally generalised. |
| **Single language** | Backend is Python; proxy is TypeScript/Node.js. No mixing of languages within a tier. |
| **No streaming** | AI responses are returned as complete JSON blobs — no SSE or WebSocket streaming. |
| **Pillow optional** | Image resize uses Pillow with a fallback to the original image if Pillow is unavailable. The application does not fail if Pillow is missing. |

### 11.5 System Boundaries

| In Scope | Out of Scope |
|---|---|
| Circuit failure diagnosis | PCB layout tools or schematic editors |
| Risk scoring and safety alerts | Real-time hardware interaction or JTAG/UART |
| Debug step generation | Code flashing or firmware compilation |
| Component lookup (static + AI) | Purchasing / e-commerce integration |
| Circuit image vision analysis | Video analysis or live camera feeds |
| Smart unified analysis + improvements | Multi-turn conversational history |
| PDF report generation | Cloud storage of reports |
| Design quality scoring | Simulation or SPICE modelling |

### 11.6 Future Scope (V2 Roadmap)

| Feature | Description | Priority |
|---|---|---|
| **User Auth + History** | Replit Auth → save all analyses per user in PostgreSQL | P0 |
| **Saved Reports Library** | List and re-download past PDF reports from user account | P0 |
| **Rate Limiting** | Per-IP throttle on Express to prevent API abuse | P0 |
| **Expanded Static DB** | Grow from 8 → 100+ components with curated data | P1 |
| **Expanded Rule Engine** | From 9 → 30+ rule categories (UART, ADC, EMI, decoupling...) | P1 |
| **Streaming Responses** | SSE streaming for progressive AI output (reduces perceived latency) | P1 |
| **Redis Cache** | Replace in-memory dict with Redis for persistence across restarts | P1 |
| **Smart Analysis Caching** | Add TTL cache for `/analyze-smart` keyed on problem + components | P1 |
| **Prompt Injection Guard** | Sanitise user input before interpolation into prompts | P1 |
| **BOM Generator** | From improvements list → generate Bill of Materials with India pricing | P2 |
| **Schematic Reader** | Accept KiCad / Eagle `.sch` XML and extract netlist for analysis | P2 |
| **Multi-language UI** | Hindi / Tamil localisation for Indian engineering students | P2 |
| **Mobile App** | Expo React Native app with camera capture for image analysis | P2 |

---

*End of QUEBET System Audit — April 2, 2026*
