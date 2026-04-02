import { motion } from 'framer-motion';

const sceneVariants = {
  initial: { clipPath: 'inset(0 100% 0 0)' },
  animate: { clipPath: 'inset(0 0% 0 0)', transition: { duration: 0.8, ease: [0.16, 1, 0.3, 1] } },
  exit: { clipPath: 'inset(0 0 0 100%)', transition: { duration: 0.8, ease: [0.16, 1, 0.3, 1] } },
};

const cardVariants = {
  initial: { opacity: 0, scale: 0.95, filter: 'blur(10px)', y: 20 },
  animate: (custom: number) => ({
    opacity: 1,
    scale: 1,
    filter: 'blur(0px)',
    y: 0,
    transition: { delay: 0.8 + custom * 0.2, duration: 0.6, ease: 'circOut' },
  }),
};

const headerVariants = {
  initial: { opacity: 0, y: -20 },
  animate: { opacity: 1, y: 0, transition: { delay: 0.4, duration: 0.6, ease: 'circOut' } },
};

export function Scene2Home() {
  return (
    <motion.div
      variants={sceneVariants}
      initial="initial"
      animate="animate"
      exit="exit"
      className="absolute inset-0 flex flex-col p-12 z-10"
    >
      <motion.div variants={headerVariants} initial="initial" animate="animate" className="flex justify-between items-center mb-16">
        <div className="text-3xl font-display font-bold text-white tracking-tight">Q_</div>
        <div className="flex gap-8 font-mono text-sm text-text-secondary">
          <div className="flex flex-col items-end"><span className="text-primary">1,204</span><span>Designs Analysed</span></div>
          <div className="flex flex-col items-end"><span className="text-cyan">98.2%</span><span>Accuracy Rate</span></div>
        </div>
      </motion.div>
      
      <div className="flex-1 flex flex-col justify-center max-w-6xl mx-auto w-full">
        <motion.h2 
          initial={{ opacity: 0, filter: 'blur(10px)', x: -20 }}
          animate={{ opacity: 1, filter: 'blur(0px)', x: 0 }}
          transition={{ delay: 0.6, duration: 0.8 }}
          className="text-5xl font-display font-bold mb-12 text-white"
        >
          Select diagnostic module.
        </motion.h2>
        
        <div className="grid grid-cols-3 gap-6">
          {[
            { title: "Schematic Analysis", desc: "ERC & topology checks", color: "border-primary", text: "text-primary" },
            { title: "PCB Layout", desc: "DRC & signal integrity", color: "border-cyan", text: "text-cyan" },
            { title: "BOM Review", desc: "Availability & lifecycle", color: "border-warning", text: "text-warning" }
          ].map((card, i) => (
            <motion.div
              key={i}
              custom={i}
              variants={cardVariants}
              initial="initial"
              animate="animate"
              className={`bg-bg-muted p-8 rounded-xl border-t-2 ${card.color} relative overflow-hidden`}
            >
              <div className={`absolute top-0 right-0 w-32 h-32 bg-current opacity-5 blur-3xl ${card.text}`}></div>
              <h3 className="text-2xl font-display font-bold text-white mb-2">{card.title}</h3>
              <p className="text-text-secondary font-mono text-sm">{card.desc}</p>
            </motion.div>
          ))}
        </div>
      </div>
    </motion.div>
  );
}
