import { useEffect, useState } from "react";

function useCountUp(target: number, duration = 1200) {
  const [val, setVal] = useState(0);

  useEffect(() => {
    setVal(0);
    const start = performance.now();

    function tick(now: number) {
      const t = Math.min(1, (now - start) / duration);
      const eased = 1 - Math.pow(1 - t, 3); // cubic ease-out
      setVal(Math.round(eased * target));
      if (t < 1) requestAnimationFrame(tick);
    }

    const id = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(id);
  }, [target, duration]);

  return val;
}

interface Props {
  score: number;
  riskCount: number;
  ruleCount?: number;
}

export default function RiskGauge({ score, riskCount, ruleCount }: Props) {
  const display = useCountUp(score);

  const size = 128;
  const strokeW = 9;
  const radius = (size - strokeW) / 2;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference * (1 - display / 100);

  const isCritical = score >= 75;
  const isModerate = score >= 45;

  const ringColor = isCritical ? "#ef4444" : isModerate ? "#f59e0b" : "#10b981";
  const textColor = isCritical ? "text-red-400" : isModerate ? "text-amber-400" : "text-emerald-400";
  const ringBg = isCritical ? "text-red-500/10" : isModerate ? "text-amber-500/10" : "text-emerald-500/10";
  const label = isCritical ? "Critical Risk" : isModerate ? "Moderate Risk" : "Low Risk";
  const sublabel = isCritical
    ? "Immediate attention required"
    : isModerate
    ? "Review before production"
    : "Design looks safe";

  return (
    <div className="flex items-center gap-6 p-6 rounded-2xl bg-card border border-border">
      {/* Ring gauge */}
      <div className="relative flex-shrink-0" style={{ width: size, height: size }}>
        <svg width={size} height={size} className="-rotate-90">
          {/* Track */}
          <circle
            cx={size / 2} cy={size / 2} r={radius}
            fill="none" stroke="currentColor" strokeWidth={strokeW}
            className={ringBg}
          />
          {/* Progress */}
          <circle
            cx={size / 2} cy={size / 2} r={radius}
            fill="none" stroke={ringColor} strokeWidth={strokeW}
            strokeDasharray={circumference}
            strokeDashoffset={offset}
            strokeLinecap="round"
            style={{ transition: "stroke-dashoffset 0.05s linear" }}
          />
        </svg>
        {/* Score number (un-rotated) */}
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <span className={`text-3xl font-black font-mono leading-none ${textColor}`}>{display}</span>
          <span className="text-[10px] font-mono text-muted-foreground mt-0.5">/ 100</span>
        </div>
      </div>

      {/* Labels */}
      <div className="flex-1 min-w-0">
        <p className="text-[10px] font-mono text-muted-foreground uppercase tracking-widest mb-1">
          Risk Score
        </p>
        <p className={`text-xl font-bold ${textColor} mb-1`}>{label}</p>
        <p className="text-sm text-muted-foreground mb-3">{sublabel}</p>
        <div className="flex flex-wrap gap-2">
          <span className="text-xs px-2.5 py-1 rounded-full bg-muted border border-border text-muted-foreground">
            {riskCount} risk{riskCount !== 1 ? "s" : ""} found
          </span>
          {ruleCount ? (
            <span className="text-xs px-2.5 py-1 rounded-full bg-primary/10 border border-primary/20 text-primary">
              {ruleCount} instant flags
            </span>
          ) : null}
        </div>
      </div>
    </div>
  );
}
