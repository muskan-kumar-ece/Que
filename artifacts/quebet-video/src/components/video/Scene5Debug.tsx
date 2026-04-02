import { motion } from 'framer-motion';

const sceneVariants = {
  initial: { clipPath: 'inset(0 100% 0 0)' },
  animate: { clipPath: 'inset(0 0% 0 0)', transition: { duration: 0.8, ease: [0.16, 1, 0.3, 1] } },
  exit: { clipPath: 'inset(0 0 0 100%)', transition: { duration: 0.8, ease: [0.16, 1, 0.3, 1] } },
};

const steps = [
  { num: "01", action: "Load schematic netlist", tool: "NetlistParser", status: "PASS", color: "text-success" },
  { num: "02", action: "Verify component symbols", tool: "SymbolChecker", status: "PASS", color: "text-success" },
  { num: "03", action: "Check power domain isolation", tool: "ERC_Engine", status: "PASS", color: "text-success" },
  { num: "04", action: "Verify I2C bus pull-ups", tool: "RuleCheck", status: "FAIL", color: "text-error" },
  { num: "05", action: "Generate fix recommendations", tool: "AutoRouter", status: "PENDING", color: "text-warning" }
];

export function Scene5Debug() {
  return (
    <motion.div
      variants={sceneVariants}
      initial="initial"
      animate="animate"
      exit="exit"
      className="absolute inset-0 p-12 z-10 flex flex-col justify-center"
    >
      <div className="max-w-4xl mx-auto w-full">
        <motion.h2 
          initial={{ opacity: 0, y: -20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.4 }}
          className="text-4xl font-display font-bold text-white mb-8"
        >
          Debug Execution Trace
        </motion.h2>
        
        <div className="space-y-3 font-mono text-sm">
          {steps.map((step, i) => (
            <motion.div
              key={i}
              initial={{ opacity: 0, x: -20, backgroundColor: 'rgba(255,255,255,0)' }}
              animate={{ opacity: 1, x: 0, backgroundColor: step.status === 'FAIL' ? 'rgba(239, 68, 68, 0.1)' : 'rgba(19, 28, 24, 1)' }}
              transition={{ delay: 0.8 + i * 0.4, duration: 0.4 }}
              className="flex items-center p-4 border border-white/5 rounded"
            >
              <div className="w-12 text-text-muted">{step.num}</div>
              <div className="flex-1 text-white">{step.action}</div>
              <div className="w-48 text-cyan opacity-80 text-xs">[{step.tool}]</div>
              <div className={`w-24 text-right font-bold ${step.color}`}>{step.status}</div>
            </motion.div>
          ))}
        </div>
      </div>
    </motion.div>
  );
}
