import { Link } from "wouter";
import Layout from "@/components/Layout";
import { Cpu, AlertTriangle, Bug, ChevronRight, Zap, ArrowRight } from "lucide-react";

const tools = [
  {
    href: "/analyze",
    icon: <Cpu className="w-6 h-6" />,
    iconBg: "text-red-400 bg-red-500/10 border-red-500/20",
    borderHover: "hover:border-red-500/50 hover:shadow-red-500/10",
    glowColor: "hover:shadow-[0_4px_24px_rgba(239,68,68,0.12)]",
    badge: "Diagnosis",
    label: "Circuit Diagnosis",
    description: "Identify failure causes ranked by likelihood with exact multimeter steps and test points.",
  },
  {
    href: "/risk",
    icon: <AlertTriangle className="w-6 h-6" />,
    iconBg: "text-amber-400 bg-amber-500/10 border-amber-500/20",
    borderHover: "hover:border-amber-500/50 hover:shadow-amber-500/10",
    glowColor: "hover:shadow-[0_4px_24px_rgba(245,158,11,0.12)]",
    badge: "Risk",
    label: "Risk Analyzer",
    description: "Score your design 0–100 for safety risk. Get concrete fixes for every danger found.",
  },
  {
    href: "/debug",
    icon: <Bug className="w-6 h-6" />,
    iconBg: "text-emerald-400 bg-emerald-500/10 border-emerald-500/20",
    borderHover: "hover:border-emerald-500/50 hover:shadow-emerald-500/10",
    glowColor: "hover:shadow-[0_4px_24px_rgba(16,185,129,0.12)]",
    badge: "Debug",
    label: "Debug Guide",
    description: "Generate a step-by-step bench plan with tools, test points, and pass/fail criteria.",
  },
];

const stats = [
  { label: "AI Tools", value: "3" },
  { label: "Avg. Response", value: "~60s" },
  { label: "Rule Checks", value: "9+" },
  { label: "Result Cache", value: "10 min" },
];

export default function Home() {
  return (
    <Layout>
      {/* Ambient background glows */}
      <div className="fixed inset-0 pointer-events-none overflow-hidden -z-10">
        <div className="absolute top-0 left-1/2 -translate-x-1/2 w-[700px] h-[500px] rounded-full
          bg-primary/5 blur-[120px] animate-float-glow" />
        <div className="absolute top-1/3 right-0 w-[400px] h-[400px] rounded-full
          bg-cyan-400/4 blur-[100px]" style={{ animationDelay: "3s" }} />
        <div className="absolute bottom-1/4 left-0 w-[350px] h-[350px] rounded-full
          bg-primary/3 blur-[100px]" />
      </div>

      {/* Hero */}
      <section className="text-center pt-16 pb-12 relative">
        {/* Status badge */}
        <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full border border-primary/25
          bg-primary/6 text-primary text-xs font-mono mb-8 animate-fade-in">
          <span className="w-1.5 h-1.5 rounded-full bg-primary animate-pulse-dot" />
          AI-Powered Electronics Analysis
        </div>

        {/* Headline */}
        <h1 className="text-5xl sm:text-7xl font-black tracking-tight leading-[1.05] mb-5 animate-fade-in">
          <span className="text-foreground">AI </span>
          <span className="gradient-text">Electronics</span>
          <br />
          <span className="text-foreground">Engineer</span>
        </h1>

        <p className="text-lg sm:text-xl text-muted-foreground max-w-lg mx-auto mb-10 leading-relaxed animate-fade-in">
          Diagnose circuits, predict failures, and debug like a pro —
          powered by AI that thinks like a real engineer.
        </p>

        {/* CTAs */}
        <div className="flex flex-wrap items-center justify-center gap-3 animate-fade-in">
          <Link
            href="/analyze"
            className="inline-flex items-center gap-2 px-7 py-3.5 rounded-xl bg-primary text-primary-foreground
              font-bold text-sm hover:bg-primary/90 transition-all duration-200 glow-green
              hover:shadow-[0_0_32px_rgba(50,200,120,0.35)] hover:-translate-y-0.5"
          >
            Start Analysis
            <ArrowRight className="w-4 h-4" />
          </Link>
          <Link
            href="/risk"
            className="inline-flex items-center gap-2 px-7 py-3.5 rounded-xl border border-border
              text-foreground/80 font-semibold text-sm hover:border-primary/40
              hover:text-foreground hover:bg-primary/5 transition-all duration-200"
          >
            Risk Analyzer
          </Link>
        </div>
      </section>

      {/* Stats row */}
      <div className="grid grid-cols-4 gap-3 mb-10 animate-fade-in">
        {stats.map((s) => (
          <div key={s.label} className="text-center p-3 rounded-xl border border-border bg-card/50">
            <p className="text-xl font-black text-foreground font-mono">{s.value}</p>
            <p className="text-xs text-muted-foreground mt-0.5">{s.label}</p>
          </div>
        ))}
      </div>

      {/* Tool cards */}
      <section className="grid sm:grid-cols-3 gap-4">
        {tools.map((tool, i) => (
          <Link key={tool.href} href={tool.href} className="group block">
            <div
              className={`h-full p-6 rounded-2xl border border-border bg-card glow-card-hover
                ${tool.borderHover} ${tool.glowColor}`}
              style={{ animationDelay: `${i * 80}ms` }}
            >
              {/* Icon + badge */}
              <div className="flex items-start justify-between mb-4">
                <div className={`p-3 rounded-xl border ${tool.iconBg}`}>
                  {tool.icon}
                </div>
                <span className="text-xs font-mono text-muted-foreground border border-border
                  px-2 py-0.5 rounded-full">
                  {tool.badge}
                </span>
              </div>

              <h3 className="font-bold text-foreground mb-2 text-base">{tool.label}</h3>
              <p className="text-sm text-muted-foreground leading-relaxed mb-4">{tool.description}</p>

              <div className="flex items-center gap-1 text-xs text-primary font-medium
                group-hover:gap-2 transition-all duration-200">
                Open tool <ChevronRight className="w-3 h-3" />
              </div>
            </div>
          </Link>
        ))}
      </section>

      {/* Bottom note */}
      <div className="flex items-center justify-center gap-6 mt-12 pt-6 border-t border-border/40">
        <p className="text-xs text-muted-foreground font-mono">
          Powered by <span className="text-primary">QUEBET AI</span> · gpt-5-mini
        </p>
        <span className="w-1 h-1 rounded-full bg-muted-foreground/30" />
        <p className="text-xs text-muted-foreground">Results should be verified by an engineer</p>
      </div>
    </Layout>
  );
}
