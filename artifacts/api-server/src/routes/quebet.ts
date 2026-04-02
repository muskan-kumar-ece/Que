import { Router, type IRouter } from "express";

const router: IRouter = Router();

const PYTHON_API = "http://localhost:8000";

async function proxyPost(pythonPath: string, req: any, res: any, timeoutMs = 120_000) {
  res.setTimeout(0);
  res.socket?.setTimeout(0);

  try {
    const upstream = await fetch(`${PYTHON_API}${pythonPath}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(req.body),
      signal: AbortSignal.timeout(timeoutMs),
    });
    const data = await upstream.json();
    res.status(upstream.status).json(data);
  } catch (err) {
    req.log.error({ err }, `QUEBET proxy error: ${pythonPath}`);
    if (!res.headersSent) {
      res.status(502).json({
        success: false,
        data: null,
        error: "AI backend is unavailable — please try again",
      });
    }
  }
}

// Instant rule-engine endpoints (5s timeout is generous)
router.post("/quick-check", (req, res) => proxyPost("/quick-check", req, res, 5_000));
router.post("/quick-risk", (req, res) => proxyPost("/quick-risk", req, res, 5_000));

// Full AI endpoints (up to 2 minutes)
router.post("/diagnose", (req, res) => proxyPost("/diagnose", req, res, 120_000));
router.post("/analyze", (req, res) => proxyPost("/analyze", req, res, 120_000));
router.post("/debug-guide", (req, res) => proxyPost("/debug-guide", req, res, 120_000));

// Component Helper (DB lookup is instant, AI fallback up to 60s)
router.post("/component", (req, res) => proxyPost("/component", req, res, 60_000));

// Image analysis (base64 JSON — vision model, up to 90s)
router.post("/analyze-image", (req, res) => proxyPost("/analyze-image", req, res, 90_000));

// Unified smart analysis — image + text + components + auto-suggestions (up to 180s, two AI calls)
router.post("/analyze-smart", (req, res) => proxyPost("/analyze-smart", req, res, 180_000));

// Smart Suggestion Engine — standalone suggestions endpoint (up to 60s)
router.post("/suggest", (req, res) => proxyPost("/suggest", req, res, 60_000));

export default router;
