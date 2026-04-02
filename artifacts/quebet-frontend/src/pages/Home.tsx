import { Link } from "wouter";
import Layout from "@/components/Layout";
import { Cpu, AlertTriangle, Bug, ChevronRight, Zap } from "lucide-react";

const tools = [
  {
    href: "/analyze",
    icon: <Cpu className="w-5 h-5" />,
    color: "text-red-400 bg-red-500/10 border-red-500/20",
    accent: "group-hover:border-red-500/40",
    label: "Circuit Diagnosis",
    description: "Identify failure causes ranked by likelihood with exact multimeter steps.",
  },
  {
    href: "/risk",
    icon: <AlertTriangle className="w-5 h-5" />,
    color: "text-amber-400 bg-amber-500/10 border-amber-500/20",
    accent: "group-hover:border-amber-500/40",
    label: "Risk Analyzer",
    description: "Score your design 0–100 for risk. Get specific fixes for each danger.",
  },
  {
    href: "/debug",
    icon: <Bug className="w-5 h-5" />,
    color: "text-emerald-400 bg-emerald-500/10 border-emerald-500/20",
    accent: "group-hover:border-emerald-500/40",
    label: "Debug Guide",
    description: "Generate a step-by-step bench debugging plan with tools and test points.",
  },
];

export default function Home() {
  return (
    <Layout>
      {/* Hero */}
      <section className="text-center py-16 animate-fade-in">
        <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full border border-primary/30 bg-primary/8 text-primary text-xs font-mono mb-6">
          <Zap className="w-3 h-3" />
          AI-Powered Electronics Analysis
        </div>
        <h1 className="text-4xl sm:text-5xl font-bold tracking-tight text-foreground mb-4">
          AI Electronics
          <span className="text-primary"> Engineer</span>
        </h1>
        <p className="text-lg text-muted-foreground max-w-xl mx-auto mb-8">
          Fix circuits, detect risks, and debug like a pro — powered by AI that thinks like a real engineer.
        </p>
        <Link
          href="/analyze"
          className="inline-flex items-center gap-2 px-6 py-3 rounded-lg bg-primary text-primary-foreground font-semibold text-sm hover:bg-primary/90 transition-colors glow-green"
        >
          Start Analysis
          <ChevronRight className="w-4 h-4" />
        </Link>
      </section>

      {/* Tool cards */}
      <section className="grid sm:grid-cols-3 gap-4 mt-4">
        {tools.map((tool) => (
          <Link key={tool.href} href={tool.href} className="group block">
            <div className={`h-full p-5 rounded-xl border bg-card transition-all duration-200 ${tool.accent} hover:-translate-y-0.5`}>
              <div className={`inline-flex p-2.5 rounded-lg border mb-3 ${tool.color}`}>
                {tool.icon}
              </div>
              <h3 className="font-semibold text-foreground mb-1">{tool.label}</h3>
              <p className="text-sm text-muted-foreground leading-relaxed">{tool.description}</p>
            </div>
          </Link>
        ))}
      </section>

      {/* Footer note */}
      <p className="text-center text-xs text-muted-foreground mt-12 font-mono">
        Powered by QUEBET AI · gpt-5-mini · Results may need engineering judgment
      </p>
    </Layout>
  );
}
