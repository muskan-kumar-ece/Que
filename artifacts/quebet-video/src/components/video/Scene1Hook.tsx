import { motion } from 'framer-motion';

const sceneVariants = {
  initial: { clipPath: 'inset(0 100% 0 0)' },
  animate: { clipPath: 'inset(0 0% 0 0)', transition: { duration: 0.8, ease: [0.16, 1, 0.3, 1] } },
  exit: { clipPath: 'inset(0 0 0 100%)', transition: { duration: 0.8, ease: [0.16, 1, 0.3, 1] } },
};

const elementVariants = {
  initial: { opacity: 0, scale: 0.95, filter: 'blur(10px)' },
  animate: { opacity: 1, scale: 1, filter: 'blur(0px)', transition: { duration: 0.8, ease: 'circOut' } },
};

export function Scene1Hook() {
  return (
    <motion.div
      variants={sceneVariants}
      initial="initial"
      animate="animate"
      exit="exit"
      className="absolute inset-0 flex items-center justify-center bg-transparent z-10"
    >
      <div className="relative z-10 flex flex-col items-center justify-center text-center">
        <motion.h1
          variants={elementVariants}
          initial="initial"
          animate="animate"
          transition={{ delay: 0.5 }}
          className="text-7xl font-bold font-display text-white tracking-tighter mb-4"
        >
          QUEBET
        </motion.h1>
        <motion.p
          variants={elementVariants}
          initial="initial"
          animate="animate"
          transition={{ delay: 1.0 }}
          className="text-2xl font-mono text-primary uppercase tracking-widest"
        >
          AI Electronics Engineer
        </motion.p>
      </div>
    </motion.div>
  );
}
