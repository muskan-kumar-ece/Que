import { useState } from "react";
import Layout from "@/components/Layout";
import FormField from "@/components/FormField";
import Spinner from "@/components/Spinner";
import ErrorBox from "@/components/ErrorBox";
import { AlertTriangle, Wrench, ChevronRight } from "lucide-react";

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

function scoreColor(score: number) {
  if (score >= 75) return { text: "text-red-400", bg: "bg-red-500/10", ring: "ring-red-500/40" };
  if (score >= 45) return { text: "text-amber-400", bg: "bg-amber-500/10", ring: "ring-amber-500/40" };
  return { text: "text-emerald-400", bg: "bg-emerald-500/10", ring: "ring-emerald-500/40" };
}

const severityStyle: Record<string, string> = {
  critical: "bg-red-600/20 text-red-300 border-red-600/40",
  high: "bg-red-500/15 text-red-400 border-red-500/30",
  medium: "bg-amber-500/15 text-amber-400 border-amber-500/30",
  low: "bg-muted text-muted-foreground border-border",
};

export default function Risk() {
  const [components, setComponents] = useState("");
  const [description, setDescription] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<AnalyzeResult | null>(null);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setResult(null);
    setLoading(true);
    try {
      const res = await fetch("/api/quebet/analyze", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ components, description }),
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

  const sc = result ? scoreColor(result.score) : null;

  return (
    <Layout>
      <div className="max-w-2xl mx-auto">
        {/* Header */}
        <div className="flex items-center gap-3 mb-8">
          <div className="p-2 rounded-lg bg-amber-500/10 border border-amber-500/20">
            <AlertTriangle className="w-5 h-5 text-amber-400" />
          </div>
          <div>
            <h1 className="text-xl font-bold text-foreground">Risk Analyzer</h1>
            <p className="text-sm text-muted-foreground">Score your circuit design for safety and reliability risks</p>
          </div>
        </div>

        {/* Form */}
        <form onSubmit={handleSubmit} className="bg-card border border-border rounded-xl p-6 flex flex-col gap-4 mb-6">
          <FormField
            id="components" label="Components" required
            value={components} onChange={setComponents}
            placeholder="e.g. LiPo 3.7V, MOSFET IRF540N, 10kΩ gate resistor, no protection diode"
          />
          <FormField
            id="description" label="Circuit Description" required multiline
            value={description} onChange={setDescription}
            placeholder="e.g. MOSFET switching a 12V 5A DC motor load directly from GPIO, no flyback diode"
          />
          <button
            type="submit"
            disabled={loading || !components.trim() || !description.trim()}
            className="flex items-center justify-center gap-2 w-full py-2.5 rounded-lg bg-amber-500 text-black font-semibold text-sm hover:bg-amber-400 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            {loading ? "Analyzing…" : <>Analyze Risk <ChevronRight className="w-4 h-4" /></>}
          </button>
        </form>

        {loading && <Spinner label="AI is analyzing your circuit for risks…" />}
        {error && <ErrorBox message={error} />}

        {result && sc && (
          <div className="flex flex-col gap-6 animate-fade-in">
            {/* Score */}
            <section className="flex items-center gap-6 p-6 rounded-xl bg-card border border-border">
              <div className={`flex-shrink-0 w-20 h-20 rounded-full ${sc.bg} ring-2 ${sc.ring} flex items-center justify-center`}>
                <span className={`text-3xl font-black font-mono ${sc.text}`}>{result.score}</span>
              </div>
              <div>
                <p className="text-xs font-mono text-muted-foreground uppercase tracking-wider mb-1">Risk Score</p>
                <p className={`text-lg font-bold ${sc.text}`}>
                  {result.score >= 75 ? "Critical Risk" : result.score >= 45 ? "Moderate Risk" : "Low Risk"}
                </p>
                <p className="text-sm text-muted-foreground">
                  {result.risks.length} risk{result.risks.length !== 1 ? "s" : ""} identified
                  {result.rule_risks_added ? ` · ${result.rule_risks_added} rule-based` : ""}
                </p>
              </div>
            </section>

            {/* Risks */}
            <section>
              <h2 className="flex items-center gap-2 text-sm font-semibold text-amber-400 mb-3 uppercase tracking-wider">
                <AlertTriangle className="w-4 h-4" /> Risks
              </h2>
              <div className="flex flex-col gap-3">
                {result.risks.map((risk, i) => (
                  <div key={i} className="p-4 rounded-xl bg-amber-500/5 border border-amber-500/15">
                    <div className="flex items-start justify-between gap-3 mb-2">
                      <h3 className="font-semibold text-foreground text-sm">{risk.title}</h3>
                      <span className={`text-xs px-2 py-0.5 rounded-full border font-mono flex-shrink-0 capitalize ${severityStyle[risk.severity] ?? severityStyle.low}`}>
                        {risk.severity}
                      </span>
                    </div>
                    <p className="text-sm text-muted-foreground mb-2 leading-relaxed">{risk.description}</p>
                    <p className="text-xs font-mono text-amber-500/70">Affects: {risk.affected_components}</p>
                  </div>
                ))}
              </div>
            </section>

            {/* Fixes */}
            <section>
              <h2 className="flex items-center gap-2 text-sm font-semibold text-emerald-400 mb-3 uppercase tracking-wider">
                <Wrench className="w-4 h-4" /> Fixes
              </h2>
              <div className="flex flex-col gap-2">
                {result.fixes.map((fix, i) => (
                  <div key={i} className="p-4 rounded-xl bg-emerald-500/5 border border-emerald-500/15 flex gap-3">
                    <div className="flex-shrink-0 w-5 h-5 rounded-full bg-emerald-500/20 text-emerald-400 text-xs flex items-center justify-center mt-0.5">
                      ✓
                    </div>
                    <div>
                      <p className="text-xs font-mono text-emerald-500/70 mb-1">{fix.risk_title}</p>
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
