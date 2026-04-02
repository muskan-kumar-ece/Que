import { motion } from 'framer-motion';
import { useState, useEffect } from 'react';

const sceneVariants = {
  initial: { clipPath: 'inset(0 100% 0 0)' },
  animate: { clipPath: 'inset(0 0% 0 0)', transition: { duration: 0.8, ease: [0.16, 1, 0.3, 1] } },
  exit: { clipPath: 'inset(0 0 0 100%)', transition: { duration: 0.8, ease: [0.16, 1, 0.3, 1] } },
};

export function Scene3Diagnose() {
  const [step, setStep] = useState(0);

  useEffect(() => {
    const t1 = setTimeout(() => setStep(1), 1000); // Fill
    const t2 = setTimeout(() => setStep(2), 2000); // Check
    const t3 = setTimeout(() => setStep(3), 3500); // Results
    return () => { clearTimeout(t1); clearTimeout(t2); clearTimeout(t3); };
  }, []);

  return (
    <motion.div
      variants={sceneVariants}
      initial="initial"
      animate="animate"
      exit="exit"
      className="absolute inset-0 p-12 z-10 flex"
    >
      <div className="w-1/3 pr-8 flex flex-col justify-center">
        <h2 className="text-4xl font-display font-bold text-white mb-8">Diagnose Input</h2>
        
        <div className="space-y-6">
          <div className="space-y-2">
            <label className="text-xs font-mono text-text-secondary uppercase">Project Repository</label>
            <div className="h-12 bg-bg-muted border border-white/10 rounded flex items-center px-4 font-mono text-sm text-white">
              {step >= 1 && <motion.span initial={{ opacity: 0 }} animate={{ opacity: 1 }}>github.com/org/iot-sensor-v2</motion.span>}
            </div>
          </div>
          <div className="space-y-2">
            <label className="text-xs font-mono text-text-secondary uppercase">Target Check</label>
            <div className="h-12 bg-bg-muted border border-white/10 rounded flex items-center px-4 font-mono text-sm text-white">
              {step >= 1 && <motion.span initial={{ opacity: 0 }} animate={{ opacity: 1 }}>Full System (ERC+DRC)</motion.span>}
            </div>
          </div>
          
          <motion.div 
            className="h-12 bg-primary rounded flex items-center justify-center font-display font-bold text-bg-dark mt-8"
            initial={{ opacity: 0.5 }}
            animate={{ opacity: step >= 1 ? 1 : 0.5, scale: step === 2 ? 0.98 : 1 }}
          >
            {step === 2 ? "ANALYSING..." : "RUN DIAGNOSTICS"}
          </motion.div>
        </div>
      </div>

      <div className="w-2/3 pl-8 border-l border-white/10 flex flex-col justify-center">
        {step < 3 && (
          <div className="flex flex-col items-center justify-center h-full opacity-50">
            <div className="font-mono text-primary text-sm mb-4">AWAITING INPUT</div>
            {step === 2 && (
              <div className="flex space-x-2">
                <motion.div animate={{ y: [0, -10, 0] }} transition={{ repeat: Infinity, duration: 0.6, delay: 0 }} className="w-2 h-2 bg-primary rounded-full" />
                <motion.div animate={{ y: [0, -10, 0] }} transition={{ repeat: Infinity, duration: 0.6, delay: 0.2 }} className="w-2 h-2 bg-primary rounded-full" />
                <motion.div animate={{ y: [0, -10, 0] }} transition={{ repeat: Infinity, duration: 0.6, delay: 0.4 }} className="w-2 h-2 bg-primary rounded-full" />
              </div>
            )}
          </div>
        )}
        
        {step >= 3 && (
          <div className="space-y-4">
            <motion.h3 
              initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} 
              className="text-xl font-mono text-white mb-6 flex justify-between"
            >
              <span>DIAGNOSTIC RESULTS</span>
              <span className="text-warning">3 ISSUES FOUND</span>
            </motion.h3>
            
            {[
              { id: "ERR_01", msg: "I2C Pull-up resistors missing on SCL/SDA lines", level: "CRITICAL", color: "text-error border-error/30" },
              { id: "WARN_04", msg: "Decoupling cap C12 too far from MCU VCC pin", level: "WARNING", color: "text-warning border-warning/30" },
              { id: "WARN_09", msg: "Trace width for 3V3 net insufficient for 2A max current", level: "WARNING", color: "text-warning border-warning/30" }
            ].map((issue, i) => (
              <motion.div
                key={i}
                initial={{ opacity: 0, x: 20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: i * 0.15 }}
                className={`p-4 bg-bg-muted border border-l-4 rounded ${issue.color} flex justify-between items-center`}
              >
                <div>
                  <div className="text-xs font-mono opacity-70 mb-1">{issue.id}</div>
                  <div className="font-display text-white">{issue.msg}</div>
                </div>
                <div className={`text-xs font-bold px-2 py-1 bg-white/5 rounded ${issue.color.split(' ')[0]}`}>
                  {issue.level}
                </div>
              </motion.div>
            ))}
          </div>
        )}
      </div>
    </motion.div>
  );
}
