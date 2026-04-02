import { useState } from "react";
import Layout from "@/components/Layout";
import FormField from "@/components/FormField";
import Spinner from "@/components/Spinner";
import ErrorBox from "@/components/ErrorBox";
import { Bug, Clock, Wrench, ChevronRight, CheckCircle, XCircle } from "lucide-react";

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

export default function Debug() {
  const [problem, setProblem] = useState("");
  const [issues, setIssues] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<DebugResult | null>(null);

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

  return (
    <Layout>
      <div className="max-w-2xl mx-auto">
        {/* Header */}
        <div className="flex items-center gap-3 mb-8">
          <div className="p-2 rounded-lg bg-emerald-500/10 border border-emerald-500/20">
            <Bug className="w-5 h-5 text-emerald-400" />
          </div>
          <div>
            <h1 className="text-xl font-bold text-foreground">Debug Guide</h1>
            <p className="text-sm text-muted-foreground">Generate a step-by-step bench debugging plan</p>
          </div>
        </div>

        {/* Form */}
        <form onSubmit={handleSubmit} className="bg-card border border-border rounded-xl p-6 flex flex-col gap-4 mb-6">
          <FormField
            id="problem" label="Problem" required
            value={problem} onChange={setProblem}
            placeholder="e.g. Motor driver gets hot and shuts down after 30 seconds"
          />
          <FormField
            id="issues" label="Known or Suspected Issues" required multiline
            value={issues} onChange={setIssues}
            placeholder="e.g. Overcurrent, insufficient heatsink, PWM frequency too high, no flyback diode on motor"
          />
          <button
            type="submit"
            disabled={loading || !problem.trim() || !issues.trim()}
            className="flex items-center justify-center gap-2 w-full py-2.5 rounded-lg bg-emerald-600 text-white font-semibold text-sm hover:bg-emerald-500 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            {loading ? "Generating…" : <>Generate Debug Guide <ChevronRight className="w-4 h-4" /></>}
          </button>
        </form>

        {loading && <Spinner label="AI is building your debug plan…" />}
        {error && <ErrorBox message={error} />}

        {result && (
          <div className="flex flex-col gap-6 animate-fade-in">
            {/* Meta */}
            <section className="p-5 rounded-xl bg-card border border-border flex flex-wrap gap-4">
              <div>
                <p className="text-xs font-mono text-muted-foreground uppercase tracking-wider mb-1">Guide</p>
                <p className="font-semibold text-foreground text-sm">{result.title}</p>
              </div>
              <div>
                <p className="text-xs font-mono text-muted-foreground uppercase tracking-wider mb-1">Time</p>
                <div className="flex items-center gap-1 text-sm text-foreground">
                  <Clock className="w-3.5 h-3.5 text-muted-foreground" />
                  {result.estimated_time}
                </div>
              </div>
              <div>
                <p className="text-xs font-mono text-muted-foreground uppercase tracking-wider mb-1">Tools</p>
                <div className="flex flex-wrap gap-1.5">
                  {result.tools_needed?.map((tool, i) => (
                    <span key={i} className="inline-flex items-center gap-1 text-xs px-2 py-0.5 rounded-full bg-muted border border-border text-muted-foreground">
                      <Wrench className="w-3 h-3" /> {tool}
                    </span>
                  ))}
                </div>
              </div>
            </section>

            {/* Summary */}
            <section className="p-4 rounded-xl bg-muted/30 border border-border text-sm text-muted-foreground italic leading-relaxed">
              {result.summary}
            </section>

            {/* Steps */}
            <section>
              <h2 className="flex items-center gap-2 text-sm font-semibold text-emerald-400 mb-4 uppercase tracking-wider">
                <Bug className="w-4 h-4" /> Debug Steps ({result.steps.length})
              </h2>
              <div className="flex flex-col gap-3">
                {result.steps.map((step, i) => (
                  <div key={i} className="rounded-xl border border-border bg-card overflow-hidden">
                    <div className="flex items-center gap-3 px-4 py-2.5 bg-muted/30 border-b border-border">
                      <span className="w-6 h-6 rounded-full bg-emerald-500/15 border border-emerald-500/30 text-emerald-400 text-xs font-bold flex items-center justify-center flex-shrink-0">
                        {step.step_number}
                      </span>
                      <p className="font-semibold text-foreground text-sm">{step.action}</p>
                    </div>
                    <div className="p-4 grid sm:grid-cols-2 gap-3 text-sm">
                      <div>
                        <p className="text-xs font-mono text-muted-foreground mb-0.5">Tool</p>
                        <p className="text-foreground">{step.tool}</p>
                      </div>
                      <div>
                        <p className="text-xs font-mono text-muted-foreground mb-0.5">Test Point</p>
                        <p className="text-foreground font-mono text-xs">{step.test_point}</p>
                      </div>
                      <div className="flex gap-2">
                        <CheckCircle className="w-3.5 h-3.5 text-emerald-400 flex-shrink-0 mt-0.5" />
                        <div>
                          <p className="text-xs font-mono text-muted-foreground mb-0.5">Pass</p>
                          <p className="text-emerald-400 text-xs">{step.expected}</p>
                        </div>
                      </div>
                      <div className="flex gap-2">
                        <XCircle className="w-3.5 h-3.5 text-red-400 flex-shrink-0 mt-0.5" />
                        <div>
                          <p className="text-xs font-mono text-muted-foreground mb-0.5">If Fail</p>
                          <p className="text-red-400 text-xs">{step.if_fail}</p>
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
