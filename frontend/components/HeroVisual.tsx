"use client";

import { Suspense, useRef, useState } from "react";
import { Canvas, useFrame } from "@react-three/fiber";
import type { Mesh } from "three";

function DataCore() {
  const mesh = useRef<Mesh>(null);

  useFrame((state) => {
    if (!mesh.current) return;
    mesh.current.rotation.x = state.clock.elapsedTime * 0.28;
    mesh.current.rotation.y = state.clock.elapsedTime * 0.34;
  });

  return (
    <group>
      <mesh ref={mesh}>
        <boxGeometry args={[1.7, 1.7, 1.7, 8, 8, 8]} />
        <meshStandardMaterial color="#6ee7b7" roughness={0.35} metalness={0.38} transparent opacity={0.42} />
      </mesh>
      <mesh rotation={[0.6, 0.4, 0.2]}>
        <torusGeometry args={[1.75, 0.015, 16, 120]} />
        <meshStandardMaterial color="#67e8f9" emissive="#123047" />
      </mesh>
      <mesh rotation={[1.1, -0.5, 0.1]}>
        <torusGeometry args={[2.1, 0.012, 16, 120]} />
        <meshStandardMaterial color="#f8d477" emissive="#4f3d12" />
      </mesh>
    </group>
  );
}

function Scene() {
  return (
    <>
      <ambientLight intensity={1.25} />
      <directionalLight position={[3, 5, 4]} intensity={2.2} />
      <pointLight position={[-3, -2, 2]} color="#67e8f9" intensity={5} />
      <DataCore />
    </>
  );
}

function Fallback() {
  return (
    <div className="flex h-full min-h-[360px] items-center justify-center rounded-[2rem] bg-slate-950/60">
      <div className="grid gap-4 text-center">
        <div className="mx-auto h-28 w-28 rounded-3xl border border-mint/40 bg-mint/15 shadow-glow" />
        <p className="text-sm text-slate-300">Financial intelligence preview</p>
      </div>
    </div>
  );
}

export function HeroVisual() {
  const [failed, setFailed] = useState(false);

  if (failed) return <Fallback />;

  return (
    <div className="glass relative min-h-[420px] overflow-hidden rounded-[2rem] p-5 shadow-card">
      <div className="absolute inset-0 bg-[radial-gradient(circle_at_50%_35%,rgba(103,232,249,.24),transparent_34rem)]" />
      <div className="absolute left-6 top-6 z-10 rounded-2xl border border-white/12 bg-black/30 px-4 py-3 backdrop-blur">
        <p className="text-xs uppercase tracking-[0.2em] text-slate-400">Profit score</p>
        <p className="mt-1 text-3xl font-bold text-mint">82/100</p>
      </div>
      <div className="absolute right-6 top-20 z-10 rounded-2xl border border-white/12 bg-black/30 px-4 py-3 backdrop-blur">
        <p className="text-xs uppercase tracking-[0.2em] text-slate-400">Cash risk</p>
        <p className="mt-1 text-xl font-bold text-gold">Medium</p>
      </div>
      <div className="absolute bottom-7 left-6 right-6 z-10 grid gap-3 sm:grid-cols-2">
        <div className="rounded-2xl border border-white/12 bg-black/35 p-4 backdrop-blur">
          <p className="text-sm text-slate-300">Expense leak</p>
          <p className="mt-1 text-lg font-semibold text-white">Admin costs +14%</p>
        </div>
        <div className="rounded-2xl border border-white/12 bg-black/35 p-4 backdrop-blur">
          <p className="text-sm text-slate-300">Recommendation</p>
          <p className="mt-1 text-lg font-semibold text-white">Save ₹2.4L/year</p>
        </div>
      </div>
      <Suspense fallback={<Fallback />}>
        <Canvas
          camera={{ position: [0, 0, 5], fov: 46 }}
          dpr={[1, 1.6]}
          onCreated={({ gl }) => {
            gl.setClearColor("#050911", 0);
          }}
          onError={() => setFailed(true)}
        >
          <Scene />
        </Canvas>
      </Suspense>
    </div>
  );
}
