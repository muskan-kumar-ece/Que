import { AnimatePresence, motion } from 'framer-motion';
import { useVideoPlayer } from '@/lib/video';
import { Scene1Hook } from './Scene1Hook';
import { Scene2Home } from './Scene2Home';
import { Scene3Diagnose } from './Scene3Diagnose';
import { Scene4Risk } from './Scene4Risk';
import { Scene5Debug } from './Scene5Debug';

import bgCircuit from '@/assets/images/bg-circuit.png';
import bgAbstractTech from '@/assets/images/bg-abstract-tech.png';

const SCENE_DURATIONS = {
  scene1: 4500,
  scene2: 7000,
  scene3: 8000,
  scene4: 8000,
  scene5: 8000,
};

const ACCENT_COLORS = [
  'rgba(15,184,102,0.15)',  // scene1 – green
  'rgba(15,184,102,0.10)',  // scene2 – green
  'rgba(13,207,207,0.10)',  // scene3 – cyan
  'rgba(239,68,68,0.12)',   // scene4 – red
  'rgba(16,185,129,0.10)',  // scene5 – emerald
];

export default function VideoTemplate() {
  const { currentScene } = useVideoPlayer({
    durations: SCENE_DURATIONS,
  });

  return (
    <div className="w-full h-screen overflow-hidden relative" style={{ backgroundColor: '#07100c' }}>

      {/* ── Layer 1: Circuit board texture (very subtle) ── */}
      <motion.div
        className="absolute inset-0 z-0"
        animate={{ opacity: currentScene === 0 ? 0.35 : 0.18 }}
        transition={{ duration: 2 }}
      >
        <img
          src={bgCircuit}
          alt=""
          className="w-full h-full object-cover"
          style={{ mixBlendMode: 'screen' }}
        />
      </motion.div>

      {/* ── Layer 2: Orb texture (very toned down, no lighten blend) ── */}
      <motion.div
        className="absolute inset-0 z-[1]"
        animate={{
          opacity: 0.07,
          rotate: currentScene * 12,
          scale: 1 + currentScene * 0.04,
        }}
        transition={{ duration: 5, ease: 'linear' }}
      >
        <img
          src={bgAbstractTech}
          alt=""
          className="w-full h-full object-cover"
          style={{ filter: `hue-rotate(${currentScene * 40}deg) saturate(0.6)` }}
        />
      </motion.div>

      {/* ── Layer 3: Animated circuit grid ── */}
      <div
        className="absolute inset-0 z-[2] pointer-events-none"
        style={{
          backgroundImage: `
            linear-gradient(rgba(15,184,102,0.04) 1px, transparent 1px),
            linear-gradient(90deg, rgba(15,184,102,0.04) 1px, transparent 1px)
          `,
          backgroundSize: '40px 40px',
        }}
      />

      {/* ── Layer 4: Per-scene colour bloom ── */}
      <motion.div
        className="absolute inset-0 z-[3] pointer-events-none"
        animate={{ backgroundColor: ACCENT_COLORS[currentScene] ?? ACCENT_COLORS[0] }}
        transition={{ duration: 1.2 }}
        style={{ background: `radial-gradient(ellipse at 50% 40%, ${ACCENT_COLORS[currentScene] ?? ACCENT_COLORS[0]}, transparent 70%)` }}
      />

      {/* ── Layer 5: Dark vignette to keep text legible ── */}
      <div
        className="absolute inset-0 z-[4] pointer-events-none"
        style={{
          background: 'radial-gradient(ellipse at 50% 50%, transparent 30%, rgba(7,16,12,0.75) 100%)',
        }}
      />

      {/* ── Floating drifting orbs (persistent midground) ── */}
      {[
        { size: 300, x: '10vw', y: '15vh', color: 'rgba(15,184,102,0.06)', dur: 8 },
        { size: 180, x: '80vw', y: '70vh', color: 'rgba(13,207,207,0.07)', dur: 11 },
        { size: 240, x: '65vw', y: '10vh', color: 'rgba(15,184,102,0.05)', dur: 13 },
      ].map((orb, i) => (
        <motion.div
          key={i}
          className="absolute rounded-full pointer-events-none z-[5]"
          style={{
            width: orb.size, height: orb.size,
            left: orb.x, top: orb.y,
            background: `radial-gradient(circle, ${orb.color}, transparent 70%)`,
            filter: 'blur(40px)',
          }}
          animate={{ y: [0, -18, 0], opacity: [0.6, 1, 0.6] }}
          transition={{ duration: orb.dur, repeat: Infinity, ease: 'easeInOut', delay: i * 2 }}
        />
      ))}

      {/* ── Scenes (foreground) ── */}
      <div className="absolute inset-0 z-10">
        <AnimatePresence mode="wait">
          {currentScene === 0 && <Scene1Hook key="scene1" />}
          {currentScene === 1 && <Scene2Home key="scene2" />}
          {currentScene === 2 && <Scene3Diagnose key="scene3" />}
          {currentScene === 3 && <Scene4Risk key="scene4" />}
          {currentScene === 4 && <Scene5Debug key="scene5" />}
        </AnimatePresence>
      </div>
    </div>
  );
}
