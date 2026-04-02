import { useState, useEffect, useRef } from "react";

export interface ProgressState {
  progress: number;
  messageIndex: number;
  elapsed: number;
  showComplexMsg: boolean;
}

export function useProgressiveLoad(isLoading: boolean): ProgressState {
  const [progress, setProgress] = useState(0);
  const [messageIndex, setMessageIndex] = useState(0);
  const [elapsed, setElapsed] = useState(0);
  const startRef = useRef<number | null>(null);

  useEffect(() => {
    if (!isLoading) {
      return;
    }

    startRef.current = Date.now();
    setProgress(0);
    setMessageIndex(0);
    setElapsed(0);

    const progressTimer = setInterval(() => {
      if (!startRef.current) return;
      const secs = (Date.now() - startRef.current) / 1000;
      setProgress(Math.min(95, (secs / 30) * 95));
      setElapsed(Math.floor(secs));
    }, 200);

    const msgTimer = setInterval(() => {
      setMessageIndex((i) => i + 1);
    }, 4000);

    return () => {
      clearInterval(progressTimer);
      clearInterval(msgTimer);
    };
  }, [isLoading]);

  return {
    progress: isLoading ? progress : 100,
    messageIndex,
    elapsed,
    showComplexMsg: isLoading && elapsed >= 20,
  };
}
