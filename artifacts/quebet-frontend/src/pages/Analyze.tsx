import { useState } from "react";
import Layout from "@/components/Layout";
import FormField from "@/components/FormField";
import Spinner from "@/components/Spinner";
import ErrorBox from "@/components/ErrorBox";
import { AlertCircle, CheckSquare, BarChart3, ChevronRight, Cpu } from "lucide-react";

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

const likelihoodStyle: Record<string, string> = {
  high: "bg-red-500/15 text-red-400 border-red-500/30",
  medium: "bg-amber-500/15 text-amber-400 border-amber-500/30",
  low: "bg-muted text-muted-foreground border-border",
};

export default function Analyze() {
  const [problem, setProblem] = useState("");
  const [components, setComponents] = useState("");
  const [description, setDescription] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<DiagnoseResult | null>(null);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setResult(null);
    setLoading(true);
    try {
      const res = await fetch("/api/quebet/diagnose", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ problem, components, description }),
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
          <div className="p-2 rounded-lg bg-red-500/10 border border-red-500/20">
            <Cpu className="w-5 h-5 text-red-400" />
          </div>
          <div>
            <h1 className="text-xl font-bold text-foreground">Circuit Diagnosis</h1>
            <p className="text-sm text-muted-foreground">Describe your circuit and get a ranked failure analysis</p>
          </div>
        </div>

        {/* Form */}
        <form onSubmit={handleSubmit} className="bg-card border border-border rounded-xl p-6 flex flex-col gap-4 mb-6">
          <FormField
            id="problem" label="Problem" required
            value={problem} onChange={setProblem}
            placeholder="e.g. LED doesn't light up even though power is applied"
          />
          <FormField
            id="components" label="Components" required
            value={components} onChange={setComponents}
            placeholder="e.g. LED (red), 220Ω resistor, Arduino Uno, 5V supply"
          />
          <FormField
            id="description" label="Circuit Description" required multiline
            value={description} onChange={setDescription}
            placeholder="e.g. LED in series with 220Ω resistor from D13 to GND. Sketch blinks pin 13 at 1 Hz."
          />
          <button
            type="submit"
            disabled={loading || !problem.trim() || !components.trim() || !description.trim()}
            className="flex items-center justify-center gap-2 w-full py-2.5 rounded-lg bg-primary text-primary-foreground font-semibold text-sm hover:bg-primary/90 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            {loading ? "Analyzing…" : <>Analyze Circuit <ChevronRight className="w-4 h-4" /></>}
          </button>
        </form>

        {loading && <Spinner label="AI is diagnosing your circuit…" />}
        {error && <ErrorBox message={error} />}

        {result && (
          <div className="flex flex-col gap-6 animate-fade-in">
            {/* Issues */}
            <section>
              <h2 className="flex items-center gap-2 text-sm font-semibold text-red-400 mb-3 uppercase tracking-wider">
                <AlertCircle className="w-4 h-4" /> Issues ({result.issues.length})
              </h2>
              <div className="flex flex-col gap-3">
                {result.issues.map((issue, i) => (
                  <div key={i} className="p-4 rounded-xl bg-red-500/6 border border-red-500/20">
                    <div className="flex items-start justify-between gap-3 mb-2">
                      <h3 className="font-semibold text-foreground text-sm">{issue.title}</h3>
                      <span className={`text-xs px-2 py-0.5 rounded-full border font-mono flex-shrink-0 ${likelihoodStyle[issue.likelihood] ?? likelihoodStyle.low}`}>
                        {issue.likelihood}
                      </span>
                    </div>
                    <p className="text-sm text-muted-foreground leading-relaxed">{issue.explanation}</p>
                  </div>
                ))}
              </div>
            </section>

            {/* Checks */}
            <section>
              <h2 className="flex items-center gap-2 text-sm font-semibold text-primary mb-3 uppercase tracking-wider">
                <CheckSquare className="w-4 h-4" /> Checks ({result.checks.length})
                {result.rule_checks_added ? (
                  <span className="text-xs font-normal text-muted-foreground">· {result.rule_checks_added} rule-based</span>
                ) : null}
              </h2>
              <div className="flex flex-col gap-2">
                {result.checks.map((check, i) => (
                  <div key={i} className="p-4 rounded-xl bg-card border border-border flex gap-3">
                    <div className="flex-shrink-0 w-6 h-6 rounded-full bg-primary/15 border border-primary/30 text-primary text-xs font-bold flex items-center justify-center mt-0.5">
                      {i + 1}
                    </div>
                    <div>
                      <p className="text-sm text-foreground mb-1">{check.step}</p>
                      <p className="text-xs text-muted-foreground font-mono">Expected: {check.expected_result}</p>
                    </div>
                  </div>
                ))}
              </div>
            </section>

            {/* Confidence */}
            <section>
              <h2 className="flex items-center gap-2 text-sm font-semibold text-muted-foreground mb-2 uppercase tracking-wider">
                <BarChart3 className="w-4 h-4" /> Confidence
              </h2>
              <div className="p-4 rounded-xl bg-muted/30 border border-border text-sm text-muted-foreground italic">
                {result.confidence}
              </div>
            </section>
          </div>
        )}
      </div>
    </Layout>
  );
}
