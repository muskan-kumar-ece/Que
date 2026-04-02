"""
QUEBET — AI Electronics Engineer API
Production-ready FastAPI backend for circuit diagnosis, risk analysis,
and step-by-step debug guide generation.
"""

import logging
import os

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, field_validator

from ai.ai_service import call_ai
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
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Unified response helpers
# ---------------------------------------------------------------------------

def ok(data: dict) -> dict:
    """Wrap a successful result in the standard envelope."""
    return {"success": True, "data": data, "error": None}


def err(message: str) -> dict:
    """Wrap an error in the standard envelope."""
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


# ---------------------------------------------------------------------------
# Validation error handler — returns standard envelope for 422 errors
# ---------------------------------------------------------------------------

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    # Pull out the first human-readable error message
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
    """Health check — confirms the API is running."""
    return ok({"status": "ok", "service": "QUEBET AI Electronics Engineer API", "version": "2.0.0"})


@app.post("/diagnose", tags=["diagnosis"])
def diagnose_circuit(body: DiagnoseRequest):
    """
    Circuit Diagnosis — returns ranked failure causes with
    specific multimeter / oscilloscope checks.

    Rule engine adds component-specific checks before returning.
    """
    logger.info(
        "POST /diagnose | problem: %s | components: %s",
        body.problem[:60],
        body.components[:60],
    )

    # --- Rule engine: fast keyword checks ---
    rule_checks = get_rule_based_checks(body.components, body.description)
    if rule_checks:
        logger.info("Rule engine matched %d check(s)", len(rule_checks))

    # --- AI call ---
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

    # --- Validate AI output structure ---
    valid, validation_error = validate_diagnose(ai_result)
    if not valid:
        logger.warning("Validation failed on /diagnose: %s", validation_error)
        return JSONResponse(
            status_code=502,
            content=err(f"AI response failed validation: {validation_error}"),
        )

    # --- Merge rule-based checks into AI checks ---
    if rule_checks:
        ai_result["checks"] = rule_checks + ai_result.get("checks", [])
        ai_result["rule_checks_added"] = len(rule_checks)

    logger.info(
        "/diagnose complete — %d issues, %d checks",
        len(ai_result.get("issues", [])),
        len(ai_result.get("checks", [])),
    )
    return ok(ai_result)


@app.post("/analyze", tags=["risk"])
def analyze_risk(body: AnalyzeRequest):
    """
    Risk Analyzer — scores circuit risk 0–100, lists specific risks,
    and suggests concrete fixes.

    Rule engine adds component-specific risk warnings.
    """
    logger.info(
        "POST /analyze | components: %s",
        body.components[:80],
    )

    # --- Rule engine: fast risk flags ---
    rule_risks = get_rule_based_risks(body.components, body.description)
    if rule_risks:
        logger.info("Rule engine matched %d risk(s)", len(rule_risks))

    # --- AI call ---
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

    # --- Validate AI output structure ---
    valid, validation_error = validate_analyze(ai_result)
    if not valid:
        logger.warning("Validation failed on /analyze: %s", validation_error)
        return JSONResponse(
            status_code=502,
            content=err(f"AI response failed validation: {validation_error}"),
        )

    # --- Merge rule-based risks into AI risks ---
    if rule_risks:
        ai_result["risks"] = rule_risks + ai_result.get("risks", [])
        ai_result["rule_risks_added"] = len(rule_risks)

    logger.info(
        "/analyze complete — score: %s, %d risks",
        ai_result.get("score"),
        len(ai_result.get("risks", [])),
    )
    return ok(ai_result)


@app.post("/debug-guide", tags=["debugging"])
def debug_guide(body: DebugGuideRequest):
    """
    Debug Guide Generator — produces a step-by-step bench debugging plan
    with tools, test points, expected values, and failure paths.
    """
    logger.info(
        "POST /debug-guide | problem: %s",
        body.problem[:60],
    )

    # --- AI call ---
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

    # --- Validate AI output structure ---
    valid, validation_error = validate_debug_guide(ai_result)
    if not valid:
        logger.warning("Validation failed on /debug-guide: %s", validation_error)
        return JSONResponse(
            status_code=502,
            content=err(f"AI response failed validation: {validation_error}"),
        )

    logger.info(
        "/debug-guide complete — %d steps",
        len(ai_result.get("steps", [])),
    )
    return ok(ai_result)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)
