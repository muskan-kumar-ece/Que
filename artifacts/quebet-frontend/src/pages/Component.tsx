import { useState } from "react";
import Layout from "@/components/Layout";
import EmptyState from "@/components/EmptyState";
import { Cpu, Zap, Shuffle, Package, AlertTriangle, Search, Database, Bot } from "lucide-react";

const BASE = import.meta.env.BASE_URL;

interface ComponentData {
  name?: string;
  type?: string;
  description?: string;
  function?: string;
  specs?: string[];
  alternatives?: string[];
  use_cases?: string[];
  common_issues?: string[];
  availability?: Record<string, string>;
}

interface ComponentResult {
  source: "database" | "ai";
  data: ComponentData;
}

export default function Component() {
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<ComponentResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function analyze(componentName: string) {
    if (!componentName.trim()) return;
    setLoading(true);
    setResult(null);
    setError(null);

    try {
      const res = await fetch(`${BASE}api/quebet/component`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ component: componentName.trim() }),
      });
      const json = await res.json();
      if (!json.success) throw new Error(json.error || "Unknown error");
      setResult(json.data as ComponentResult);
    } catch (e: any) {
      setError(e.message ?? "Failed to fetch component info");
    } finally {
      setLoading(false);
    }
  }

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    analyze(input);
  }

  function trySample() {
    setInput("LM7805");
    analyze("LM7805");
  }

  const data = result?.data;
  const source = result?.source;

  return (
    <Layout>
      {/* ── Header ── */}
      <div className="mb-8">
        <div className="flex items-center gap-3 mb-3">
          <div className="w-9 h-9 rounded-xl bg-primary/10 border border-primary/25 flex items-center justify-center">
            <Cpu className="w-4.5 h-4.5 text-primary" />
          </div>
          <div>
            <h1 className="text-2xl font-bold text-foreground tracking-tight">Component Helper</h1>
            <p className="text-sm text-muted-foreground font-mono">
              specs · alternatives · India availability
            </p>
          </div>
        </div>
        <p className="text-sm text-muted-foreground max-w-2xl">
          Enter any component name — voltage regulators, op-amps, microcontrollers, transistors, and more.
          Common parts are served instantly from our database; everything else is looked up via AI.
        </p>
      </div>

      {/* ── Input form ── */}
      <form onSubmit={handleSubmit} className="mb-8">
        <div className="flex gap-3">
          <div className="relative flex-1">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground pointer-events-none" />
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="e.g. LM7805, NE555, BC547, ESP32…"
              className="w-full pl-10 pr-4 py-2.5 bg-muted/40 border border-border rounded-lg text-sm
                font-mono text-foreground placeholder:text-muted-foreground/50
                focus:outline-none focus:border-primary/50 focus:bg-muted/60 transition-all"
            />
          </div>
          <button
            type="submit"
            disabled={!input.trim() || loading}
            className="px-5 py-2.5 bg-primary text-background rounded-lg text-sm font-semibold
              hover:bg-primary/90 disabled:opacity-40 disabled:cursor-not-allowed transition-all
              hover:shadow-[0_0_16px_rgba(15,184,102,0.3)]"
          >
            {loading ? "Analyzing…" : "Analyze"}
          </button>
          <button
            type="button"
            onClick={trySample}
            disabled={loading}
            className="px-4 py-2.5 border border-border/60 rounded-lg text-sm text-muted-foreground
              hover:border-primary/40 hover:text-primary hover:bg-primary/5 transition-all disabled:opacity-40"
          >
            Try Sample
          </button>
        </div>
      </form>

      {/* ── Loading ── */}
      {loading && (
        <div className="flex flex-col items-center justify-center py-20 gap-4">
          <div className="flex gap-1.5">
            {[0, 1, 2].map((i) => (
              <span
                key={i}
                className="w-2 h-2 rounded-full bg-primary animate-bounce"
                style={{ animationDelay: `${i * 0.15}s` }}
              />
            ))}
          </div>
          <p className="text-sm text-muted-foreground font-mono">Looking up component…</p>
        </div>
      )}

      {/* ── Error ── */}
      {error && !loading && (
        <div className="p-4 rounded-lg border border-destructive/30 bg-destructive/5 text-sm text-destructive font-mono">
          {error}
        </div>
      )}

      {/* ── Empty state ── */}
      {!loading && !result && !error && (
        <EmptyState
          icon={Cpu}
          iconColor="text-primary/40"
          title="No component selected"
          description="Enter a component name above, or click Try Sample to look up the LM7805 voltage regulator."
        />
      )}

      {/* ── Results ── */}
      {!loading && data && (
        <div className="space-y-5">

          {/* Component Info */}
          <div
            className="rounded-xl border border-primary/20 bg-primary/5 p-5
              hover:border-primary/35 hover:bg-primary/8 transition-all duration-200
              hover:shadow-[0_0_20px_rgba(15,184,102,0.07)]"
          >
            <div className="flex items-start justify-between gap-4 mb-3">
              <div className="flex items-center gap-2.5">
                <Search className="w-4 h-4 text-primary shrink-0" />
                <h2 className="text-sm font-semibold text-foreground uppercase tracking-wider">
                  Component Info
                </h2>
              </div>
              {/* Source badge */}
              {source === "database" ? (
                <span className="flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold
                  bg-primary/15 text-primary border border-primary/25 shrink-0">
                  <Database className="w-3 h-3" />
                  Database
                </span>
              ) : (
                <span className="flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold
                  bg-blue-500/15 text-blue-400 border border-blue-500/25 shrink-0">
                  <Bot className="w-3 h-3" />
                  AI
                </span>
              )}
            </div>
            <p className="text-xl font-bold text-foreground mb-1">
              {data.name ?? input}
            </p>
            {data.type && (
              <p className="text-xs font-mono text-primary mb-3">{data.type}</p>
            )}
            <p className="text-sm text-muted-foreground leading-relaxed">
              {data.description ?? data.function}
            </p>
          </div>

          {/* Two-column grid: Specs + Alternatives */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-5">

            {/* Specs */}
            {data.specs && data.specs.length > 0 && (
              <div
                className="rounded-xl border border-cyan-500/20 bg-cyan-500/5 p-5
                  hover:border-cyan-500/35 hover:bg-cyan-500/8 transition-all duration-200
                  hover:shadow-[0_0_20px_rgba(13,207,207,0.07)]"
              >
                <div className="flex items-center gap-2.5 mb-4">
                  <Zap className="w-4 h-4 text-cyan-400" />
                  <h2 className="text-sm font-semibold text-foreground uppercase tracking-wider">Specs</h2>
                </div>
                <ul className="space-y-2">
                  {data.specs.map((spec, i) => (
                    <li key={i} className="flex items-start gap-2 text-sm">
                      <span className="mt-1.5 w-1.5 h-1.5 rounded-full bg-cyan-400/60 shrink-0" />
                      <span className="font-mono text-muted-foreground leading-snug">{spec}</span>
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {/* Alternatives */}
            {data.alternatives && data.alternatives.length > 0 && (
              <div
                className="rounded-xl border border-violet-500/20 bg-violet-500/5 p-5
                  hover:border-violet-500/35 hover:bg-violet-500/8 transition-all duration-200
                  hover:shadow-[0_0_20px_rgba(139,92,246,0.07)]"
              >
                <div className="flex items-center gap-2.5 mb-4">
                  <Shuffle className="w-4 h-4 text-violet-400" />
                  <h2 className="text-sm font-semibold text-foreground uppercase tracking-wider">Alternatives</h2>
                </div>
                <ul className="space-y-2">
                  {data.alternatives.map((alt, i) => (
                    <li key={i} className="flex items-start gap-2 text-sm">
                      <span className="mt-1.5 w-1.5 h-1.5 rounded-full bg-violet-400/60 shrink-0" />
                      <span className="font-mono text-muted-foreground leading-snug">{alt}</span>
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>

          {/* Availability (India) — only for DB entries which have this key */}
          {data.availability && Object.keys(data.availability).length > 0 && (
            <div
              className="rounded-xl border border-amber-500/20 bg-amber-500/5 p-5
                hover:border-amber-500/35 hover:bg-amber-500/8 transition-all duration-200
                hover:shadow-[0_0_20px_rgba(245,158,11,0.07)]"
            >
              <div className="flex items-center gap-2.5 mb-4">
                <Package className="w-4 h-4 text-amber-400" />
                <h2 className="text-sm font-semibold text-foreground uppercase tracking-wider">
                  Availability — India
                </h2>
              </div>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                {Object.entries(data.availability).map(([store, info]) => (
                  <div key={store} className="flex flex-col gap-0.5">
                    <span className="text-xs font-semibold text-amber-400/80 capitalize">{store}</span>
                    <span className="text-xs font-mono text-muted-foreground leading-snug">{info}</span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Use cases (AI results only, DB results don't have this) */}
          {data.use_cases && data.use_cases.length > 0 && (
            <div
              className="rounded-xl border border-emerald-500/20 bg-emerald-500/5 p-5
                hover:border-emerald-500/35 hover:bg-emerald-500/8 transition-all duration-200"
            >
              <div className="flex items-center gap-2.5 mb-4">
                <Cpu className="w-4 h-4 text-emerald-400" />
                <h2 className="text-sm font-semibold text-foreground uppercase tracking-wider">Use Cases</h2>
              </div>
              <ul className="space-y-2">
                {data.use_cases.map((uc, i) => (
                  <li key={i} className="flex items-start gap-2 text-sm">
                    <span className="mt-1.5 w-1.5 h-1.5 rounded-full bg-emerald-400/60 shrink-0" />
                    <span className="text-muted-foreground leading-snug">{uc}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* Common Issues */}
          {data.common_issues && data.common_issues.length > 0 && (
            <div
              className="rounded-xl border border-destructive/20 bg-destructive/5 p-5
                hover:border-destructive/35 hover:bg-destructive/8 transition-all duration-200
                hover:shadow-[0_0_20px_rgba(239,68,68,0.07)]"
            >
              <div className="flex items-center gap-2.5 mb-4">
                <AlertTriangle className="w-4 h-4 text-destructive" />
                <h2 className="text-sm font-semibold text-foreground uppercase tracking-wider">Common Issues</h2>
              </div>
              <ul className="space-y-3">
                {data.common_issues.map((issue, i) => (
                  <li key={i} className="flex items-start gap-2.5 text-sm">
                    <span className="mt-0.5 shrink-0 text-xs font-mono text-destructive/60 w-5">
                      {String(i + 1).padStart(2, "0")}
                    </span>
                    <span className="text-muted-foreground leading-snug">{issue}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </Layout>
  );
}
