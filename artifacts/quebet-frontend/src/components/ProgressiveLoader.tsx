import { Brain } from "lucide-react";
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

      <div className="p-5 rounded-xl bg-card border border-primary/20">
        <div className="flex items-center gap-2 mb-3">
          <div className="w-4 h-4 rounded-full border-2 border-muted border-t-primary animate-spin flex-shrink-0" />
          <div className="flex-1 flex items-center justify-between">
            <span className="text-sm font-semibold text-foreground">{label}</span>
            <span className="text-xs font-mono text-muted-foreground">{elapsed}s</span>
          </div>
        </div>

        {/* Progress bar */}
        <div className="h-1 bg-muted rounded-full overflow-hidden mb-3">
          <div
            className="h-full bg-primary rounded-full transition-all duration-200"
            style={{ width: `${progress}%` }}
          />
        </div>

        {/* Cycling message */}
        <p key={messageIndex} className="text-sm text-muted-foreground animate-fade-in">
          {message}
        </p>

        {/* Complexity warning at 20s */}
        {showComplexMsg && (
          <div className="mt-2 flex items-start gap-2 animate-fade-in">
            <Brain className="w-3.5 h-3.5 text-amber-400 flex-shrink-0 mt-0.5" />
            <p className="text-xs text-amber-400/90">
              This is a complex analysis. Our AI is doing deep reasoning — almost there...
            </p>
          </div>
        )}
      </div>
    </div>
  );
}
