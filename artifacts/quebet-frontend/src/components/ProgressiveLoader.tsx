import { Brain, Sparkles } from "lucide-react";
import { useProgressiveLoad } from "@/hooks/useProgressiveLoad";

interface Props {
  messages: string[];
  isLoading: boolean;
  label?: string;
  quickContent?: React.ReactNode;
}

export default function ProgressiveLoader({
  messages,
  isLoading,
  label = "Deep AI Analysis",
  quickContent,
}: Props) {
  const { progress, messageIndex, elapsed, showComplexMsg } = useProgressiveLoad(isLoading);
  const message = messages[messageIndex % messages.length];

  if (!isLoading) return null;

  return (
    <div className="flex flex-col gap-4 animate-fade-in">
      {quickContent}

      <div className="p-6 rounded-2xl bg-card border border-primary/20
        shadow-[0_0_40px_rgba(50,200,120,0.06)] relative overflow-hidden">

        {/* Subtle scan line */}
        <div className="absolute inset-0 opacity-[0.03] pointer-events-none"
          style={{
            background: "linear-gradient(90deg, transparent 0%, hsl(162 90% 50%) 50%, transparent 100%)",
            backgroundSize: "200% 100%",
            animation: "scan-line 3s linear infinite",
          }}
        />

        {/* Header row */}
        <div className="flex items-center justify-between mb-5">
          <div className="flex items-center gap-3">
            {/* Animated dots */}
            <div className="flex gap-1.5 items-center">
              <span className="w-2 h-2 rounded-full bg-primary dot-bounce" />
              <span className="w-2 h-2 rounded-full bg-primary dot-bounce" />
              <span className="w-2 h-2 rounded-full bg-primary dot-bounce" />
            </div>
            <span className="text-sm font-semibold text-foreground">{label}</span>
          </div>
          <div className="flex items-center gap-2">
            <span className="text-xs font-mono text-muted-foreground">{elapsed}s</span>
            <span className="text-xs font-mono text-primary/60">{Math.round(progress)}%</span>
          </div>
        </div>

        {/* Progress track */}
        <div className="h-1.5 bg-muted/60 rounded-full overflow-hidden mb-4">
          <div
            className="h-full rounded-full transition-all duration-200 relative overflow-hidden"
            style={{
              width: `${progress}%`,
              background: "linear-gradient(90deg, hsl(162 90% 40%), hsl(180 90% 55%))",
            }}
          >
            {/* Shimmer on progress bar */}
            <div className="absolute inset-0 opacity-50"
              style={{
                background: "linear-gradient(90deg, transparent 0%, rgba(255,255,255,0.3) 50%, transparent 100%)",
                backgroundSize: "200% 100%",
                animation: "scan-line 1.5s linear infinite",
              }}
            />
          </div>
        </div>

        {/* Cycling status message */}
        <div className="flex items-center gap-2">
          <Sparkles className="w-3.5 h-3.5 text-primary/60 flex-shrink-0" />
          <p key={messageIndex} className="text-sm text-muted-foreground animate-fade-in">
            {message}
          </p>
        </div>

        {/* Complexity notice after 20s */}
        {showComplexMsg && (
          <div className="mt-3 flex items-start gap-2 p-3 rounded-lg bg-amber-500/8 border border-amber-500/20 animate-fade-in">
            <Brain className="w-3.5 h-3.5 text-amber-400 flex-shrink-0 mt-0.5" />
            <p className="text-xs text-amber-400/90 leading-relaxed">
              This is a complex analysis. Our AI is doing deep reasoning — almost there...
            </p>
          </div>
        )}
      </div>
    </div>
  );
}
