"""
QUEBET — AI Electronics Engineer API
Production-ready FastAPI backend for circuit diagnosis, risk analysis,
and step-by-step debug guide generation.
"""

import hashlib
import logging
import os
import time

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel, field_validator

from ai.ai_service import call_ai, call_ai_with_image
from ai.component_service import get_component_info
from ai.image_service import analyse_circuit_image, prepare_image
from ai.score_engine import calculate_score, calculate_improved_score
from ai.suggestion_service import get_suggestions
from ai.unified_prompt import build_unified_prompt
from utils.report_generator import generate_report
from utils.sanitize import sanitize_input
from ai.debug_prompt import build_debug_prompt
from ai.diagnose_prompt import build_diagnose_prompt
from ai.risk_prompt import build_risk_prompt
from ai.rule_engine import get_rule_based_checks, get_rule_based_risks
from ai.validators import validate_analyze, validate_debug_guide, validate_diagnose

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("quebet.main")

# ---------------------------------------------------------------------------
# App setup
# ---------------------------------------------------------------------------
app = FastAPI(
    title="QUEBET — AI Electronics Engineer",
    description=(
        "Diagnose circuits, analyze risks, and generate debug guides "
        "using AI. All endpoints return structured JSON."
    ),
    version="2.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# In-memory cache  (keyed by SHA-256 of endpoint + inputs, TTL = 10 minutes)
# ---------------------------------------------------------------------------
_CACHE: dict[str, tuple[dict, float]] = {}
_CACHE_TTL = 600  # seconds


def _cache_key(endpoint: str, *parts: str) -> str:
    raw = endpoint + "|" + "|".join(parts)
    return hashlib.sha256(raw.encode()).hexdigest()


def _cache_get(key: str) -> dict | None:
    entry = _CACHE.get(key)
    if entry and (time.time() - entry[1]) < _CACHE_TTL:
        return entry[0]
    if entry:
        del _CACHE[key]
    return None


def _cache_set(key: str, value: dict) -> None:
    _CACHE[key] = (value, time.time())
    # Evict expired entries when cache grows large
    if len(_CACHE) > 200:
        now = time.time()
        expired = [k for k, (_, ts) in list(_CACHE.items()) if now - ts >= _CACHE_TTL]
        for k in expired:
            _CACHE.pop(k, None)


# ---------------------------------------------------------------------------
# Unified response helpers
# ---------------------------------------------------------------------------

def ok(data: dict) -> dict:
    return {"success": True, "data": data, "error": None}


def err(message: str) -> dict:
    return {"success": False, "data": None, "error": message}


# ---------------------------------------------------------------------------
# Request schemas
# ---------------------------------------------------------------------------

class DiagnoseRequest(BaseModel):
    problem: str
    components: str
    description: str

    @field_validator("problem", "components", "description")
    @classmethod
    def not_empty(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Field must not be empty")
        return v.strip()


class AnalyzeRequest(BaseModel):
    components: str
    description: str

    @field_validator("components", "description")
    @classmethod
    def not_empty(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Field must not be empty")
        return v.strip()


class DebugGuideRequest(BaseModel):
    problem: str
    issues: str

    @field_validator("problem", "issues")
    @classmethod
    def not_empty(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Field must not be empty")
        return v.strip()


class ComponentRequest(BaseModel):
    component: str

    @field_validator("component")
    @classmethod
    def not_empty(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Component name must not be empty")
        if len(v.strip()) > 100:
            raise ValueError("Component name must be 100 characters or fewer")
        return v.strip()


# ---------------------------------------------------------------------------
# Validation error handler
# ---------------------------------------------------------------------------

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    first = exc.errors()[0] if exc.errors() else {}
    field = " → ".join(str(loc) for loc in first.get("loc", []))
    message = first.get("msg", "Validation error")
    return JSONResponse(
        status_code=422,
        content=err(f"Invalid input [{field}]: {message}"),
    )


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.get("/", tags=["health"])
def health_check():
    return ok({"status": "ok", "service": "QUEBET AI Electronics Engineer API", "version": "2.1.0"})


# --- Instant rule-engine endpoints (no AI, returns in <50ms) ---

@app.post("/quick-check", tags=["diagnosis"])
def quick_check(body: DiagnoseRequest):
    """Returns only rule-engine checks — no AI call, instant response."""
    body.components = sanitize_input(body.components)
    body.description = sanitize_input(body.description)
    checks = get_rule_based_checks(body.components, body.description)
    logger.info("/quick-check | %d rule check(s) for: %s", len(checks), body.components[:60])
    return ok({"checks": checks})


@app.post("/quick-risk", tags=["risk"])
def quick_risk(body: AnalyzeRequest):
    """Returns only rule-engine risks — no AI call, instant response."""
    body.components = sanitize_input(body.components)
    body.description = sanitize_input(body.description)
    risks = get_rule_based_risks(body.components, body.description)
    logger.info("/quick-risk | %d rule risk(s) for: %s", len(risks), body.components[:60])
    return ok({"risks": risks})


# --- Full AI endpoints with caching ---

@app.post("/diagnose", tags=["diagnosis"])
def diagnose_circuit(body: DiagnoseRequest):
    """Circuit Diagnosis — returns ranked failure causes with multimeter checks."""
    body.problem = sanitize_input(body.problem)
    body.components = sanitize_input(body.components)
    body.description = sanitize_input(body.description)
    logger.info(
        "POST /diagnose | problem: %s | components: %s",
        body.problem[:60], body.components[:60],
    )

    ck = _cache_key("diagnose", body.problem, body.components, body.description)
    cached = _cache_get(ck)
    if cached:
        logger.info("/diagnose → cache hit")
        return ok(cached)

    rule_checks = get_rule_based_checks(body.components, body.description)
    if rule_checks:
        logger.info("Rule engine matched %d check(s)", len(rule_checks))

    try:
        prompt = build_diagnose_prompt(body.problem, body.components, body.description)
        ai_result = call_ai(prompt)
    except TimeoutError as exc:
        logger.error("Timeout on /diagnose: %s", exc)
        return JSONResponse(status_code=504, content=err("AI request timed out — please retry"))
    except ValueError as exc:
        logger.error("Parse error on /diagnose: %s", exc)
        return JSONResponse(status_code=502, content=err(f"AI returned invalid response: {exc}"))
    except RuntimeError as exc:
        logger.error("API failure on /diagnose: %s", exc)
        return JSONResponse(status_code=502, content=err(f"AI service error: {exc}"))
    except Exception as exc:
        logger.exception("Unexpected error on /diagnose")
        return JSONResponse(status_code=500, content=err(f"Unexpected error: {exc}"))

    valid, validation_error = validate_diagnose(ai_result)
    if not valid:
        logger.warning("Validation failed on /diagnose: %s", validation_error)
        return JSONResponse(status_code=502, content=err(f"AI response failed validation: {validation_error}"))

    if rule_checks:
        ai_result["checks"] = rule_checks + ai_result.get("checks", [])
        ai_result["rule_checks_added"] = len(rule_checks)

    logger.info("/diagnose complete — %d issues, %d checks", len(ai_result.get("issues", [])), len(ai_result.get("checks", [])))
    _cache_set(ck, ai_result)
    return ok(ai_result)


@app.post("/analyze", tags=["risk"])
def analyze_risk(body: AnalyzeRequest):
    """Risk Analyzer — scores circuit risk 0–100, lists risks and fixes."""
    body.components = sanitize_input(body.components)
    body.description = sanitize_input(body.description)
    logger.info("POST /analyze | components: %s", body.components[:80])

    ck = _cache_key("analyze", body.components, body.description)
    cached = _cache_get(ck)
    if cached:
        logger.info("/analyze → cache hit")
        return ok(cached)

    rule_risks = get_rule_based_risks(body.components, body.description)
    if rule_risks:
        logger.info("Rule engine matched %d risk(s)", len(rule_risks))

    try:
        prompt = build_risk_prompt(body.components, body.description)
        ai_result = call_ai(prompt)
    except TimeoutError as exc:
        logger.error("Timeout on /analyze: %s", exc)
        return JSONResponse(status_code=504, content=err("AI request timed out — please retry"))
    except ValueError as exc:
        logger.error("Parse error on /analyze: %s", exc)
        return JSONResponse(status_code=502, content=err(f"AI returned invalid response: {exc}"))
    except RuntimeError as exc:
        logger.error("API failure on /analyze: %s", exc)
        return JSONResponse(status_code=502, content=err(f"AI service error: {exc}"))
    except Exception as exc:
        logger.exception("Unexpected error on /analyze")
        return JSONResponse(status_code=500, content=err(f"Unexpected error: {exc}"))

    valid, validation_error = validate_analyze(ai_result)
    if not valid:
        logger.warning("Validation failed on /analyze: %s", validation_error)
        return JSONResponse(status_code=502, content=err(f"AI response failed validation: {validation_error}"))

    if rule_risks:
        ai_result["risks"] = rule_risks + ai_result.get("risks", [])
        ai_result["rule_risks_added"] = len(rule_risks)

    logger.info("/analyze complete — score: %s, %d risks", ai_result.get("score"), len(ai_result.get("risks", [])))
    _cache_set(ck, ai_result)
    return ok(ai_result)


@app.post("/debug-guide", tags=["debugging"])
def debug_guide(body: DebugGuideRequest):
    """Debug Guide Generator — step-by-step bench debugging plan."""
    body.problem = sanitize_input(body.problem)
    body.issues = sanitize_input(body.issues)
    logger.info("POST /debug-guide | problem: %s", body.problem[:60])

    ck = _cache_key("debug-guide", body.problem, body.issues)
    cached = _cache_get(ck)
    if cached:
        logger.info("/debug-guide → cache hit")
        return ok(cached)

    try:
        prompt = build_debug_prompt(body.problem, body.issues)
        ai_result = call_ai(prompt)
    except TimeoutError as exc:
        logger.error("Timeout on /debug-guide: %s", exc)
        return JSONResponse(status_code=504, content=err("AI request timed out — please retry"))
    except ValueError as exc:
        logger.error("Parse error on /debug-guide: %s", exc)
        return JSONResponse(status_code=502, content=err(f"AI returned invalid response: {exc}"))
    except RuntimeError as exc:
        logger.error("API failure on /debug-guide: %s", exc)
        return JSONResponse(status_code=502, content=err(f"AI service error: {exc}"))
    except Exception as exc:
        logger.exception("Unexpected error on /debug-guide")
        return JSONResponse(status_code=500, content=err(f"Unexpected error: {exc}"))

    valid, validation_error = validate_debug_guide(ai_result)
    if not valid:
        logger.warning("Validation failed on /debug-guide: %s", validation_error)
        return JSONResponse(status_code=502, content=err(f"AI response failed validation: {validation_error}"))

    logger.info("/debug-guide complete — %d steps", len(ai_result.get("steps", [])))
    _cache_set(ck, ai_result)
    return ok(ai_result)


class SmartAnalysisRequest(BaseModel):
    problem: str
    components: str
    image_data: str | None = None
    filename: str = "circuit.jpg"

    @field_validator("problem", "components")
    @classmethod
    def not_empty(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Field must not be empty")
        return v.strip()

    @field_validator("image_data", mode="before")
    @classmethod
    def validate_image_optional(cls, v):
        if v is None or v == "":
            return None
        if not isinstance(v, str) or not v.startswith("data:image/"):
            raise ValueError("image_data must be a valid base64 data URL starting with data:image/")
        return v


class SuggestRequest(BaseModel):
    problem: str
    components: str
    issues: list[str] = []
    risks: list[str] = []

    @field_validator("problem", "components")
    @classmethod
    def not_empty(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Field must not be empty")
        return v.strip()


@app.post("/suggest", tags=["suggestions"])
def suggest_improvements(body: SuggestRequest):
    """Smart Suggestion Engine — generates component replacements and design improvements."""
    body.problem = sanitize_input(body.problem)
    body.components = sanitize_input(body.components)
    body.issues = [sanitize_input(i) for i in body.issues]
    body.risks = [sanitize_input(r) for r in body.risks]
    logger.info(
        "POST /suggest | problem: %s | components: %s | issues: %d | risks: %d",
        body.problem[:60], body.components[:60], len(body.issues), len(body.risks),
    )

    try:
        improvements = get_suggestions(
            body.problem, body.components, body.issues, body.risks
        )
    except TimeoutError as exc:
        logger.error("Timeout on /suggest: %s", exc)
        return JSONResponse(status_code=504, content=err("AI request timed out — please retry"))
    except ValueError as exc:
        logger.error("Parse error on /suggest: %s", exc)
        return JSONResponse(status_code=502, content=err(f"AI returned invalid response: {exc}"))
    except RuntimeError as exc:
        logger.error("API failure on /suggest: %s", exc)
        return JSONResponse(status_code=502, content=err(f"AI service error: {exc}"))
    except Exception as exc:
        logger.exception("Unexpected error on /suggest")
        return JSONResponse(status_code=500, content=err(f"Unexpected error: {exc}"))

    logger.info("/suggest complete — %d improvements", len(improvements))
    return ok({"improvements": improvements})


# ---------------------------------------------------------------------------
# In-memory history — last 5 smart analyses (no DB, stateless MVP)
# ---------------------------------------------------------------------------
_HISTORY: list[dict] = []
_HISTORY_MAX = 5


@app.post("/analyze-smart", tags=["smart"])
def analyze_smart(body: SmartAnalysisRequest):
    """Unified Smart Analysis — combines image, problem, components, and auto-generates improvements."""
    body.problem = sanitize_input(body.problem)
    body.components = sanitize_input(body.components)
    has_image = body.image_data is not None
    logger.info(
        "POST /analyze-smart | has_image: %s | problem: %s | components: %s",
        has_image, body.problem[:60], body.components[:60],
    )

    # --- Cache check (keyed on normalised problem + components + image hash) ---
    image_hash = ""
    if has_image and body.image_data:
        image_hash = hashlib.sha256(body.image_data.encode("utf-8")).hexdigest()[:16]
    smart_ck = _cache_key(
        "analyze-smart",
        body.problem.strip().lower(),
        body.components.strip().lower(),
        image_hash,
    )
    cached = _cache_get(smart_ck)
    if cached:
        logger.info("/analyze-smart → cache hit")
        from datetime import datetime
        import uuid
        _HISTORY.append({
            "id":       str(uuid.uuid4())[:8],
            "timestamp": datetime.now().isoformat(),
            "problem":   body.problem[:120],
            "components": body.components[:120],
            "score":     cached.get("score", {}).get("current", 0),
            "grade":     cached.get("score", {}).get("grade", "Unknown"),
            "issues_count": len(cached.get("issues", [])),
            "image_used": has_image,
        })
        if len(_HISTORY) > _HISTORY_MAX:
            _HISTORY[:] = _HISTORY[-_HISTORY_MAX:]
        return ok(cached)

    # --- Step 1: core smart analysis ---
    prompt = build_unified_prompt(body.problem, body.components)
    try:
        if has_image:
            processed_image = prepare_image(body.image_data)  # type: ignore[arg-type]
            raw_result = call_ai_with_image(processed_image, prompt)
        else:
            raw_result = call_ai(prompt)
    except ValueError as exc:
        logger.warning("Validation error on /analyze-smart: %s", exc)
        return JSONResponse(status_code=422, content=err(str(exc)))
    except TimeoutError as exc:
        logger.error("Timeout on /analyze-smart (analysis): %s", exc)
        return JSONResponse(status_code=504, content=err("AI request timed out — please retry"))
    except RuntimeError as exc:
        logger.error("API failure on /analyze-smart (analysis): %s", exc)
        return JSONResponse(status_code=502, content=err(f"AI service error: {exc}"))
    except Exception as exc:
        logger.exception("Unexpected error on /analyze-smart (analysis)")
        return JSONResponse(status_code=500, content=err(f"Unexpected error: {exc}"))

    issues = raw_result.get("issues", [])
    risks = raw_result.get("risks", [])

    # --- Step 2: generate improvements using gpt-4o (best-effort, non-fatal) ---
    improvements: list[dict] = []
    try:
        improvements = get_suggestions(body.problem, body.components, issues, risks)
        logger.info("/analyze-smart → %d improvements generated", len(improvements))
    except Exception as exc:
        logger.warning("/analyze-smart suggestion step failed (non-fatal): %s", exc)

    # --- Step 3: compute design score (pure logic, always succeeds) ---
    score_data = calculate_score(issues, risks)
    improved_data = calculate_improved_score(score_data["score"], len(improvements))

    score = {
        "current":  score_data["score"],
        "improved": improved_data["improved_score"],
        "gain":     improved_data["gain"],
        "grade":    score_data["grade"],
    }

    result = {
        "issues":      issues,
        "risks":       risks,
        "suggestions": raw_result.get("suggestions", []),
        "improvements": improvements,
        "score":       score,
        "confidence":  raw_result.get("confidence", "Low — insufficient data"),
        "image_used":  has_image,
    }

    logger.info(
        "/analyze-smart complete | issues: %d | risks: %d | improvements: %d | score: %d→%d (%s)",
        len(result["issues"]), len(result["risks"]),
        len(result["improvements"]),
        score["current"], score["improved"], score["grade"],
    )

    # --- Cache store (5-min TTL via existing cache system) ---
    _cache_set(smart_ck, result)

    # --- Append to in-memory history ---
    from datetime import datetime
    import uuid
    _HISTORY.append({
        "id":       str(uuid.uuid4())[:8],
        "timestamp": datetime.now().isoformat(),
        "problem":   body.problem[:120],
        "components": body.components[:120],
        "score":     score["current"],
        "grade":     score["grade"],
        "issues_count": len(result["issues"]),
        "image_used": has_image,
    })
    if len(_HISTORY) > _HISTORY_MAX:
        _HISTORY[:] = _HISTORY[-_HISTORY_MAX:]

    return ok(result)


@app.get("/history", tags=["history"])
def get_history():
    """Return the last 5 smart analysis summaries (in-memory, cleared on restart)."""
    return ok({"history": list(reversed(_HISTORY))})


class ImageAnalysisRequest(BaseModel):
    image_data: str
    filename: str = "circuit.jpg"

    @field_validator("image_data")
    @classmethod
    def validate_image(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("image_data must not be empty")
        if not v.startswith("data:image/"):
            raise ValueError("image_data must be a valid base64 data URL starting with data:image/")
        return v

    @field_validator("filename")
    @classmethod
    def validate_filename(cls, v: str) -> str:
        return v.strip() or "circuit.jpg"


@app.post("/analyze-image", tags=["image"])
def analyze_image(body: ImageAnalysisRequest):
    """Image-Based Circuit Analysis — identifies components, issues, and observations via AI vision."""
    logger.info("POST /analyze-image | filename: %s", body.filename[:80])

    try:
        result = analyse_circuit_image(body.image_data)
    except ValueError as exc:
        logger.warning("Validation error on /analyze-image: %s", exc)
        return JSONResponse(status_code=422, content=err(str(exc)))
    except TimeoutError as exc:
        logger.error("Timeout on /analyze-image: %s", exc)
        return JSONResponse(status_code=504, content=err("AI request timed out — please retry"))
    except RuntimeError as exc:
        logger.error("API failure on /analyze-image: %s", exc)
        return JSONResponse(status_code=502, content=err(f"AI service error: {exc}"))
    except Exception as exc:
        logger.exception("Unexpected error on /analyze-image")
        return JSONResponse(status_code=500, content=err(f"Unexpected error: {exc}"))

    logger.info(
        "/analyze-image complete | components: %d | issues: %d | observations: %d",
        len(result.get("components_detected", [])),
        len(result.get("issues", [])),
        len(result.get("observations", [])),
    )
    return ok(result)


@app.post("/component", tags=["component"])
def component_helper(body: ComponentRequest):
    """Component Helper — returns specs, alternatives, and India availability."""
    body.component = sanitize_input(body.component)
    logger.info("POST /component | component: %s", body.component[:60])

    ck = _cache_key("component", body.component.upper())
    cached = _cache_get(ck)
    if cached:
        logger.info("/component → cache hit for '%s'", body.component)
        return ok(cached)

    try:
        result = get_component_info(body.component)
    except TimeoutError as exc:
        logger.error("Timeout on /component: %s", exc)
        return JSONResponse(status_code=504, content=err("AI request timed out — please retry"))
    except ValueError as exc:
        logger.error("Parse error on /component: %s", exc)
        return JSONResponse(status_code=502, content=err(f"AI returned invalid response: {exc}"))
    except RuntimeError as exc:
        logger.error("API failure on /component: %s", exc)
        return JSONResponse(status_code=502, content=err(f"AI service error: {exc}"))
    except Exception as exc:
        logger.exception("Unexpected error on /component")
        return JSONResponse(status_code=500, content=err(f"Unexpected error: {exc}"))

    logger.info(
        "/component complete | source: %s | component: %s",
        result.get("source"), body.component,
    )
    _cache_set(ck, result)
    return ok(result)


# ---------------------------------------------------------------------------
# Report Generator
# ---------------------------------------------------------------------------

class ReportRequest(BaseModel):
    issues:      list[str] = []
    risks:       list[str] = []
    suggestions: list[str] = []
    improvements: list[dict] = []
    score:       dict = {}
    confidence:  str = ""


@app.post("/generate-report", tags=["report"])
def generate_pdf_report(body: ReportRequest):
    """Generate a professional PDF circuit analysis report from analysis data."""
    logger.info(
        "POST /generate-report | issues: %d | risks: %d | improvements: %d | score: %s",
        len(body.issues), len(body.risks), len(body.improvements),
        body.score.get("current", "—"),
    )

    try:
        data = {
            "issues":       body.issues,
            "risks":        body.risks,
            "suggestions":  body.suggestions,
            "improvements": body.improvements,
            "score":        body.score,
            "confidence":   body.confidence,
        }
        pdf_bytes = generate_report(data)
    except Exception as exc:
        logger.exception("Report generation failed")
        return JSONResponse(status_code=500, content=err(f"Report generation failed: {exc}"))

    from datetime import datetime
    timestamp = datetime.now().strftime("%Y%m%d-%H%M")
    filename = f"quebet-circuit-report-{timestamp}.pdf"

    logger.info("Report generated | size: %d bytes | filename: %s", len(pdf_bytes), filename)

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)
