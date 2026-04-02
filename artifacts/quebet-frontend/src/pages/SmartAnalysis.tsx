import { useState, useRef, useCallback } from "react";
import Layout from "@/components/Layout";
import {
  Zap, AlertTriangle, ShieldAlert, Wrench, BarChart2, Upload, X, Rocket, ArrowRight,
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

interface SmartResult {
  issues: string[];
  risks: string[];
  suggestions: string[];
  improvements: Improvement[];
  confidence: string;
  image_used?: boolean;
}

export default function SmartAnalysis() {
  const [problem, setProblem] = useState("");
  const [components, setComponents] = useState("");
  const [preview, setPreview] = useState<string | null>(null);
  const [fileName, setFileName] = useState<string | null>(null);
  const [dragging, setDragging] = useState(false);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<SmartResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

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

  async function runAnalysis(e: React.FormEvent) {
    e.preventDefault();
    if (!canSubmit) return;
    setLoading(true);
    setResult(null);
    setError(null);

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
    } catch (e: any) {
      setError(e.message ?? "Failed to run smart analysis");
    } finally {
      setLoading(false);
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
      {/* ── Header ── */}
      <div className="mb-8">
        <div className="flex items-center gap-3 mb-3">
          <div className="w-9 h-9 rounded-xl bg-primary/10 border border-primary/25 flex items-center justify-center">
            <Zap className="w-4.5 h-4.5 text-primary" />
          </div>
          <div>
            <h1 className="text-2xl font-bold text-foreground tracking-tight">Smart Analysis</h1>
            <p className="text-sm text-muted-foreground font-mono">
              image + description + components — unified AI diagnosis + improvements
            </p>
          </div>
        </div>
        <p className="text-sm text-muted-foreground max-w-2xl">
          Combine a circuit image, problem description, and component list for the most accurate
          AI diagnosis — with automatic improvement suggestions and component replacements.
        </p>
      </div>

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
          <div className="p-3 rounded-lg border border-destructive/30 bg-destructive/5 text-sm text-destructive font-mono">
            {error}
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
              {preview ? "Scanning image + analyzing circuit…" : "Running smart circuit analysis…"}
            </p>
            <p className="text-xs text-muted-foreground font-mono mt-1">
              Diagnosing · assessing risks · generating improvements
            </p>
          </div>
        </div>
      )}

      {/* ── Results ── */}
      {!loading && result && (
        <div className="space-y-5">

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
                    {/* Header row */}
                    <div className="flex items-start gap-2.5">
                      <span className="text-xs font-mono text-primary/50 w-5 shrink-0 mt-0.5">
                        {String(i + 1).padStart(2, "0")}
                      </span>
                      <p className="text-sm text-muted-foreground leading-snug flex-1">
                        <span className="text-foreground/70 font-medium">Problem: </span>
                        {imp.problem}
                      </p>
                    </div>

                    {/* Suggestion → Replacement */}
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
