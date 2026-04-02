import { useState } from "react";
import Layout from "@/components/Layout";
import FormField from "@/components/FormField";
import ProgressiveLoader from "@/components/ProgressiveLoader";
import ErrorBox from "@/components/ErrorBox";
import EmptyState from "@/components/EmptyState";
import { Bug, Clock, Wrench, ChevronRight, CheckCircle, XCircle, Zap, FlaskConical } from "lucide-react";

interface Step {
  step_number: number;
  action: string;
  tool: string;
  test_point: string;
  expected: string;
  if_fail: string;
}
interface DebugResult {
  title: string;
  estimated_time: string;
  tools_needed: string[];
  steps: Step[];
  summary: string;
}

const LOADING_MESSAGES = [
  "Reviewing problem description...",
  "Identifying safe first-checks...",
  "Planning measurement sequence...",
  "Adding test points and tools...",
  "Ordering steps from safe to invasive...",
  "Writing pass/fail criteria...",
  "Finalizing debug guide...",
];

const SAMPLE = {
  problem: "L298N motor driver overheats within 30 seconds",
  issues: "No heatsink attached, motor stall current may exceed driver rating, no current sensing, possible short on motor terminals",
};

export default function Debug() {
  const [problem, setProblem] = useState("");
  const [issues, setIssues] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<DebugResult | null>(null);

  function loadSample() {
    setProblem(SAMPLE.problem);
    setIssues(SAMPLE.issues);
    setResult(null);
    setError(null);
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setResult(null);
    setLoading(true);
    try {
      const res = await fetch("/api/quebet/debug-guide", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ problem, issues }),
      });
      const json = await res.json();
      if (!json.success) throw new Error(json.error || "Unknown error");
      setResult(json.data);
    } catch (err: any) {
      setError(err.message ?? "Failed to reach the AI backend");
    } finally {
      setLoading(false);
    }
  }

  const canSubmit = !loading && problem.trim() && issues.trim();

  return (
    <Layout>
      <div className="max-w-2xl mx-auto">
        {/* Header */}
        <div className="flex items-center gap-3 mb-8">
          <div className="p-2.5 rounded-xl bg-emerald-500/10 border border-emerald-500/20">
            <Bug className="w-5 h-5 text-emerald-400" />
          </div>
          <div>
            <h1 className="text-xl font-bold text-foreground">Debug Guide</h1>
            <p className="text-sm text-muted-foreground">Generate a step-by-step bench debugging plan</p>
          </div>
        </div>

        {/* Form */}
        <form onSubmit={handleSubmit} className="bg-card border border-border rounded-2xl p-6 flex flex-col gap-4 mb-6">
          <div className="flex items-center justify-between">
            <p className="text-xs text-muted-foreground">Fill in the fields below or try a sample</p>
            <button type="button" onClick={loadSample}
              className="flex items-center gap-1.5 text-xs text-emerald-400 hover:text-emerald-300 transition-colors font-medium">
              <FlaskConical className="w-3.5 h-3.5" /> Try Sample
            </button>
          </div>
          <FormField id="problem" label="Problem" required value={problem} onChange={setProblem}
            placeholder="e.g. Motor driver gets hot and shuts down after 30 seconds" />
          <FormField id="issues" label="Known or Suspected Issues" required multiline value={issues} onChange={setIssues}
            placeholder="e.g. Overcurrent, insufficient heatsink, PWM frequency too high, no flyback diode on motor" />
          <button type="submit" disabled={!canSubmit}
            className="flex items-center justify-center gap-2 w-full py-3 rounded-xl bg-emerald-600 text-white
              font-bold text-sm hover:bg-emerald-500 disabled:opacity-40 disabled:cursor-not-allowed
              transition-all duration-200 hover:shadow-[0_0_20px_rgba(16,185,129,0.3)] hover:-translate-y-0.5">
            {loading ? "Generating…" : <><Zap className="w-4 h-4" /> Generate Debug Guide <ChevronRight className="w-4 h-4" /></>}
          </button>
        </form>

        <ProgressiveLoader messages={LOADING_MESSAGES} isLoading={loading} label="Generating Debug Guide" />

        {error && <ErrorBox message={error} />}

        {/* Empty state */}
        {!loading && !result && !error && (
          <EmptyState
            icon={Bug}
            title="Generate your debug guide"
            description="Describe the problem and suspected issues to get a step-by-step bench debugging plan."
            iconColor="text-emerald-400/30"
          />
        )}

        {/* Results */}
        {result && (
          <div className="flex flex-col gap-5">

            {/* Meta card */}
            <section className="stagger-section p-5 rounded-2xl bg-card border border-border flex flex-wrap gap-5">
              <div>
                <p className="text-[10px] font-mono text-muted-foreground uppercase tracking-widest mb-1">Guide</p>
                <p className="font-bold text-foreground text-sm">{result.title}</p>
              </div>
              <div>
                <p className="text-[10px] font-mono text-muted-foreground uppercase tracking-widest mb-1">Est. Time</p>
                <div className="flex items-center gap-1.5 text-sm text-foreground">
                  <Clock className="w-3.5 h-3.5 text-muted-foreground" />
                  {result.estimated_time}
                </div>
              </div>
              {result.tools_needed?.length > 0 && (
                <div>
                  <p className="text-[10px] font-mono text-muted-foreground uppercase tracking-widest mb-1">Tools</p>
                  <div className="flex flex-wrap gap-1.5">
                    {result.tools_needed.map((tool, i) => (
                      <span key={i} className="inline-flex items-center gap-1 text-xs px-2 py-0.5 rounded-full
                        bg-muted border border-border text-muted-foreground">
                        <Wrench className="w-2.5 h-2.5" /> {tool}
                      </span>
                    ))}
                  </div>
                </div>
              )}
            </section>

            {/* Summary */}
            <p className="stagger-section text-sm text-muted-foreground italic leading-relaxed px-1">
              {result.summary}
            </p>

            {/* Steps */}
            <section className="stagger-section">
              <h2 className="flex items-center gap-2 text-xs font-semibold text-emerald-400 mb-3 uppercase tracking-widest">
                <Bug className="w-3.5 h-3.5" /> Debug Steps ({result.steps.length})
              </h2>
              <div className="flex flex-col gap-3">
                {result.steps.map((step, i) => (
                  <div key={i}
                    className="rounded-2xl border border-border bg-card overflow-hidden glow-card-hover
                      hover:border-emerald-500/20 hover:shadow-[0_4px_20px_rgba(16,185,129,0.06)]
                      stagger-item"
                    style={{ animationDelay: `${i * 60}ms` }}
                  >
                    {/* Step header */}
                    <div className="flex items-center gap-3 px-4 py-3 bg-muted/20 border-b border-border">
                      <span className="w-6 h-6 rounded-full bg-emerald-500/15 border border-emerald-500/25
                        text-emerald-400 text-xs font-bold flex items-center justify-center flex-shrink-0">
                        {step.step_number}
                      </span>
                      <p className="font-semibold text-foreground text-sm">{step.action}</p>
                    </div>

                    {/* Step details */}
                    <div className="p-4 grid sm:grid-cols-2 gap-3 text-sm">
                      <div>
                        <p className="text-[10px] font-mono text-muted-foreground mb-0.5 uppercase tracking-wide">Tool</p>
                        <p className="text-foreground text-sm">{step.tool}</p>
                      </div>
                      <div>
                        <p className="text-[10px] font-mono text-muted-foreground mb-0.5 uppercase tracking-wide">Test Point</p>
                        <p className="text-foreground font-mono text-xs">{step.test_point}</p>
                      </div>
                      <div className="flex gap-2">
                        <CheckCircle className="w-3.5 h-3.5 text-emerald-400 flex-shrink-0 mt-0.5" />
                        <div>
                          <p className="text-[10px] font-mono text-muted-foreground mb-0.5 uppercase tracking-wide">Pass</p>
                          <p className="text-emerald-400 text-xs leading-relaxed">{step.expected}</p>
                        </div>
                      </div>
                      <div className="flex gap-2">
                        <XCircle className="w-3.5 h-3.5 text-red-400 flex-shrink-0 mt-0.5" />
                        <div>
                          <p className="text-[10px] font-mono text-muted-foreground mb-0.5 uppercase tracking-wide">If Fail</p>
                          <p className="text-red-400 text-xs leading-relaxed">{step.if_fail}</p>
                        </div>
                      </div>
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
