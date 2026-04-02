import { useState } from "react";
import Layout from "@/components/Layout";
import FormField from "@/components/FormField";
import ProgressiveLoader from "@/components/ProgressiveLoader";
import ErrorBox from "@/components/ErrorBox";
import EmptyState from "@/components/EmptyState";
import RiskGauge from "@/components/RiskGauge";
import { AlertTriangle, Wrench, ChevronRight, Zap, FlaskConical } from "lucide-react";

interface Risk {
  title: string;
  severity: "critical" | "high" | "medium" | "low";
  description: string;
  affected_components: string;
}
interface Fix {
  risk_title: string;
  fix: string;
}
interface AnalyzeResult {
  score: number;
  risks: Risk[];
  fixes: Fix[];
  rule_risks_added?: number;
}

const LOADING_MESSAGES = [
  "Scanning for thermal risks...",
  "Checking component voltage ratings...",
  "Analyzing short-circuit paths...",
  "Evaluating ESD protection...",
  "Assessing power dissipation...",
  "Checking protection circuits...",
  "Generating risk report...",
];

const severityStyle: Record<string, string> = {
  critical: "bg-red-600/15 text-red-300 border-red-600/30",
  high:     "bg-red-500/12 text-red-400 border-red-500/25",
  medium:   "bg-amber-500/12 text-amber-400 border-amber-500/25",
  low:      "bg-muted text-muted-foreground border-border",
};

const severityDot: Record<string, string> = {
  critical: "bg-red-400",
  high:     "bg-red-400",
  medium:   "bg-amber-400",
  low:      "bg-muted-foreground",
};

const SAMPLE = {
  components: "LiPo 3.7V, MOSFET IRF540N, 12V DC motor, Arduino Uno",
  description: "MOSFET gate driven directly from Arduino GPIO pin. Motor connected without flyback diode. No heatsink on MOSFET.",
};

export default function Risk() {
  const [components, setComponents] = useState("");
  const [description, setDescription] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<AnalyzeResult | null>(null);
  const [quickRisks, setQuickRisks] = useState<Risk[]>([]);
  const [quickDone, setQuickDone] = useState(false);

  function loadSample() {
    setComponents(SAMPLE.components);
    setDescription(SAMPLE.description);
    setResult(null);
    setError(null);
    setQuickRisks([]);
    setQuickDone(false);
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setResult(null);
    setQuickRisks([]);
    setQuickDone(false);
    setLoading(true);

    const body = JSON.stringify({ components, description });
    const headers = { "Content-Type": "application/json" };

    const quickPromise = fetch("/api/quebet/quick-risk", { method: "POST", headers, body })
      .then((r) => r.json())
      .then((json) => {
        if (json.success && Array.isArray(json.data?.risks)) setQuickRisks(json.data.risks);
        setQuickDone(true);
      })
      .catch(() => setQuickDone(true));

    const fullPromise = fetch("/api/quebet/analyze", { method: "POST", headers, body })
      .then((r) => r.json())
      .then((json) => {
        if (!json.success) throw new Error(json.error || "Unknown error");
        setResult(json.data);
      })
      .catch((err: any) => setError(err.message ?? "Failed to reach the AI backend"))
      .finally(() => setLoading(false));

    await Promise.allSettled([quickPromise, fullPromise]);
  }

  const canSubmit = !loading && components.trim() && description.trim();

  return (
    <Layout>
      <div className="max-w-2xl mx-auto">
        {/* Header */}
        <div className="flex items-center gap-3 mb-8">
          <div className="p-2.5 rounded-xl bg-amber-500/10 border border-amber-500/20">
            <AlertTriangle className="w-5 h-5 text-amber-400" />
          </div>
          <div>
            <h1 className="text-xl font-bold text-foreground">Risk Analyzer</h1>
            <p className="text-sm text-muted-foreground">Score your circuit design for safety and reliability risks</p>
          </div>
        </div>

        {/* Form */}
        <form onSubmit={handleSubmit} className="bg-card border border-border rounded-2xl p-6 flex flex-col gap-4 mb-6">
          <div className="flex items-center justify-between">
            <p className="text-xs text-muted-foreground">Fill in the fields below or try a sample</p>
            <button type="button" onClick={loadSample}
              className="flex items-center gap-1.5 text-xs text-amber-400 hover:text-amber-300 transition-colors font-medium">
              <FlaskConical className="w-3.5 h-3.5" /> Try Sample
            </button>
          </div>
          <FormField id="components" label="Components" required value={components} onChange={setComponents}
            placeholder="e.g. LiPo 3.7V, MOSFET IRF540N, 10kΩ gate resistor, no protection diode" />
          <FormField id="description" label="Circuit Description" required multiline value={description} onChange={setDescription}
            placeholder="e.g. MOSFET switching a 12V 5A DC motor load directly from GPIO, no flyback diode" />
          <button type="submit" disabled={!canSubmit}
            className="flex items-center justify-center gap-2 w-full py-3 rounded-xl bg-amber-500 text-black
              font-bold text-sm hover:bg-amber-400 disabled:opacity-40 disabled:cursor-not-allowed
              transition-all duration-200 hover:shadow-[0_0_20px_rgba(245,158,11,0.3)] hover:-translate-y-0.5">
            {loading ? "Analyzing…" : <><Zap className="w-4 h-4" /> Analyze Risk <ChevronRight className="w-4 h-4" /></>}
          </button>
        </form>

        {/* Progressive loader */}
        <ProgressiveLoader
          messages={LOADING_MESSAGES}
          isLoading={loading}
          label="Deep AI Risk Analysis"
          quickContent={
            quickDone && quickRisks.length > 0 ? (
              <div className="animate-fade-in">
                <h2 className="flex items-center gap-2 text-xs font-semibold text-amber-400 mb-2 uppercase tracking-widest">
                  <Zap className="w-3.5 h-3.5" /> Quick Flags (instant)
                </h2>
                <div className="flex flex-col gap-2">
                  {quickRisks.map((risk, i) => (
                    <div key={i} className={`px-4 py-3 rounded-xl flex gap-3 text-sm border glow-card-hover ${severityStyle[risk.severity] ?? severityStyle.low}`}>
                      <AlertTriangle className="w-4 h-4 flex-shrink-0 mt-0.5" />
                      <div>
                        <p className="font-medium">{risk.title.replace(/^\[Rule\]\s*/i, "")}</p>
                        <p className="text-xs opacity-75 mt-0.5">{risk.description.slice(0, 120)}{risk.description.length > 120 ? "…" : ""}</p>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            ) : null
          }
        />

        {error && <ErrorBox message={error} />}

        {/* Empty state */}
        {!loading && !result && !error && (
          <EmptyState
            icon={AlertTriangle}
            title="Analyze your circuit for risks"
            description="Enter your components and circuit description to get a 0–100 risk score with specific fixes."
            iconColor="text-amber-400/30"
          />
        )}

        {/* Results */}
        {result && (
          <div className="flex flex-col gap-5">

            {/* Score gauge */}
            <div className="stagger-section">
              <RiskGauge
                score={result.score}
                riskCount={result.risks.length}
                ruleCount={result.rule_risks_added}
              />
            </div>

            {/* Risks */}
            <section className="stagger-section">
              <h2 className="flex items-center gap-2 text-xs font-semibold text-amber-400 mb-3 uppercase tracking-widest">
                <AlertTriangle className="w-3.5 h-3.5" /> Risks ({result.risks.length})
              </h2>
              <div className="flex flex-col gap-3">
                {result.risks.map((risk, i) => (
                  <div key={i}
                    className="p-4 rounded-2xl bg-amber-500/4 border border-amber-500/12 glow-card-hover
                      hover:border-amber-500/25 hover:shadow-[0_4px_20px_rgba(245,158,11,0.07)]
                      stagger-item"
                    style={{ animationDelay: `${i * 70}ms` }}
                  >
                    <div className="flex items-start justify-between gap-3 mb-2">
                      <div className="flex items-center gap-2">
                        <span className={`w-2 h-2 rounded-full flex-shrink-0 ${severityDot[risk.severity] ?? "bg-muted-foreground"}`} />
                        <h3 className="font-semibold text-foreground text-sm">{risk.title.replace(/^\[Rule\]\s*/i, "")}</h3>
                      </div>
                      <span className={`text-xs px-2 py-0.5 rounded-full border font-mono flex-shrink-0 capitalize ${severityStyle[risk.severity] ?? severityStyle.low}`}>
                        {risk.severity}
                      </span>
                    </div>
                    <p className="text-sm text-muted-foreground mb-2 leading-relaxed pl-4">{risk.description}</p>
                    <p className="text-xs font-mono text-amber-500/60 pl-4">Affects: {risk.affected_components}</p>
                  </div>
                ))}
              </div>
            </section>

            {/* Fixes */}
            <section className="stagger-section">
              <h2 className="flex items-center gap-2 text-xs font-semibold text-emerald-400 mb-3 uppercase tracking-widest">
                <Wrench className="w-3.5 h-3.5" /> Fixes ({result.fixes.length})
              </h2>
              <div className="flex flex-col gap-2">
                {result.fixes.map((fix, i) => (
                  <div key={i}
                    className="p-4 rounded-xl bg-emerald-500/5 border border-emerald-500/15 flex gap-3 glow-card-hover
                      hover:border-emerald-500/30 hover:shadow-[0_4px_16px_rgba(16,185,129,0.07)]
                      stagger-item"
                    style={{ animationDelay: `${i * 60}ms` }}
                  >
                    <div className="flex-shrink-0 w-5 h-5 rounded-full bg-emerald-500/20 text-emerald-400 text-xs
                      flex items-center justify-center mt-0.5 font-bold">✓</div>
                    <div>
                      <p className="text-xs font-mono text-emerald-500/60 mb-1">{fix.risk_title}</p>
                      <p className="text-sm text-foreground">{fix.fix}</p>
                    </div>
                  </div>
                ))}
              </div>
            </section>
          </div>
        )}
      </div>
    </Layout>
  );
}
