# Workspace

## Overview

pnpm workspace monorepo using TypeScript. Each package manages its own dependencies.

## Stack

- **Monorepo tool**: pnpm workspaces
- **Node.js version**: 24
- **Package manager**: pnpm
- **TypeScript version**: 5.9
- **API framework**: Express 5
- **Database**: PostgreSQL + Drizzle ORM
- **Validation**: Zod (`zod/v4`), `drizzle-zod`
- **API codegen**: Orval (from OpenAPI spec)
- **Build**: esbuild (CJS bundle)

## Structure

```text
artifacts-monorepo/
├── artifacts/              # Deployable applications
│   └── api-server/         # Express API server
├── lib/                    # Shared libraries
│   ├── api-spec/           # OpenAPI spec + Orval codegen config
│   ├── api-client-react/   # Generated React Query hooks
│   ├── api-zod/            # Generated Zod schemas from OpenAPI
│   └── db/                 # Drizzle ORM schema + DB connection
├── scripts/                # Utility scripts (single workspace package)
│   └── src/                # Individual .ts scripts, run via `pnpm --filter @workspace/scripts run <script>`
├── pnpm-workspace.yaml     # pnpm workspace (artifacts/*, lib/*, lib/integrations/*, scripts)
├── tsconfig.base.json      # Shared TS options (composite, bundler resolution, es2022)
├── tsconfig.json           # Root TS project references
└── package.json            # Root package with hoisted devDeps
```

## TypeScript & Composite Projects

Every package extends `tsconfig.base.json` which sets `composite: true`. The root `tsconfig.json` lists all packages as project references. This means:

- **Always typecheck from the root** — run `pnpm run typecheck` (which runs `tsc --build --emitDeclarationOnly`). This builds the full dependency graph so that cross-package imports resolve correctly. Running `tsc` inside a single package will fail if its dependencies haven't been built yet.
- **`emitDeclarationOnly`** — we only emit `.d.ts` files during typecheck; actual JS bundling is handled by esbuild/tsx/vite...etc, not `tsc`.
- **Project references** — when package A depends on package B, A's `tsconfig.json` must list B in its `references` array. `tsc --build` uses this to determine build order and skip up-to-date packages.

## Root Scripts

- `pnpm run build` — runs `typecheck` first, then recursively runs `build` in all packages that define it
- `pnpm run typecheck` — runs `tsc --build --emitDeclarationOnly` using project references

## Packages

### `artifacts/api-server` (`@workspace/api-server`)

Express 5 API server. Routes live in `src/routes/` and use `@workspace/api-zod` for request and response validation and `@workspace/db` for persistence.

- Entry: `src/index.ts` — reads `PORT`, starts Express
- App setup: `src/app.ts` — mounts CORS, JSON/urlencoded parsing, routes at `/api`
- Routes: `src/routes/index.ts` mounts sub-routers; `src/routes/health.ts` exposes `GET /health` (full path: `/api/health`)
- Depends on: `@workspace/db`, `@workspace/api-zod`
- `pnpm --filter @workspace/api-server run dev` — run the dev server
- `pnpm --filter @workspace/api-server run build` — production esbuild bundle (`dist/index.cjs`)
- Build bundles an allowlist of deps (express, cors, pg, drizzle-orm, zod, etc.) and externalizes the rest

### `lib/db` (`@workspace/db`)

Database layer using Drizzle ORM with PostgreSQL. Exports a Drizzle client instance and schema models.

- `src/index.ts` — creates a `Pool` + Drizzle instance, exports schema
- `src/schema/index.ts` — barrel re-export of all models
- `src/schema/<modelname>.ts` — table definitions with `drizzle-zod` insert schemas (no models definitions exist right now)
- `drizzle.config.ts` — Drizzle Kit config (requires `DATABASE_URL`, automatically provided by Replit)
- Exports: `.` (pool, db, schema), `./schema` (schema only)

Production migrations are handled by Replit when publishing. In development, we just use `pnpm --filter @workspace/db run push`, and we fallback to `pnpm --filter @workspace/db run push-force`.

### `lib/api-spec` (`@workspace/api-spec`)

Owns the OpenAPI 3.1 spec (`openapi.yaml`) and the Orval config (`orval.config.ts`). Running codegen produces output into two sibling packages:

1. `lib/api-client-react/src/generated/` — React Query hooks + fetch client
2. `lib/api-zod/src/generated/` — Zod schemas

Run codegen: `pnpm --filter @workspace/api-spec run codegen`

### `lib/api-zod` (`@workspace/api-zod`)

Generated Zod schemas from the OpenAPI spec (e.g. `HealthCheckResponse`). Used by `api-server` for response validation.

### `lib/api-client-react` (`@workspace/api-client-react`)

Generated React Query hooks and fetch client from the OpenAPI spec (e.g. `useHealthCheck`, `healthCheck`).

### `scripts` (`@workspace/scripts`)

Utility scripts package. Each script is a `.ts` file in `src/` with a corresponding npm script in `package.json`. Run scripts via `pnpm --filter @workspace/scripts run <script>`. Scripts can import any workspace package (e.g., `@workspace/db`) by adding it as a dependency in `scripts/package.json`.

## QUEBET — AI Electronics Engineer API

Python FastAPI backend at `artifacts/quebet-api/`. Runs on port 8000 via the "QUEBET API" workflow.

### Stack
- **Language**: Python 3.11
- **Framework**: FastAPI + Uvicorn
- **AI**: OpenAI via Replit AI Integrations (`AI_INTEGRATIONS_OPENAI_BASE_URL` + `AI_INTEGRATIONS_OPENAI_API_KEY`)
- **Model**: gpt-5-mini
- **Validation**: Pydantic

### Endpoints
- `GET /` — health check
- `POST /diagnose` — circuit fault diagnosis (ranked issues + checks)
- `POST /analyze` — risk analysis (score 0–100, risks, fixes)
- `POST /debug-guide` — step-by-step bench debug plan
- `GET /docs` — Swagger UI (auto-generated)

### Structure
```
artifacts/quebet-api/
├── main.py              # FastAPI app, routes, Pydantic models
└── ai/
    ├── ai_service.py    # OpenAI client + call_ai()
    ├── diagnose_prompt.py
    ├── risk_prompt.py
    └── debug_prompt.py
```

### Running
The "QUEBET API" workflow runs: `cd artifacts/quebet-api && PORT=8000 python main.py`

## QUEBET Frontend

React + Vite app at `artifacts/quebet-frontend/`. Served at preview path `/` on port 24941.

### Pages (wouter routing)
- `/` — Home: hero, "Start Analysis" CTA, tool cards
- `/analyze` — Circuit Diagnosis: POST `/api/quebet/diagnose`
- `/risk` — Risk Analyzer: POST `/api/quebet/analyze`
- `/debug` — Debug Guide: POST `/api/quebet/debug-guide`

### API Proxy
Express server (`artifacts/api-server`) proxies `/api/quebet/*` → Python FastAPI on `localhost:8000`.
The proxy uses `requestTimeout: 0` and per-route `res.setTimeout(0)` because AI calls take 60–90s.

### Design
Dark circuit-board theme. Green primary (#32C878 region). Color-coded results:
- Red = issues/errors, Amber = risks/warnings, Green = fixes/steps
- Components in `src/components/`: Layout, Spinner, ErrorBox, FormField

### Design Score Engine (added 2026-04)
Logic-based circuit quality scoring — no ML model.

**New file:** `ai/score_engine.py`
- `calculate_score(issues, risks)` — starts at 100; deducts per issue severity (high: −20, medium: −10, low: −5) and per risk (−10). Classifies issue severity by keyword matching (_HIGH_KEYWORDS, _MEDIUM_KEYWORDS). Grade thresholds: Excellent ≥85, Good ≥65, Risky ≥40, Poor <40. Returns `{score, grade, issue_breakdown}`.
- `calculate_improved_score(original_score, improvements_count)` — adds +8/improvement (or +6 if >4 improvements), capped at +40 per session and max 100. Returns `{improved_score, gain}`.

**Endpoint update:** `/analyze-smart` now runs scoring as Step 3 (pure logic, always succeeds). Response now includes `score: {current, improved, gain, grade}`.

**Frontend:** `SmartAnalysis.tsx` adds `ScorePanel` component at the top of results:
- `useCountUp(target, duration)` hook — requestAnimationFrame ease-out cubic count-up animation
- Dual score display: current score (large number) → TrendingUp arrow → improved score (after applying suggestions)
- Two progress bars: current quality bar + "after improvements" bar — CSS `transition-all duration-[900ms]` for smooth animation
- Score legend row showing all 4 grades with colour dots
- Grade badge on header using `gradeColor()`: green (Excellent), sky (Good), amber (Risky), red (Poor)
- All colours driven by `scoreColor(score)` → text/bar/glow values
- Subtitle updated to "diagnosis · design score · improvement engine"

### Smart Suggestion Engine (added 2026-04)
New `POST /suggest` endpoint and auto-improvement integration in `/analyze-smart`.

**Key engineering finding:** `gpt-5-mini` silently returns `None` content when asked to produce nested JSON arrays of objects. Solution: use `gpt-4o` (`call_ai_strong`) for the suggestion engine. This is explicitly a text-only call (no image), just using the more capable model.

**New files:**
- `ai/suggestion_prompt.py` — `_build_suggest_prompt(problem, components, issues, risks)` produces a concise user-only prompt for improvements
- `ai/suggestion_service.py` — `get_suggestions()` calls `call_ai_strong` (gpt-4o) and normalises results
- `ai/ai_service.py` — added `call_ai_strong(prompt)` public function using `VISION_MODEL` for text-only complex JSON generation; also added `call_ai_structured()` (unused but available)

**Architecture:**
- `/analyze-smart`: two sequential AI calls — (1) gpt-5-mini for diagnosis (issues/risks/suggestions/confidence), (2) gpt-4o for improvements. Suggestions step is best-effort (non-fatal). Express timeout: 180s.
- `/suggest`: standalone endpoint, single gpt-4o call. Express timeout: 60s.

**Frontend:** `SmartAnalysis.tsx` — added Improvements section after Suggestions. Each improvement card shows: numbered problem → ArrowRight + suggestion → green "Replace with" badge with bold part number → italic reason. Section is conditionally rendered when `improvements.length > 0`. Also added "✓ image analysed" badge in confidence row.

### Unified Smart Analysis Feature (added 2026-04)
Route: `/smart` — combines problem description + component list + optional image into one AI call.

**Backend files:**
- `artifacts/quebet-api/ai/unified_prompt.py` — `build_unified_prompt(problem, components)` — 4-step structured prompt: image scan → problem correlation → component risk assessment → synthesis. Returns JSON with issues/risks/suggestions/confidence.
- `artifacts/quebet-api/main.py` — `POST /analyze-smart`; `image_data` is optional; if provided → vision model (`gpt-4o`) via `call_ai_with_image`; if absent → text model via `call_ai`. Response includes `image_used` flag. No caching (dynamic inputs).
- `artifacts/quebet-api/ai/image_service.py` — added `prepare_image()` public function (extracted from `analyse_circuit_image`) for reuse by the smart endpoint.

**Express proxy:** `/analyze-smart` route with 90s timeout.

**Frontend:** `artifacts/quebet-frontend/src/pages/SmartAnalysis.tsx` — textarea for problem, text input for components, inline drag & drop image upload (image optional but labeled as accuracy booster), 10-bar oscilloscope-style loading animation, 4 result cards: Issues (red), Risks (amber), Suggestions (green), Confidence badge (color-coded High/Medium/Low). Try Sample pre-fills LED problem + Arduino components.

### Image-Based Circuit Analysis Feature (added 2026-04)
Route: `/image` — drag & drop a circuit/PCB/schematic image for AI vision analysis.

**Backend files:**
- `artifacts/quebet-api/ai/image_prompt.py` — `build_image_analysis_prompt()` — strict JSON-only prompt for the vision model.
- `artifacts/quebet-api/ai/image_service.py` — `analyse_circuit_image(image_data_url)` — validates mime type (jpeg/png/webp only), rejects >10MB, resizes to max 1280px with Pillow, calls vision AI.
- `artifacts/quebet-api/ai/ai_service.py` — added `call_ai_with_image(image_data_url, prompt)` using `gpt-4o` vision model; added `_ai_vision_call()` internal helper.
- `artifacts/quebet-api/main.py` — `POST /analyze-image` endpoint; accepts JSON `{ image_data, filename }`; no caching (images are unique); full validation and error handling.

**Design note:** Frontend converts image to base64 data URL via FileReader and POSTs JSON. This avoids multipart complexity in the Express proxy — all existing proxy infrastructure works unchanged.

**Express proxy:** `artifacts/api-server/src/routes/quebet.ts` — `/analyze-image` route with 90s timeout.

**Frontend:** `artifacts/quebet-frontend/src/pages/ImageAnalysis.tsx` — drag & drop zone, file picker, image preview with clear button, animated loading (5-bar pulse), result cards: Components Detected (green), Issues (red/gray), Observations (cyan).

### Component Helper Feature (added 2026-04)
Route: `/component` — lets users look up any electronics component by name.

**Backend files:**
- `artifacts/quebet-api/ai/components_db.py` — local dict with 43 components across 8+ categories (Power, MCUs, Sensors, Comms, Logic, Op-Amps, Transistors, Misc). Each has type, description, specs, alternatives, availability (India: Robu/Evelta/Amazon/local), common_issues.
- `artifacts/quebet-api/ai/component_prompt.py` — `build_component_prompt(name)` — returns JSON-only prompt for AI fallback.
- `artifacts/quebet-api/ai/component_service.py` — `get_component_info(name)` — checks local DB first (source = "database"), falls back to AI (source = "ai").
- `artifacts/quebet-api/main.py` — `POST /component` endpoint with caching and full error handling.

**Express proxy:** `artifacts/api-server/src/routes/quebet.ts` — `/component` route with 60s timeout.

**Frontend:** `artifacts/quebet-frontend/src/pages/Component.tsx` — search input, Try Sample (LM7805), Database (green) / AI (blue) badge, card sections for Component Info / Specs / Alternatives / Availability / Use Cases / Common Issues.

### Input Sanitization & Prompt Injection Protection (added 2026-04)
**New file:** `artifacts/quebet-api/utils/sanitize.py`
- `sanitize_input(text)` — strips dangerous HTML tags (script/iframe/style/etc but preserves electronics notation like `<5V`), removes prompt injection patterns (16 regex patterns covering "ignore previous instructions", "system prompt", "jailbreak", "DAN mode", etc.), truncates to 2000 chars, logs warnings on detected attacks.
- Applied to ALL AI-facing inputs across every endpoint: `/diagnose`, `/analyze`, `/debug-guide`, `/suggest`, `/analyze-smart`, `/component`, `/quick-check`, `/quick-risk`.

### Frontend UX Improvements (added 2026-04)
- **Retry button**: Error messages now include a "Retry" button that re-submits the last request; loading state shows "Re-running analysis..." during retry.
- **Input persistence**: Problem and component fields auto-save to localStorage; restored on page reload; cleared when both fields are emptied.
- **Copy Results**: "Copy Results" button next to "Download Report" copies issues/risks/suggestions to clipboard as formatted text; shows "Copied!" confirmation with fallback toast on clipboard errors.

### In-Memory History System (added 2026-04)
- **Backend**: `_HISTORY` list (max 5 entries, LIFO) in `main.py`; each entry stores id, timestamp, problem, components, score, grade, issues_count, image_used. History records both fresh analyses and cache hits.
- **Endpoint**: `GET /history` returns recent analyses.
- **Express proxy**: `GET /api/quebet/history` route with 5s timeout.
- **Frontend**: Scrollable "Recent Analyses" card row in SmartAnalysis.tsx. Each card shows problem text, score/grade badge, and timestamp. Clicking pre-fills the form.
