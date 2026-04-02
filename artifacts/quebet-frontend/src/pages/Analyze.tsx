import { useState } from "react";
import Layout from "@/components/Layout";
import FormField from "@/components/FormField";
import ProgressiveLoader from "@/components/ProgressiveLoader";
import ErrorBox from "@/components/ErrorBox";
import EmptyState from "@/components/EmptyState";
import { AlertCircle, CheckSquare, BarChart3, ChevronRight, Cpu, Zap, FlaskConical, TrendingUp } from "lucide-react";

interface Issue {
  title: string;
  explanation: string;
  likelihood: "high" | "medium" | "low";
}
interface Check {
  step: string;
  expected_result: string;
}
interface DiagnoseResult {
  issues: Issue[];
  checks: Check[];
  confidence: string;
  rule_checks_added?: number;
}

const LOADING_MESSAGES = [
  "Analyzing circuit topology...",
  "Checking component interactions...",
  "Detecting possible failure modes...",
  "Ranking issues by likelihood...",
  "Generating expert recommendations...",
  "Cross-referencing component datasheets...",
  "Finalizing diagnosis report...",
];

const likelihoodStyle: Record<string, string> = {
  high:   "bg-red-500/15 text-red-400 border-red-500/30",
  medium: "bg-amber-500/15 text-amber-400 border-amber-500/30",
  low:    "bg-muted text-muted-foreground border-border",
};

const likelihoodDot: Record<string, string> = {
  high:   "bg-red-400",
  medium: "bg-amber-400",
  low:    "bg-muted-foreground",
};

const SAMPLE = {
  problem: "LED doesn't light up",
  components: "Red LED, 220Ω resistor, Arduino Uno 5V",
  description: "LED in series with 220Ω resistor from D13 pin to GND. Sketch uses digitalWrite(13, HIGH) to turn on.",
};

export default function Analyze() {
  const [problem, setProblem] = useState("");
  const [components, setComponents] = useState("");
  const [description, setDescription] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<DiagnoseResult | null>(null);
  const [quickChecks, setQuickChecks] = useState<Check[]>([]);
  const [quickDone, setQuickDone] = useState(false);

  function loadSample() {
    setProblem(SAMPLE.problem);
    setComponents(SAMPLE.components);
    setDescription(SAMPLE.description);
    setResult(null);
    setError(null);
    setQuickChecks([]);
    setQuickDone(false);
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setResult(null);
    setQuickChecks([]);
    setQuickDone(false);
    setLoading(true);

    const body = JSON.stringify({ problem, components, description });
    const headers = { "Content-Type": "application/json" };

    const quickPromise = fetch("/api/quebet/quick-check", { method: "POST", headers, body })
      .then((r) => r.json())
      .then((json) => {
        if (json.success && Array.isArray(json.data?.checks)) setQuickChecks(json.data.checks);
        setQuickDone(true);
      })
      .catch(() => setQuickDone(true));

    const fullPromise = fetch("/api/quebet/diagnose", { method: "POST", headers, body })
      .then((r) => r.json())
      .then((json) => {
        if (!json.success) throw new Error(json.error || "Unknown error");
        setResult(json.data);
      })
      .catch((err: any) => setError(err.message ?? "Failed to reach the AI backend"))
      .finally(() => setLoading(false));

    await Promise.allSettled([quickPromise, fullPromise]);
  }

  const canSubmit = !loading && problem.trim() && components.trim() && description.trim();

  return (
    <Layout>
      <div className="max-w-2xl mx-auto">
        {/* Header */}
        <div className="flex items-center gap-3 mb-8">
          <div className="p-2.5 rounded-xl bg-red-500/10 border border-red-500/20">
            <Cpu className="w-5 h-5 text-red-400" />
          </div>
          <div>
            <h1 className="text-xl font-bold text-foreground">Circuit Diagnosis</h1>
            <p className="text-sm text-muted-foreground">Describe your circuit and get a ranked failure analysis</p>
          </div>
        </div>

        {/* Form */}
        <form onSubmit={handleSubmit} className="bg-card border border-border rounded-2xl p-6 flex flex-col gap-4 mb-6">
          <div className="flex items-center justify-between">
            <p className="text-xs text-muted-foreground">Fill in the fields below or try a sample</p>
            <button type="button" onClick={loadSample}
              className="flex items-center gap-1.5 text-xs text-primary hover:text-primary/80 transition-colors font-medium">
              <FlaskConical className="w-3.5 h-3.5" /> Try Sample
            </button>
          </div>
          <FormField id="problem" label="Problem" required value={problem} onChange={setProblem}
            placeholder="e.g. LED doesn't light up even though power is applied" />
          <FormField id="components" label="Components" required value={components} onChange={setComponents}
            placeholder="e.g. LED (red), 220Ω resistor, Arduino Uno, 5V supply" />
          <FormField id="description" label="Circuit Description" required multiline value={description} onChange={setDescription}
            placeholder="e.g. LED in series with 220Ω resistor from D13 to GND. Sketch blinks pin 13 at 1 Hz." />
          <button type="submit" disabled={!canSubmit}
            className="flex items-center justify-center gap-2 w-full py-3 rounded-xl bg-primary text-primary-foreground
              font-bold text-sm hover:bg-primary/90 disabled:opacity-40 disabled:cursor-not-allowed
              transition-all duration-200 hover:shadow-[0_0_20px_rgba(50,200,120,0.3)] hover:-translate-y-0.5">
            {loading ? "Analyzing…" : <><Zap className="w-4 h-4" /> Analyze Circuit <ChevronRight className="w-4 h-4" /></>}
          </button>
        </form>

        {/* Progressive loader with instant quick checks */}
        <ProgressiveLoader
          messages={LOADING_MESSAGES}
          isLoading={loading}
          label="Deep AI Analysis"
          quickContent={
            quickDone && quickChecks.length > 0 ? (
              <div className="animate-fade-in">
                <h2 className="flex items-center gap-2 text-xs font-semibold text-primary mb-2 uppercase tracking-widest">
                  <Zap className="w-3.5 h-3.5" /> Quick Checks (instant)
                </h2>
                <div className="flex flex-col gap-2">
                  {quickChecks.map((check, i) => (
                    <div key={i} className="px-4 py-3 rounded-xl bg-primary/6 border border-primary/15 flex gap-3 text-sm glow-card-hover">
                      <CheckSquare className="w-4 h-4 text-primary flex-shrink-0 mt-0.5" />
                      <span className="text-foreground/80">{check.step.replace(/^\[Rule\]\s*/i, "")}</span>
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
            icon={Cpu}
            title="Start by analyzing your circuit"
            description="Fill in the problem, components, and circuit description above, then click Analyze Circuit."
            iconColor="text-red-400/30"
          />
        )}

        {/* Results */}
        {result && (
          <div className="flex flex-col gap-5">

            {/* Issues */}
            <section className="stagger-section">
              <h2 className="flex items-center gap-2 text-xs font-semibold text-red-400 mb-3 uppercase tracking-widest">
                <AlertCircle className="w-3.5 h-3.5" /> Issues ({result.issues.length})
              </h2>
              <div className="flex flex-col gap-3">
                {result.issues.map((issue, i) => (
                  <div key={i}
                    className="p-4 rounded-2xl bg-red-500/5 border border-red-500/15 glow-card-hover
                      hover:border-red-500/30 hover:shadow-[0_4px_20px_rgba(239,68,68,0.08)]
                      stagger-item"
                    style={{ animationDelay: `${i * 70}ms` }}
                  >
                    <div className="flex items-start justify-between gap-3 mb-2">
                      <div className="flex items-center gap-2">
                        <span className={`w-2 h-2 rounded-full flex-shrink-0 ${likelihoodDot[issue.likelihood] ?? "bg-muted-foreground"}`} />
                        <h3 className="font-semibold text-foreground text-sm">{issue.title}</h3>
                      </div>
                      <span className={`text-xs px-2 py-0.5 rounded-full border font-mono flex-shrink-0 ${likelihoodStyle[issue.likelihood] ?? likelihoodStyle.low}`}>
                        {issue.likelihood}
                      </span>
                    </div>
                    <p className="text-sm text-muted-foreground leading-relaxed pl-4">{issue.explanation}</p>
                  </div>
                ))}
              </div>
            </section>

            {/* Checks */}
            <section className="stagger-section">
              <h2 className="flex items-center gap-2 text-xs font-semibold text-primary mb-3 uppercase tracking-widest">
                <CheckSquare className="w-3.5 h-3.5" /> Checks ({result.checks.length})
                {result.rule_checks_added ? (
                  <span className="text-[10px] font-normal text-muted-foreground normal-case">· {result.rule_checks_added} rule-based</span>
                ) : null}
              </h2>
              <div className="flex flex-col gap-2">
                {result.checks.map((check, i) => (
                  <div key={i}
                    className="p-4 rounded-xl bg-card border border-border flex gap-3 glow-card-hover
                      hover:border-primary/20 stagger-item"
                    style={{ animationDelay: `${i * 50}ms` }}
                  >
                    <div className="flex-shrink-0 w-6 h-6 rounded-full bg-primary/15 border border-primary/25
                      text-primary text-xs font-bold flex items-center justify-center mt-0.5">
                      {i + 1}
                    </div>
                    <div>
                      <p className="text-sm text-foreground mb-1">{check.step.replace(/^\[Rule\]\s*/i, "")}</p>
                      <p className="text-xs text-muted-foreground font-mono">Expected: {check.expected_result}</p>
                    </div>
                  </div>
                ))}
              </div>
            </section>

            {/* Confidence */}
            <section className="stagger-section">
              <h2 className="flex items-center gap-2 text-xs font-semibold text-muted-foreground mb-2 uppercase tracking-widest">
                <TrendingUp className="w-3.5 h-3.5" /> Confidence
              </h2>
              <div className="p-4 rounded-xl bg-muted/20 border border-border text-sm text-muted-foreground italic leading-relaxed">
                {result.confidence}
              </div>
            </section>
          </div>
        )}
      </div>
    </Layout>
  );
}
