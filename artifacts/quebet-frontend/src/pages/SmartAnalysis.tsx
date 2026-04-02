import { useState, useRef, useCallback, useEffect } from "react";
import Layout from "@/components/Layout";
import {
  Zap, AlertTriangle, ShieldAlert, Wrench, BarChart2,
  Upload, X, Rocket, ArrowRight, TrendingUp, FileDown, CheckCircle,
  Clock, History, RefreshCw, Copy,
} from "lucide-react";

const BASE = import.meta.env.BASE_URL;
const ACCEPTED = ["image/jpeg", "image/jpg", "image/png", "image/webp"];
const MAX_MB = 10;

interface Improvement {
  problem: string;
  suggestion: string;
  replacement: string;
  reason: string;
}

interface ScoreData {
  current: number;
  improved: number;
  gain: number;
  grade: string;
}

interface SmartResult {
  issues: string[];
  risks: string[];
  suggestions: string[];
  improvements: Improvement[];
  score: ScoreData;
  confidence: string;
  image_used?: boolean;
}

interface HistoryEntry {
  id: string;
  timestamp: string;
  problem: string;
  components: string;
  score: number;
  grade: string;
  issues_count: number;
  image_used: boolean;
}

// ── Animated count-up hook ────────────────────────────────────────────────────
function useCountUp(target: number, duration = 900): number {
  const [value, setValue] = useState(0);
  useEffect(() => {
    setValue(0);
    if (target === 0) return;
    const start = performance.now();
    let raf: number;
    function step(now: number) {
      const elapsed = now - start;
      const progress = Math.min(elapsed / duration, 1);
      // ease-out cubic
      const eased = 1 - Math.pow(1 - progress, 3);
      setValue(Math.round(eased * target));
      if (progress < 1) raf = requestAnimationFrame(step);
    }
    raf = requestAnimationFrame(step);
    return () => cancelAnimationFrame(raf);
  }, [target, duration]);
  return value;
}

// ── Score colour helpers ──────────────────────────────────────────────────────
function scoreColor(score: number) {
  if (score > 75) return { text: "text-primary", bar: "bg-primary", glow: "rgba(15,184,102,0.35)" };
  if (score >= 50) return { text: "text-amber-400", bar: "bg-amber-400", glow: "rgba(245,158,11,0.35)" };
  return { text: "text-destructive", bar: "bg-destructive", glow: "rgba(239,68,68,0.35)" };
}

function gradeColor(grade: string) {
  const g = grade.toLowerCase();
  if (g === "excellent") return "text-primary bg-primary/10 border-primary/30";
  if (g === "good")      return "text-sky-400 bg-sky-400/10 border-sky-400/30";
  if (g === "risky")     return "text-amber-400 bg-amber-400/10 border-amber-400/30";
  return "text-destructive bg-destructive/10 border-destructive/30";
}

// ── Score Panel component ─────────────────────────────────────────────────────
function ScorePanel({ score }: { score: ScoreData }) {
  const animCurrent  = useCountUp(score.current, 900);
  const animImproved = useCountUp(score.improved, 1100);
  const animGain     = useCountUp(score.gain, 1100);
  const barWidth     = Math.round((animCurrent / 100) * 100);
  const barImproved  = Math.round((animImproved / 100) * 100);
  const col          = scoreColor(score.current);
  const colImp       = scoreColor(score.improved);

  return (
    <div className="rounded-xl border border-border/50 bg-muted/20 p-5 space-y-5
      hover:border-border/70 transition-all duration-200">

      {/* Header */}
      <div className="flex items-center gap-2.5">
        <BarChart2 className="w-4 h-4 text-muted-foreground shrink-0" />
        <h2 className="text-sm font-semibold text-foreground uppercase tracking-wider">
          Design Score
        </h2>
        <span className={`ml-auto text-xs font-semibold px-2.5 py-0.5 rounded-full border ${gradeColor(score.grade)}`}>
          {score.grade}
        </span>
      </div>

      {/* Score numbers row */}
      <div className="flex items-center justify-between gap-4">

        {/* Current score */}
        <div className="flex-1 text-center">
          <div className={`text-5xl font-black tabular-nums tracking-tight ${col.text}`}
            style={{ textShadow: `0 0 32px ${col.glow}` }}>
            {animCurrent}
          </div>
          <p className="text-xs text-muted-foreground font-mono mt-1">Current</p>
        </div>

        {/* Arrow + gain */}
        <div className="flex flex-col items-center gap-1 px-2">
          <TrendingUp className="w-5 h-5 text-primary/60" />
          {score.gain > 0 && (
            <span className="text-xs font-bold text-primary font-mono">+{animGain}</span>
          )}
        </div>

        {/* Improved score */}
        <div className="flex-1 text-center">
          <div className={`text-5xl font-black tabular-nums tracking-tight ${colImp.text}`}
            style={{ textShadow: `0 0 32px ${colImp.glow}` }}>
            {animImproved}
          </div>
          <p className="text-xs text-muted-foreground font-mono mt-1">After fixes</p>
        </div>
      </div>

      {/* Progress bars */}
      <div className="space-y-2.5">

        {/* Current bar */}
        <div className="space-y-1">
          <div className="flex justify-between text-[10px] font-mono text-muted-foreground/60">
            <span>Current quality</span>
            <span>{score.current}/100</span>
          </div>
          <div className="h-2 rounded-full bg-muted/40 overflow-hidden">
            <div
              className={`h-full rounded-full transition-all duration-[900ms] ease-out ${col.bar}`}
              style={{ width: `${barWidth}%` }}
            />
          </div>
        </div>

        {/* Improved bar */}
        {score.gain > 0 && (
          <div className="space-y-1">
            <div className="flex justify-between text-[10px] font-mono text-muted-foreground/60">
              <span>After improvements</span>
              <span>{score.improved}/100</span>
            </div>
            <div className="h-2 rounded-full bg-muted/40 overflow-hidden">
              <div
                className={`h-full rounded-full transition-all duration-[1100ms] ease-out ${colImp.bar}`}
                style={{ width: `${barImproved}%` }}
              />
            </div>
          </div>
        )}
      </div>

      {/* Score legend */}
      <div className="flex gap-3 pt-1">
        {(["Excellent ≥85", "Good ≥65", "Risky ≥40", "Poor <40"] as const).map((label) => {
          const [name] = label.split(" ");
          return (
            <div key={label} className="flex items-center gap-1.5 text-[10px] text-muted-foreground/50">
              <span className={`w-2 h-2 rounded-full ${
                name === "Excellent" ? "bg-primary" :
                name === "Good" ? "bg-sky-400" :
                name === "Risky" ? "bg-amber-400" :
                "bg-destructive"
              }`} />
              {label}
            </div>
          );
        })}
      </div>
    </div>
  );
}

// ── Main page ─────────────────────────────────────────────────────────────────
export default function SmartAnalysis() {
  const [problem, setProblem] = useState("");
  const [components, setComponents] = useState("");
  const [preview, setPreview] = useState<string | null>(null);
  const [fileName, setFileName] = useState<string | null>(null);
  const [dragging, setDragging] = useState(false);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<SmartResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [downloading, setDownloading] = useState(false);
  const [toast, setToast] = useState<string | null>(null);
  const [history, setHistory] = useState<HistoryEntry[]>([]);
  const [isRetry, setIsRetry] = useState(false);
  const [copied, setCopied] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    try {
      const saved = localStorage.getItem("quebet-smart-input");
      if (saved) {
        const parsed = JSON.parse(saved);
        if (parsed.problem) setProblem(parsed.problem);
        if (parsed.components) setComponents(parsed.components);
      }
    } catch {}
  }, []);

  useEffect(() => {
    if (problem || components) {
      localStorage.setItem("quebet-smart-input", JSON.stringify({ problem, components }));
    } else {
      localStorage.removeItem("quebet-smart-input");
    }
  }, [problem, components]);

  useEffect(() => {
    fetch(`${BASE}api/quebet/history`)
      .then((r) => r.json())
      .then((j) => { if (j.success) setHistory(j.data.history ?? []); })
      .catch(() => {});
  }, []);

  // Auto-dismiss toast after 3 s
  useEffect(() => {
    if (!toast) return;
    const t = setTimeout(() => setToast(null), 3000);
    return () => clearTimeout(t);
  }, [toast]);

  function loadFile(file: File) {
    if (!ACCEPTED.includes(file.type)) {
      setError("Please upload a JPEG, PNG, or WebP image.");
      return;
    }
    if (file.size > MAX_MB * 1024 * 1024) {
      setError(`Image must be smaller than ${MAX_MB} MB.`);
      return;
    }
    setError(null);
    setFileName(file.name);
    const reader = new FileReader();
    reader.onload = (e) => setPreview(e.target?.result as string);
    reader.readAsDataURL(file);
  }

  const onDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setDragging(false);
    const file = e.dataTransfer.files[0];
    if (file) loadFile(file);
  }, []);

  function clearImage() {
    setPreview(null);
    setFileName(null);
    if (fileInputRef.current) fileInputRef.current.value = "";
  }

  const canSubmit = problem.trim().length > 0 && components.trim().length > 0;

  function retryAnalysis() {
    setIsRetry(true);
    setError(null);
    setResult(null);
    setLoading(true);
    doAnalysis();
  }

  function copyResults() {
    if (!result) return;
    const lines: string[] = [];
    if (result.issues.length) {
      lines.push("ISSUES:", ...result.issues.map((s, i) => `  ${i + 1}. ${s}`), "");
    }
    if (result.risks.length) {
      lines.push("RISKS:", ...result.risks.map((s, i) => `  ${i + 1}. ${s}`), "");
    }
    if (result.suggestions.length) {
      lines.push("SUGGESTIONS:", ...result.suggestions.map((s, i) => `  ${i + 1}. ${s}`), "");
    }
    navigator.clipboard.writeText(lines.join("\n")).then(() => {
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }).catch(() => {
      setToast("Failed: clipboard access denied");
    });
  }

  async function doAnalysis() {
    try {
      const body: Record<string, string> = {
        problem: problem.trim(),
        components: components.trim(),
      };
      if (preview) {
        body.image_data = preview;
        body.filename = fileName ?? "circuit.jpg";
      }

      const res = await fetch(`${BASE}api/quebet/analyze-smart`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });
      const json = await res.json();
      if (!json.success) throw new Error(json.error || "Analysis failed");
      setResult(json.data as SmartResult);
      fetch(`${BASE}api/quebet/history`)
        .then((r) => r.json())
        .then((j) => { if (j.success) setHistory(j.data.history ?? []); })
        .catch(() => {});
    } catch (e: any) {
      setError(e.message ?? "Failed to run smart analysis");
    } finally {
      setLoading(false);
      setIsRetry(false);
    }
  }

  async function runAnalysis(e: React.FormEvent) {
    e.preventDefault();
    if (!canSubmit) return;
    setIsRetry(false);
    setLoading(true);
    setResult(null);
    setError(null);
    doAnalysis();
  }

  async function downloadReport() {
    if (!result) return;
    setDownloading(true);
    try {
      const res = await fetch(`${BASE}api/quebet/generate-report`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          issues:       result.issues,
          risks:        result.risks,
          suggestions:  result.suggestions,
          improvements: result.improvements,
          score:        result.score,
          confidence:   result.confidence,
        }),
      });

      if (!res.ok) {
        const json = await res.json().catch(() => ({}));
        throw new Error((json as any).error ?? "Report generation failed");
      }

      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      const cd = res.headers.get("content-disposition") ?? "";
      const match = cd.match(/filename="(.+?)"/);
      a.href = url;
      a.download = match?.[1] ?? "quebet-report.pdf";
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
      setToast("Report downloaded successfully");
    } catch (e: any) {
      setToast(`Failed: ${e.message ?? "unknown error"}`);
    } finally {
      setDownloading(false);
    }
  }

  function trySample() {
    setProblem("LED does not light up after connecting 5V supply. The LM7805 runs very hot.");
    setComponents("Arduino Uno, LED (red 5mm), 220Ω resistor, LM7805 voltage regulator, 9V battery");
  }

  const confidenceColor = (c: string) => {
    const lc = c.toLowerCase();
    if (lc.startsWith("high")) return "text-primary border-primary/30 bg-primary/10";
    if (lc.startsWith("medium")) return "text-amber-400 border-amber-400/30 bg-amber-400/10";
    return "text-destructive border-destructive/30 bg-destructive/10";
  };

  return (
    <Layout>
      {/* ── Toast ── */}
      {toast && (
        <div className={`
          fixed bottom-6 right-6 z-50 flex items-center gap-3 px-4 py-3 rounded-xl
          border shadow-lg backdrop-blur-sm transition-all duration-300
          ${toast.startsWith("Failed")
            ? "bg-destructive/10 border-destructive/30 text-destructive"
            : "bg-primary/10 border-primary/30 text-primary"
          }
        `}>
          <CheckCircle className="w-4 h-4 shrink-0" />
          <span className="text-sm font-medium">{toast}</span>
        </div>
      )}

      {/* ── Header ── */}
      <div className="mb-8">
        <div className="flex items-center gap-3 mb-3">
          <div className="w-9 h-9 rounded-xl bg-primary/10 border border-primary/25 flex items-center justify-center">
            <Zap className="w-4.5 h-4.5 text-primary" />
          </div>
          <div>
            <h1 className="text-2xl font-bold text-foreground tracking-tight">Smart Analysis</h1>
            <p className="text-sm text-muted-foreground font-mono">
              diagnosis · design score · improvement engine
            </p>
          </div>
        </div>
        <p className="text-sm text-muted-foreground max-w-2xl">
          Get a full circuit diagnosis, a numerical design quality score, and specific component
          replacements — all in one run.
        </p>
      </div>

      {/* ── Recent Analyses ── */}
      {history.length > 0 && (
        <div className="mb-8">
          <div className="flex items-center gap-2 mb-3">
            <History className="w-4 h-4 text-muted-foreground" />
            <span className="text-xs font-mono text-muted-foreground uppercase tracking-wider">
              Recent Analyses
            </span>
          </div>
          <div className="flex gap-3 overflow-x-auto pb-2">
            {history.map((h) => {
              const gradeColor =
                h.grade === "Excellent" ? "text-primary border-primary/30 bg-primary/8"
                : h.grade === "Good" ? "text-sky-400 border-sky-400/30 bg-sky-400/8"
                : h.grade === "Risky" ? "text-amber-400 border-amber-400/30 bg-amber-400/8"
                : "text-destructive border-destructive/30 bg-destructive/8";
              return (
                <button
                  key={h.id}
                  type="button"
                  onClick={() => {
                    setProblem(h.problem);
                    setComponents(h.components);
                    setResult(null);
                    setError(null);
                  }}
                  className="flex-shrink-0 w-56 p-3 rounded-xl border border-border/50
                    bg-muted/30 hover:bg-muted/50 hover:border-primary/30
                    text-left transition-all duration-200 group"
                >
                  <p className="text-xs text-foreground font-medium line-clamp-2 mb-2 group-hover:text-primary transition-colors">
                    {h.problem}
                  </p>
                  <div className="flex items-center justify-between">
                    <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full border ${gradeColor}`}>
                      {h.score} · {h.grade}
                    </span>
                    <span className="flex items-center gap-1 text-[10px] text-muted-foreground">
                      <Clock className="w-3 h-3" />
                      {new Date(h.timestamp).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}
                    </span>
                  </div>
                </button>
              );
            })}
          </div>
        </div>
      )}

      {/* ── Form ── */}
      <form onSubmit={runAnalysis} className="space-y-5 mb-8">

        {/* Problem description */}
        <div className="space-y-1.5">
          <label className="text-xs font-mono text-muted-foreground uppercase tracking-wider">
            Problem Description <span className="text-destructive">*</span>
          </label>
          <textarea
            value={problem}
            onChange={(e) => setProblem(e.target.value)}
            rows={3}
            placeholder="e.g. LED does not light up after connecting 5V supply. LM7805 regulator runs very hot."
            className="w-full px-4 py-3 bg-muted/40 border border-border rounded-lg text-sm
              text-foreground placeholder:text-muted-foreground/40 font-mono resize-none
              focus:outline-none focus:border-primary/50 focus:bg-muted/60 transition-all"
          />
        </div>

        {/* Component list */}
        <div className="space-y-1.5">
          <label className="text-xs font-mono text-muted-foreground uppercase tracking-wider">
            Component List <span className="text-destructive">*</span>
          </label>
          <input
            type="text"
            value={components}
            onChange={(e) => setComponents(e.target.value)}
            placeholder="e.g. Arduino Uno, LM7805, LED (red), 220Ω resistor, 9V battery"
            className="w-full px-4 py-2.5 bg-muted/40 border border-border rounded-lg text-sm
              font-mono text-foreground placeholder:text-muted-foreground/40
              focus:outline-none focus:border-primary/50 focus:bg-muted/60 transition-all"
          />
        </div>

        {/* Image upload */}
        <div className="space-y-1.5">
          <label className="text-xs font-mono text-muted-foreground uppercase tracking-wider">
            Circuit Image{" "}
            <span className="text-muted-foreground/50 normal-case">(optional — improves accuracy)</span>
          </label>

          {!preview ? (
            <div
              onClick={() => fileInputRef.current?.click()}
              onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
              onDragLeave={() => setDragging(false)}
              onDrop={onDrop}
              className={`
                flex items-center justify-center gap-3 h-28 rounded-xl border-2 border-dashed
                cursor-pointer transition-all duration-200 select-none
                ${dragging
                  ? "border-primary bg-primary/8"
                  : "border-border/50 bg-muted/20 hover:border-primary/40 hover:bg-muted/30"
                }
              `}
            >
              <div className={`w-10 h-10 rounded-xl border flex items-center justify-center transition-all
                ${dragging ? "border-primary/50 bg-primary/15" : "border-border bg-muted/40"}`}>
                <Upload className={`w-4.5 h-4.5 ${dragging ? "text-primary" : "text-muted-foreground"}`} />
              </div>
              <div>
                <p className="text-sm font-medium text-foreground">
                  {dragging ? "Drop image here" : "Drop circuit image or click to browse"}
                </p>
                <p className="text-xs text-muted-foreground">JPEG · PNG · WebP · max {MAX_MB} MB</p>
              </div>
              <input
                ref={fileInputRef}
                type="file"
                accept={ACCEPTED.join(",")}
                className="hidden"
                onChange={(e) => { const f = e.target.files?.[0]; if (f) loadFile(f); }}
              />
            </div>
          ) : (
            <div className="relative rounded-xl overflow-hidden border border-border/50 bg-muted/20">
              <img src={preview} alt="Circuit" className="w-full max-h-56 object-contain" />
              <button
                type="button"
                onClick={clearImage}
                className="absolute top-2 right-2 w-7 h-7 rounded-full bg-background/80 backdrop-blur-sm
                  border border-border flex items-center justify-center
                  hover:bg-destructive/10 hover:border-destructive/40 hover:text-destructive transition-all"
              >
                <X className="w-3 h-3" />
              </button>
              {fileName && (
                <p className="text-[10px] font-mono text-muted-foreground px-3 py-1.5">{fileName}</p>
              )}
            </div>
          )}
        </div>

        {/* Error */}
        {error && (
          <div className="p-4 rounded-xl border border-destructive/30 bg-destructive/5 flex items-center justify-between gap-4">
            <span className="text-sm text-destructive font-mono flex-1">{error}</span>
            {canSubmit && (
              <button
                type="button"
                onClick={retryAnalysis}
                disabled={loading}
                className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg
                  bg-destructive/10 hover:bg-destructive/20 border border-destructive/25
                  text-destructive text-xs font-semibold transition-all
                  disabled:opacity-40 disabled:cursor-not-allowed shrink-0"
              >
                <RefreshCw className={`w-3.5 h-3.5 ${loading ? "animate-spin" : ""}`} />
                Retry
              </button>
            )}
          </div>
        )}

        {/* Buttons */}
        <div className="flex gap-3">
          <button
            type="submit"
            disabled={!canSubmit || loading}
            className="flex-1 py-3 bg-primary text-background rounded-lg font-semibold text-sm
              hover:bg-primary/90 disabled:opacity-40 disabled:cursor-not-allowed transition-all
              hover:shadow-[0_0_20px_rgba(15,184,102,0.35)] flex items-center justify-center gap-2"
          >
            <Zap className="w-4 h-4" />
            {loading ? "Running Smart Analysis…" : "Run Smart Analysis"}
          </button>
          <button
            type="button"
            onClick={trySample}
            disabled={loading}
            className="px-5 py-3 border border-border/60 rounded-lg text-sm text-muted-foreground
              hover:border-primary/40 hover:text-primary hover:bg-primary/5 transition-all disabled:opacity-40"
          >
            Try Sample
          </button>
        </div>
      </form>

      {/* ── Loading ── */}
      {loading && (
        <div className="flex flex-col items-center justify-center py-14 gap-4">
          <div className="flex items-end gap-1" style={{ height: 32 }}>
            {[10, 20, 28, 18, 24, 14, 30, 22, 16, 26].map((h, i) => (
              <span
                key={i}
                className="w-1.5 rounded-full bg-primary animate-pulse"
                style={{ height: h, animationDelay: `${i * 0.08}s`, animationDuration: "0.8s" }}
              />
            ))}
          </div>
          <div className="text-center">
            <p className="text-sm font-medium text-foreground">
              {isRetry
                ? "Re-running analysis…"
                : preview
                  ? "Scanning image + analyzing circuit…"
                  : "Running smart circuit analysis…"}
            </p>
            <p className="text-xs text-muted-foreground font-mono mt-1">
              {isRetry ? "Retrying with same inputs" : "Diagnosing · scoring · generating improvements"}
            </p>
          </div>
        </div>
      )}

      {/* ── Results ── */}
      {!loading && result && (
        <div className="space-y-5">

          {/* ── Design Score Panel ── */}
          {result.score && <ScorePanel score={result.score} />}

          {/* ── Action buttons row ── */}
          <div className="flex justify-end gap-2">
            <button
              onClick={copyResults}
              className="flex items-center gap-2 px-4 py-2 rounded-xl
                bg-muted/40 hover:bg-muted/60 border border-border/50 hover:border-primary/30
                text-muted-foreground hover:text-primary text-sm font-semibold transition-all duration-200"
            >
              {copied ? <CheckCircle className="w-4 h-4 text-primary" /> : <Copy className="w-4 h-4" />}
              {copied ? "Copied!" : "Copy Results"}
            </button>
            <button
              onClick={downloadReport}
              disabled={downloading}
              className="flex items-center gap-2 px-4 py-2 rounded-xl
                bg-primary/10 hover:bg-primary/20 border border-primary/25 hover:border-primary/50
                text-primary text-sm font-semibold transition-all duration-200
                disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <FileDown className={`w-4 h-4 ${downloading ? "animate-bounce" : ""}`} />
              {downloading ? "Generating…" : "Download Report"}
            </button>
          </div>

          {/* Confidence row */}
          <div className="flex items-center gap-3 flex-wrap">
            <BarChart2 className="w-4 h-4 text-muted-foreground" />
            <span className="text-xs font-mono text-muted-foreground uppercase tracking-wider">
              Confidence
            </span>
            <span className={`text-xs font-semibold px-3 py-1 rounded-full border ${confidenceColor(result.confidence)}`}>
              {result.confidence}
            </span>
            {result.image_used && (
              <span className="text-xs font-mono text-primary/60 bg-primary/8 border border-primary/15 px-2 py-0.5 rounded-full ml-auto">
                ✓ image analysed
              </span>
            )}
          </div>

          {/* Issues */}
          <div
            className={`rounded-xl border p-5 transition-all duration-200
              ${result.issues.length > 0
                ? "border-destructive/25 bg-destructive/5 hover:border-destructive/40 hover:shadow-[0_0_20px_rgba(239,68,68,0.07)]"
                : "border-border/40 bg-muted/20"
              }`}
          >
            <div className="flex items-center gap-2.5 mb-4">
              <AlertTriangle className={`w-4 h-4 shrink-0 ${result.issues.length > 0 ? "text-destructive" : "text-muted-foreground"}`} />
              <h2 className="text-sm font-semibold text-foreground uppercase tracking-wider">Issues</h2>
              <span className={`ml-auto text-xs font-mono px-2 py-0.5 rounded-full
                ${result.issues.length > 0 ? "text-destructive/80 bg-destructive/10" : "text-muted-foreground bg-muted/40"}`}>
                {result.issues.length}
              </span>
            </div>
            {result.issues.length === 0 ? (
              <p className="text-sm text-primary font-mono">✓ No issues detected</p>
            ) : (
              <ul className="space-y-3">
                {result.issues.map((issue, i) => (
                  <li key={i} className="flex items-start gap-2.5 text-sm">
                    <span className="mt-0.5 text-xs font-mono text-destructive/60 w-5 shrink-0">
                      {String(i + 1).padStart(2, "0")}
                    </span>
                    <span className="text-muted-foreground leading-snug">{issue}</span>
                  </li>
                ))}
              </ul>
            )}
          </div>

          {/* Risks */}
          <div
            className="rounded-xl border border-amber-500/20 bg-amber-500/5 p-5
              hover:border-amber-500/35 hover:bg-amber-500/8 transition-all duration-200
              hover:shadow-[0_0_20px_rgba(245,158,11,0.07)]"
          >
            <div className="flex items-center gap-2.5 mb-4">
              <ShieldAlert className="w-4 h-4 text-amber-400 shrink-0" />
              <h2 className="text-sm font-semibold text-foreground uppercase tracking-wider">Risks</h2>
              <span className="ml-auto text-xs font-mono text-amber-400/70 bg-amber-400/10 px-2 py-0.5 rounded-full">
                {result.risks.length}
              </span>
            </div>
            {result.risks.length === 0 ? (
              <p className="text-sm text-muted-foreground">No specific risks identified.</p>
            ) : (
              <ul className="space-y-2">
                {result.risks.map((risk, i) => (
                  <li key={i} className="flex items-start gap-2 text-sm">
                    <span className="mt-1.5 w-1.5 h-1.5 rounded-full bg-amber-400/60 shrink-0" />
                    <span className="text-muted-foreground leading-snug">{risk}</span>
                  </li>
                ))}
              </ul>
            )}
          </div>

          {/* Suggestions */}
          {result.suggestions.length > 0 && (
            <div
              className="rounded-xl border border-cyan-500/20 bg-cyan-500/5 p-5
                hover:border-cyan-500/35 hover:bg-cyan-500/8 transition-all duration-200
                hover:shadow-[0_0_20px_rgba(13,207,207,0.07)]"
            >
              <div className="flex items-center gap-2.5 mb-4">
                <Wrench className="w-4 h-4 text-cyan-400 shrink-0" />
                <h2 className="text-sm font-semibold text-foreground uppercase tracking-wider">Suggestions</h2>
                <span className="ml-auto text-xs font-mono text-cyan-400/70 bg-cyan-500/10 px-2 py-0.5 rounded-full">
                  {result.suggestions.length}
                </span>
              </div>
              <ul className="space-y-3">
                {result.suggestions.map((sug, i) => (
                  <li key={i} className="flex items-start gap-2.5 text-sm">
                    <span className="mt-0.5 text-xs font-mono text-cyan-400/60 w-5 shrink-0">
                      {String(i + 1).padStart(2, "0")}
                    </span>
                    <span className="text-muted-foreground leading-snug">{sug}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* ── Improvements (Smart Suggestion Engine) ── */}
          {result.improvements && result.improvements.length > 0 && (
            <div
              className="rounded-xl border border-primary/25 bg-primary/5 p-5
                hover:border-primary/40 hover:bg-primary/8 transition-all duration-200
                hover:shadow-[0_0_24px_rgba(15,184,102,0.10)]"
            >
              <div className="flex items-center gap-2.5 mb-5">
                <Rocket className="w-4 h-4 text-primary shrink-0" />
                <h2 className="text-sm font-semibold text-foreground uppercase tracking-wider">
                  Improvements
                </h2>
                <span className="ml-auto text-xs font-mono text-primary/60 bg-primary/10 px-2 py-0.5 rounded-full">
                  {result.improvements.length}
                </span>
              </div>

              <div className="space-y-4">
                {result.improvements.map((imp, i) => (
                  <div
                    key={i}
                    className="rounded-lg border border-primary/10 bg-background/40 p-4 space-y-3
                      hover:border-primary/25 hover:bg-primary/5 transition-all duration-150"
                  >
                    <div className="flex items-start gap-2.5">
                      <span className="text-xs font-mono text-primary/50 w-5 shrink-0 mt-0.5">
                        {String(i + 1).padStart(2, "0")}
                      </span>
                      <p className="text-sm text-muted-foreground leading-snug flex-1">
                        <span className="text-foreground/70 font-medium">Problem: </span>
                        {imp.problem}
                      </p>
                    </div>

                    <div className="ml-7 space-y-2">
                      <div className="flex items-start gap-2 text-sm">
                        <ArrowRight className="w-3.5 h-3.5 text-primary/60 shrink-0 mt-0.5" />
                        <span className="text-muted-foreground leading-snug">{imp.suggestion}</span>
                      </div>

                      {imp.replacement && (
                        <div className="inline-flex items-center gap-2 px-2.5 py-1 rounded-md
                          bg-primary/10 border border-primary/20">
                          <span className="text-xs text-muted-foreground font-mono">Replace with</span>
                          <span className="text-xs font-bold text-primary font-mono">
                            {imp.replacement}
                          </span>
                        </div>
                      )}

                      {imp.reason && (
                        <p className="text-xs text-muted-foreground/70 leading-snug italic">
                          {imp.reason}
                        </p>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

        </div>
      )}
    </Layout>
  );
}
