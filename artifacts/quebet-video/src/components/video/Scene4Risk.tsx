import { motion, useMotionValue, useTransform, animate } from 'framer-motion';
import { useEffect, useState } from 'react';

const sceneVariants = {
  initial: { clipPath: 'inset(0 100% 0 0)' },
  animate: { clipPath: 'inset(0 0% 0 0)', transition: { duration: 0.8, ease: [0.16, 1, 0.3, 1] } },
  exit: { clipPath: 'inset(0 0 0 100%)', transition: { duration: 0.8, ease: [0.16, 1, 0.3, 1] } },
};

export function Scene4Risk() {
  const scoreValue = useMotionValue(0);
  const displayScore = useTransform(scoreValue, Math.round);
  const [score, setScore] = useState(0);

  useEffect(() => {
    const controls = animate(scoreValue, 82, {
      duration: 2,
      ease: "circOut",
      delay: 1,
      onUpdate: (v) => setScore(Math.round(v))
    });
    return controls.stop;
  }, []);

  const circumference = 2 * Math.PI * 120;
  const strokeDashoffset = circumference - (score / 100) * circumference;

  return (
    <motion.div
      variants={sceneVariants}
      initial="initial"
      animate="animate"
      exit="exit"
      className="absolute inset-0 p-12 z-10 flex items-center justify-center"
    >
      <div className="flex w-full max-w-6xl items-center gap-16">
        <motion.div 
          className="relative flex-shrink-0"
          initial={{ scale: 0.8, opacity: 0 }}
          animate={{ scale: 1, opacity: 1 }}
          transition={{ delay: 0.5, duration: 1 }}
        >
          <svg width="300" height="300" className="transform -rotate-90">
            <circle cx="150" cy="150" r="120" stroke="rgba(255,255,255,0.1)" strokeWidth="12" fill="none" />
            <motion.circle 
              cx="150" cy="150" r="120" 
              stroke={score > 80 ? "#ef4444" : score > 50 ? "#f59e0b" : "#10b981"} 
              strokeWidth="12" 
              fill="none" 
              strokeDasharray={circumference}
              strokeDashoffset={strokeDashoffset}
              strokeLinecap="round"
              className="transition-colors duration-300"
            />
          </svg>
          <div className="absolute inset-0 flex flex-col items-center justify-center">
            <motion.div className="text-7xl font-display font-bold text-white tracking-tighter">
              {displayScore}
            </motion.div>
            <div className="text-sm font-mono text-text-secondary uppercase tracking-widest mt-2">Risk Score</div>
          </div>
        </motion.div>

        <div className="flex-1 flex flex-col gap-4">
          <motion.h2 
            initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }} transition={{ delay: 1.5 }}
            className="text-3xl font-display font-bold text-white mb-4"
          >
            Critical Risk Detected
          </motion.h2>
          
          <div className="grid grid-cols-2 gap-4">
            {[
              { label: "Manufacturing", risk: "High", color: "text-error border-error" },
              { label: "Compliance", risk: "Medium", color: "text-warning border-warning" },
              { label: "Signal Integrity", risk: "Low", color: "text-success border-success" },
              { label: "Thermal", risk: "Critical", color: "text-error border-error" }
            ].map((item, i) => (
              <motion.div
                key={i}
                initial={{ opacity: 0, y: 10, filter: 'blur(10px)' }}
                animate={{ opacity: 1, y: 0, filter: 'blur(0px)' }}
                transition={{ delay: 2 + i * 0.15 }}
                className={`p-4 bg-bg-muted border-l-2 rounded ${item.color.split(' ')[1]}`}
              >
                <div className="text-xs font-mono text-text-secondary uppercase mb-1">{item.label}</div>
                <div className={`font-display font-bold ${item.color.split(' ')[0]}`}>{item.risk}</div>
              </motion.div>
            ))}
          </div>
        </div>
      </div>
    </motion.div>
  );
}
