"""
QUEBET — AI Electronics Engineer API
A FastAPI backend that uses AI to diagnose circuits, analyze risks,
and generate step-by-step debug guides like a real electronics engineer.
"""

import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, field_validator

from ai.diagnose_prompt import build_diagnose_prompt
from ai.risk_prompt import build_risk_prompt
from ai.debug_prompt import build_debug_prompt
from ai.ai_service import call_ai

# ---------------------------------------------------------------------------
# App setup
# ---------------------------------------------------------------------------

app = FastAPI(
    title="QUEBET — AI Electronics Engineer",
    description="Diagnose circuits, analyze risks, and generate debug guides using AI.",
    version="1.0.0",
)

# Allow all origins for MVP — tighten in production
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Request / Response schemas (Pydantic validates all inputs)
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
# Routes
# ---------------------------------------------------------------------------

@app.get("/", tags=["health"])
def health_check():
    """Health check endpoint — confirms the API is running."""
    return {"status": "ok", "service": "QUEBET AI Electronics Engineer API"}


@app.post("/diagnose", tags=["diagnosis"])
def diagnose_circuit(body: DiagnoseRequest):
    """
    Circuit Diagnosis — identify failure causes ranked by likelihood,
    with specific multimeter / oscilloscope checks.
    """
    try:
        prompt = build_diagnose_prompt(body.problem, body.components, body.description)
        result = call_ai(prompt)
        return result
    except ValueError as e:
        # AI returned unparseable output
        raise HTTPException(status_code=502, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI service error: {str(e)}")


@app.post("/analyze", tags=["risk"])
def analyze_risk(body: AnalyzeRequest):
    """
    Risk Analyzer — score 0-100 risk level, list specific risks,
    and suggest concrete fixes.
    """
    try:
        prompt = build_risk_prompt(body.components, body.description)
        result = call_ai(prompt)
        return result
    except ValueError as e:
        raise HTTPException(status_code=502, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI service error: {str(e)}")


@app.post("/debug-guide", tags=["debugging"])
def debug_guide(body: DebugGuideRequest):
    """
    Debug Guide Generator — produce a step-by-step bench debugging plan
    with tools, test points, expected values, and failure paths.
    """
    try:
        prompt = build_debug_prompt(body.problem, body.issues)
        result = call_ai(prompt)
        return result
    except ValueError as e:
        raise HTTPException(status_code=502, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI service error: {str(e)}")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)
