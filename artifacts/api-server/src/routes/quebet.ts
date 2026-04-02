import { Router, type IRouter } from "express";

const router: IRouter = Router();

const PYTHON_API = "http://localhost:8000";

async function proxyPost(pythonPath: string, req: any, res: any) {
  res.setTimeout(0);
  res.socket?.setTimeout(0);

  try {
    const upstream = await fetch(`${PYTHON_API}${pythonPath}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(req.body),
      signal: AbortSignal.timeout(120_000),
    });
    const data = await upstream.json();
    res.status(upstream.status).json(data);
  } catch (err) {
    req.log.error({ err }, "QUEBET Python API error");
    if (!res.headersSent) {
      res.status(502).json({
        success: false,
        data: null,
        error: "AI backend is unavailable — please try again",
      });
    }
  }
}

router.post("/diagnose", (req, res) => proxyPost("/diagnose", req, res));
router.post("/analyze", (req, res) => proxyPost("/analyze", req, res));
router.post("/debug-guide", (req, res) => proxyPost("/debug-guide", req, res));

export default router;
