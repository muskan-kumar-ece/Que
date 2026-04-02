import { useState, useRef, useCallback } from "react";
import Layout from "@/components/Layout";
import { ImageIcon, Cpu, AlertTriangle, Eye, Upload, X } from "lucide-react";

const BASE = import.meta.env.BASE_URL;

const ACCEPTED = ["image/jpeg", "image/jpg", "image/png", "image/webp"];
const MAX_MB = 10;

interface AnalysisResult {
  components_detected: string[];
  issues: string[];
  observations: string[];
}

export default function ImageAnalysis() {
  const [dragging, setDragging] = useState(false);
  const [preview, setPreview] = useState<string | null>(null);
  const [fileName, setFileName] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<AnalysisResult | null>(null);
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
    setResult(null);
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

  const onFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) loadFile(file);
  };

  function clearImage() {
    setPreview(null);
    setFileName(null);
    setResult(null);
    setError(null);
    if (fileInputRef.current) fileInputRef.current.value = "";
  }

  async function analyze() {
    if (!preview) return;
    setLoading(true);
    setResult(null);
    setError(null);

    try {
      const res = await fetch(`${BASE}api/quebet/analyze-image`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ image_data: preview, filename: fileName ?? "circuit.jpg" }),
      });
      const json = await res.json();
      if (!json.success) throw new Error(json.error || "Analysis failed");
      setResult(json.data as AnalysisResult);
    } catch (e: any) {
      setError(e.message ?? "Failed to analyze image");
    } finally {
      setLoading(false);
    }
  }

  return (
    <Layout>
      {/* ── Header ── */}
      <div className="mb-8">
        <div className="flex items-center gap-3 mb-3">
          <div className="w-9 h-9 rounded-xl bg-primary/10 border border-primary/25 flex items-center justify-center">
            <ImageIcon className="w-4.5 h-4.5 text-primary" />
          </div>
          <div>
            <h1 className="text-2xl font-bold text-foreground tracking-tight">Image Analysis</h1>
            <p className="text-sm text-muted-foreground font-mono">
              circuit · PCB · schematic — AI-powered vision
            </p>
          </div>
        </div>
        <p className="text-sm text-muted-foreground max-w-2xl">
          Upload a photo of your circuit board, schematic, or PCB layout. The AI will identify
          components, flag potential issues, and share engineering observations.
        </p>
      </div>

      {/* ── Drop zone ── */}
      {!preview && (
        <div
          onClick={() => fileInputRef.current?.click()}
          onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
          onDragLeave={() => setDragging(false)}
          onDrop={onDrop}
          className={`
            relative flex flex-col items-center justify-center gap-4 h-52 rounded-xl border-2 border-dashed
            cursor-pointer transition-all duration-200 select-none
            ${dragging
              ? "border-primary bg-primary/8 scale-[1.01]"
              : "border-border/50 bg-muted/20 hover:border-primary/40 hover:bg-muted/30"
            }
          `}
        >
          <div className={`w-14 h-14 rounded-2xl border flex items-center justify-center transition-all
            ${dragging ? "border-primary/50 bg-primary/15" : "border-border bg-muted/40"}`}>
            <Upload className={`w-6 h-6 ${dragging ? "text-primary" : "text-muted-foreground"}`} />
          </div>
          <div className="text-center">
            <p className="text-sm font-medium text-foreground">
              {dragging ? "Drop image here" : "Drop your circuit image here"}
            </p>
            <p className="text-xs text-muted-foreground mt-1">
              or click to browse · JPEG, PNG, WebP · max {MAX_MB} MB
            </p>
          </div>
          <input
            ref={fileInputRef}
            type="file"
            accept={ACCEPTED.join(",")}
            className="hidden"
            onChange={onFileChange}
          />
        </div>
      )}

      {/* ── Image preview ── */}
      {preview && (
        <div className="mb-6 relative">
          <div className="rounded-xl overflow-hidden border border-border/50 bg-muted/20 relative">
            <img
              src={preview}
              alt="Circuit preview"
              className="w-full max-h-80 object-contain"
            />
            {/* Clear button */}
            <button
              onClick={clearImage}
              className="absolute top-3 right-3 w-8 h-8 rounded-full bg-background/80 backdrop-blur-sm
                border border-border flex items-center justify-center
                hover:bg-destructive/10 hover:border-destructive/40 hover:text-destructive
                transition-all duration-150"
            >
              <X className="w-3.5 h-3.5" />
            </button>
          </div>
          {fileName && (
            <p className="mt-2 text-xs font-mono text-muted-foreground">{fileName}</p>
          )}
        </div>
      )}

      {/* ── Error ── */}
      {error && (
        <div className="mb-5 p-4 rounded-lg border border-destructive/30 bg-destructive/5 text-sm text-destructive font-mono">
          {error}
        </div>
      )}

      {/* ── Analyze button ── */}
      {preview && (
        <div className="mb-8">
          <button
            onClick={analyze}
            disabled={loading}
            className="w-full py-3 bg-primary text-background rounded-lg font-semibold text-sm
              hover:bg-primary/90 disabled:opacity-40 disabled:cursor-not-allowed transition-all
              hover:shadow-[0_0_20px_rgba(15,184,102,0.35)]"
          >
            {loading ? "Analyzing image…" : "Analyze Image"}
          </button>
        </div>
      )}

      {/* ── Loading animation ── */}
      {loading && (
        <div className="flex flex-col items-center justify-center py-12 gap-4">
          <div className="flex gap-1.5">
            {[0, 1, 2, 3, 4].map((i) => (
              <span
                key={i}
                className="w-1.5 h-6 rounded-full bg-primary animate-pulse"
                style={{ animationDelay: `${i * 0.12}s`, animationDuration: "0.9s" }}
              />
            ))}
          </div>
          <div className="text-center">
            <p className="text-sm font-medium text-foreground">AI is scanning your circuit…</p>
            <p className="text-xs text-muted-foreground font-mono mt-1">
              Identifying components · checking for issues
            </p>
          </div>
        </div>
      )}

      {/* ── Results ── */}
      {!loading && result && (
        <div className="space-y-5">

          {/* Components Detected */}
          <div
            className="rounded-xl border border-primary/20 bg-primary/5 p-5
              hover:border-primary/35 hover:bg-primary/8 transition-all duration-200
              hover:shadow-[0_0_20px_rgba(15,184,102,0.07)]"
          >
            <div className="flex items-center gap-2.5 mb-4">
              <Cpu className="w-4 h-4 text-primary shrink-0" />
              <h2 className="text-sm font-semibold text-foreground uppercase tracking-wider">
                Components Detected
              </h2>
              <span className="ml-auto text-xs font-mono text-primary/60 bg-primary/10 px-2 py-0.5 rounded-full">
                {result.components_detected.length}
              </span>
            </div>
            {result.components_detected.length === 0 ? (
              <p className="text-sm text-muted-foreground">No components could be identified.</p>
            ) : (
              <ul className="space-y-2">
                {result.components_detected.map((comp, i) => (
                  <li key={i} className="flex items-start gap-2.5 text-sm">
                    <span className="mt-1.5 w-1.5 h-1.5 rounded-full bg-primary/60 shrink-0" />
                    <span className="text-muted-foreground leading-snug">{comp}</span>
                  </li>
                ))}
              </ul>
            )}
          </div>

          {/* Issues */}
          <div
            className={`rounded-xl border p-5 transition-all duration-200
              ${result.issues.length > 0
                ? "border-destructive/25 bg-destructive/5 hover:border-destructive/40 hover:bg-destructive/8 hover:shadow-[0_0_20px_rgba(239,68,68,0.07)]"
                : "border-border/40 bg-muted/20"
              }`}
          >
            <div className="flex items-center gap-2.5 mb-4">
              <AlertTriangle className={`w-4 h-4 shrink-0 ${result.issues.length > 0 ? "text-destructive" : "text-muted-foreground"}`} />
              <h2 className="text-sm font-semibold text-foreground uppercase tracking-wider">
                Issues Detected
              </h2>
              <span className={`ml-auto text-xs font-mono px-2 py-0.5 rounded-full
                ${result.issues.length > 0
                  ? "text-destructive/80 bg-destructive/10"
                  : "text-muted-foreground bg-muted/40"
                }`}>
                {result.issues.length}
              </span>
            </div>
            {result.issues.length === 0 ? (
              <p className="text-sm text-primary font-mono">✓ No issues detected</p>
            ) : (
              <ul className="space-y-3">
                {result.issues.map((issue, i) => (
                  <li key={i} className="flex items-start gap-2.5 text-sm">
                    <span className="mt-0.5 shrink-0 text-xs font-mono text-destructive/60 w-5">
                      {String(i + 1).padStart(2, "0")}
                    </span>
                    <span className="text-muted-foreground leading-snug">{issue}</span>
                  </li>
                ))}
              </ul>
            )}
          </div>

          {/* Observations */}
          <div
            className="rounded-xl border border-cyan-500/20 bg-cyan-500/5 p-5
              hover:border-cyan-500/35 hover:bg-cyan-500/8 transition-all duration-200
              hover:shadow-[0_0_20px_rgba(13,207,207,0.07)]"
          >
            <div className="flex items-center gap-2.5 mb-4">
              <Eye className="w-4 h-4 text-cyan-400 shrink-0" />
              <h2 className="text-sm font-semibold text-foreground uppercase tracking-wider">
                Observations
              </h2>
              <span className="ml-auto text-xs font-mono text-cyan-400/60 bg-cyan-500/10 px-2 py-0.5 rounded-full">
                {result.observations.length}
              </span>
            </div>
            {result.observations.length === 0 ? (
              <p className="text-sm text-muted-foreground">No observations available.</p>
            ) : (
              <ul className="space-y-2">
                {result.observations.map((obs, i) => (
                  <li key={i} className="flex items-start gap-2.5 text-sm">
                    <span className="mt-1.5 w-1.5 h-1.5 rounded-full bg-cyan-400/60 shrink-0" />
                    <span className="text-muted-foreground leading-snug">{obs}</span>
                  </li>
                ))}
              </ul>
            )}
          </div>
        </div>
      )}
    </Layout>
  );
}
