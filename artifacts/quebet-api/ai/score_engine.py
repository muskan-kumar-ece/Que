"""
Design Score Engine — lightweight logic-based circuit quality scoring.
No ML model required; uses keyword heuristics to classify issue severity.
"""

import logging

logger = logging.getLogger("quebet.score")

# ---------------------------------------------------------------------------
# Issue severity classification — keyword heuristics
# ---------------------------------------------------------------------------

_HIGH_KEYWORDS = [
    "short circuit", "reverse polarity", "overcurrent", "overvoltage",
    "burn", "burnt", "damage", "damaged", "broken", "fail", "failure",
    "critical", "overload", "fire", "hazard", "destroy", "unsafe",
    "electrocute", "explode", "fuse", "meltdown", "arc",
]

_MEDIUM_KEYWORDS = [
    "incorrect", "wrong", "missing", "loose", "overheat", "overheating",
    "hot", "warm", "thermal", "intermittent", "insufficient", "inefficient",
    "high power", "power loss", "not connected", "disconnected",
    "poor solder", "cold solder", "weak",
]


def _classify_issue(issue: str) -> str:
    """Return 'high', 'medium', or 'low' based on keywords in the issue string."""
    text = issue.lower()
    for kw in _HIGH_KEYWORDS:
        if kw in text:
            return "high"
    for kw in _MEDIUM_KEYWORDS:
        if kw in text:
            return "medium"
    return "low"


# ---------------------------------------------------------------------------
# Grade thresholds
# ---------------------------------------------------------------------------

def _grade(score: int) -> str:
    if score >= 85:
        return "Excellent"
    if score >= 65:
        return "Good"
    if score >= 40:
        return "Risky"
    return "Poor"


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def calculate_score(issues: list[str], risks: list[str]) -> dict:
    """
    Compute a design quality score (0–100) based on identified issues and risks.

    Deductions:
        High issue   → −20
        Medium issue → −10
        Low issue    → −5
        Each risk    → −10

    Args:
        issues: List of issue description strings from AI analysis.
        risks:  List of risk description strings from AI analysis.

    Returns:
        {
            "score":          int (0–100),
            "grade":          str ("Excellent" | "Good" | "Risky" | "Poor"),
            "issue_breakdown": {"high": int, "medium": int, "low": int}
        }
    """
    score = 100
    breakdown = {"high": 0, "medium": 0, "low": 0}

    for issue in issues:
        severity = _classify_issue(issue)
        breakdown[severity] += 1
        if severity == "high":
            score -= 20
        elif severity == "medium":
            score -= 10
        else:
            score -= 5

    score -= len(risks) * 10

    score = max(0, min(100, score))

    logger.info(
        "Score calculated | raw=%d | issues: H%d M%d L%d | risks: %d | grade: %s",
        score, breakdown["high"], breakdown["medium"], breakdown["low"],
        len(risks), _grade(score),
    )

    return {
        "score": score,
        "grade": _grade(score),
        "issue_breakdown": breakdown,
    }


def calculate_improved_score(original_score: int, improvements_count: int) -> dict:
    """
    Estimate the circuit score after applying all suggested improvements.

    Each improvement contributes +8 points (capped at 100).

    Args:
        original_score:     Score from calculate_score().
        improvements_count: Number of improvements in the suggestion list.

    Returns:
        {
            "improved_score": int (0–100),
            "gain":           int
        }
    """
    if improvements_count <= 0:
        return {"improved_score": original_score, "gain": 0}

    # +8 per improvement, slightly diminishing for large sets
    gain_per = 8 if improvements_count <= 4 else 6
    total_gain = min(improvements_count * gain_per, 40)   # cap single-session gain at +40

    improved = min(100, original_score + total_gain)
    actual_gain = improved - original_score

    logger.info(
        "Improved score | original=%d → improved=%d | gain=%d (%d improvements)",
        original_score, improved, actual_gain, improvements_count,
    )

    return {
        "improved_score": improved,
        "gain": actual_gain,
    }
