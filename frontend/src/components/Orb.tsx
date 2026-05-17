import { useEffect, useRef } from "react";
import * as THREE from "three";

export type OrbSceneAPI = { scene: THREE.Scene; clock: THREE.Clock; camera: THREE.PerspectiveCamera; renderer: THREE.WebGLRenderer };
export type OrbState = "idle" | "listening" | "thinking" | "speaking" | "error";
export type OrbEventSignal = {
  kind: string;
  label?: string;
  detail?: string;
  intensity?: number;
  nonce: number;
};

interface OrbProps {
  state: OrbState;
  heatmapActive?: boolean;
  typingActivity?: number;
  eventSignal?: OrbEventSignal | null;
  onNodeClick?: (nodeId: number, state: OrbState) => void;
  onSceneReady?: (api: OrbSceneAPI) => () => void;
}

export function Orb({ state, onSceneReady }: OrbProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const stateRef = useRef<OrbState>(state);

  useEffect(() => {
    stateRef.current = state;
  }, [state]);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    let destroyed = false;
    const particleCount = 2000;
    const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
    renderer.setPixelRatio(window.devicePixelRatio);
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.setClearColor(0x050508, 1);

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 1, 1000);
    camera.position.z = 80;

    const particleGeometry = new THREE.BufferGeometry();
    const particlePositions = new Float32Array(particleCount * 3);
    const particleVelocities = new Float32Array(particleCount * 3);
    const particlePhases = new Float32Array(particleCount);

    for (let i = 0; i < particleCount; i += 1) {
      const theta = Math.random() * Math.PI * 2;
      const phi = Math.acos(2 * Math.random() - 1);
      const radius = Math.pow(Math.random(), 0.5) * 25;
      particlePositions[i * 3] = radius * Math.sin(phi) * Math.cos(theta);
      particlePositions[i * 3 + 1] = radius * Math.sin(phi) * Math.sin(theta);
      particlePositions[i * 3 + 2] = radius * Math.cos(phi);
      particlePhases[i] = Math.random() * 1000;
    }

    particleGeometry.setAttribute("position", new THREE.BufferAttribute(particlePositions, 3));

    const particleMaterial = new THREE.PointsMaterial({
      color: 0x4ca8e8,
      size: 0.4,
      transparent: true,
      opacity: 0.6,
      sizeAttenuation: true,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
    });
    const particles = new THREE.Points(particleGeometry, particleMaterial);
    scene.add(particles);

    const maxLines = 8000;
    const linePositions = new Float32Array(maxLines * 6);
    const lineGeometry = new THREE.BufferGeometry();
    lineGeometry.setAttribute("position", new THREE.BufferAttribute(linePositions, 3));
    lineGeometry.setDrawRange(0, 0);
    const lineMaterial = new THREE.LineBasicMaterial({
      color: 0x4ca8e8,
      transparent: true,
      opacity: 0,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
    });
    const lines = new THREE.LineSegments(lineGeometry, lineMaterial);
    scene.add(lines);

    const maxElectrons = 200;
    const electronGeometry = new THREE.BufferGeometry();
    const electronPositions = new Float32Array(maxElectrons * 3);
    electronGeometry.setAttribute("position", new THREE.BufferAttribute(electronPositions, 3));
    electronGeometry.setDrawRange(0, 0);
    const electronMaterial = new THREE.PointsMaterial({
      color: 0xffffff,
      size: 0.8,
      transparent: true,
      opacity: 1,
      sizeAttenuation: true,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
    });
    const electrons = new THREE.Points(electronGeometry, electronMaterial);
    scene.add(electrons);

    type Connection = { x1: number; y1: number; z1: number; x2: number; y2: number; z2: number };
    type Electron = Connection & { t: number; speed: number };

    let activeConnections: Connection[] = [];
    const activeElectrons: Electron[] = [];

    let targetRadius = 25;
    let currentRadius = 25;
    let targetSpeed = 0.3;
    let currentSpeed = 0.3;
    let targetBrightness = 0.6;
    let currentBrightness = 0.6;
    let targetSize = 0.4;
    let currentSize = 0.4;
    let targetLineAmount = 0;
    let lineAmount = 0;
    let targetElectronRate = 0;
    let electronSpawnRate = 0;
    let lastElectronSpawn = 0;

    let spinX = 0;
    let spinY = 0;
    let spinZ = 0;
    let transitionEnergy = 0;
    let lastState: OrbState = stateRef.current;
    let cloudZ = 0;
    let cloudZVelocity = 0;

    const clock = new THREE.Clock();

    function animate() {
      if (destroyed) return;
      requestAnimationFrame(animate);
      const elapsed = clock.getElapsedTime();
      const currentState = stateRef.current;

      switch (currentState) {
        case "idle":
          targetRadius = 28;
          targetSpeed = 0.2;
          targetBrightness = 0.5;
          targetSize = 0.35;
          targetLineAmount = 0.15;
          targetElectronRate = 0;
          break;
        case "listening":
          targetRadius = 22;
          targetSpeed = 0.3;
          targetBrightness = 0.65;
          targetSize = 0.4;
          targetLineAmount = 0.4;
          targetElectronRate = 0;
          break;
        case "thinking":
          targetRadius = 16;
          targetSpeed = 0.5;
          targetBrightness = 0.7;
          targetSize = 0.3;
          targetLineAmount = 1;
          targetElectronRate = 0.015;
          break;
        case "speaking":
          targetRadius = 18;
          targetSpeed = 0.2;
          targetBrightness = 0.7;
          targetSize = 0.4;
          targetLineAmount = 0.8;
          targetElectronRate = 0;
          break;
        case "error":
          targetRadius = 20;
          targetSpeed = 0.12;
          targetBrightness = 0.55;
          targetSize = 0.36;
          targetLineAmount = 0.2;
          targetElectronRate = 0;
          break;
      }

      currentRadius += (targetRadius - currentRadius) * 0.02;
      currentSpeed += (targetSpeed - currentSpeed) * 0.02;
      currentBrightness += (targetBrightness - currentBrightness) * 0.02;
      currentSize += (targetSize - currentSize) * 0.02;
      lineAmount += (targetLineAmount - lineAmount) * 0.02;
      electronSpawnRate += (targetElectronRate - electronSpawnRate) * 0.02;

      if (currentState !== lastState) {
        transitionEnergy = 1;
        lastState = currentState;
      }
      transitionEnergy *= 0.985;
      if (transitionEnergy > 0.05) {
        spinX += transitionEnergy * 0.012 * Math.sin(elapsed * 1.7);
        spinY += transitionEnergy * 0.015;
        spinZ += transitionEnergy * 0.008 * Math.cos(elapsed * 1.3);
      }

      const zTarget = currentState === "thinking"
        ? Math.sin(elapsed * 0.3) * 15 + Math.sin(elapsed * 0.9) * 6
        : Math.sin(elapsed * 0.12) * 8;
      cloudZVelocity += (zTarget - cloudZ) * 0.008;
      cloudZVelocity *= 0.94;
      cloudZ += cloudZVelocity;

      particles.rotation.set(spinX, spinY, spinZ);
      particles.position.z = cloudZ;
      lines.rotation.set(spinX, spinY, spinZ);
      lines.position.z = cloudZ;

      const particleAttribute = particleGeometry.getAttribute("position") as THREE.BufferAttribute;
      const positions = particleAttribute.array as Float32Array;

      for (let i = 0; i < particleCount; i += 1) {
        const index = i * 3;
        const x = positions[index];
        const y = positions[index + 1];
        const z = positions[index + 2];
        const phase = particlePhases[i];

        particleVelocities[index] += Math.sin(elapsed * 0.05 + phase) * 0.001 * currentSpeed;
        particleVelocities[index + 1] += Math.cos(elapsed * 0.06 + phase * 1.3) * 0.001 * currentSpeed;
        particleVelocities[index + 2] += Math.sin(elapsed * 0.055 + phase * 0.7) * 0.001 * currentSpeed;

        const distance = Math.sqrt(x * x + y * y + z * z) || 0.01;
        const pull = Math.max(0, distance - currentRadius) * 0.002 + 0.0003;
        particleVelocities[index] -= (x / distance) * pull;
        particleVelocities[index + 1] -= (y / distance) * pull;
        particleVelocities[index + 2] -= (z / distance) * pull;

        particleVelocities[index] *= 0.992;
        particleVelocities[index + 1] *= 0.992;
        particleVelocities[index + 2] *= 0.992;
        positions[index] += particleVelocities[index];
        positions[index + 1] += particleVelocities[index + 1];
        positions[index + 2] += particleVelocities[index + 2];
      }
      particleAttribute.needsUpdate = true;

      if (lineAmount > 0.01) {
        const lineAttribute = lineGeometry.getAttribute("position") as THREE.BufferAttribute;
        const lineArray = lineAttribute.array as Float32Array;
        let lineCount = 0;
        const maxDistanceSquared = 64;
        const step = Math.max(1, Math.floor(particleCount / 600));

        for (let i = 0; i < particleCount && lineCount < maxLines; i += step) {
          const i3 = i * 3;
          const x1 = positions[i3];
          const y1 = positions[i3 + 1];
          const z1 = positions[i3 + 2];
          for (let j = i + step; j < particleCount && lineCount < maxLines; j += step) {
            const j3 = j * 3;
            const dx = positions[j3] - x1;
            const dy = positions[j3 + 1] - y1;
            const dz = positions[j3 + 2] - z1;
            if (dx * dx + dy * dy + dz * dz < maxDistanceSquared) {
              const lineIndex = lineCount * 6;
              lineArray[lineIndex] = x1;
              lineArray[lineIndex + 1] = y1;
              lineArray[lineIndex + 2] = z1;
              lineArray[lineIndex + 3] = positions[j3];
              lineArray[lineIndex + 4] = positions[j3 + 1];
              lineArray[lineIndex + 5] = positions[j3 + 2];
              lineCount += 1;
            }
          }
        }

        lineGeometry.setDrawRange(0, lineCount * 2);
        lineAttribute.needsUpdate = true;
        lineMaterial.opacity = lineAmount * 0.12;
        activeConnections = [];
        for (let i = 0; i < Math.min(lineCount, 500); i += 1) {
          const index = i * 6;
          activeConnections.push({
            x1: lineArray[index],
            y1: lineArray[index + 1],
            z1: lineArray[index + 2],
            x2: lineArray[index + 3],
            y2: lineArray[index + 4],
            z2: lineArray[index + 5],
          });
        }
      } else {
        lineGeometry.setDrawRange(0, 0);
        activeConnections = [];
      }

      if (activeConnections.length > 0 && electronSpawnRate > 0.005 && activeElectrons.length < 3 && elapsed - lastElectronSpawn > 1) {
        const connection = activeConnections[Math.floor(Math.random() * activeConnections.length)];
        activeElectrons.push({ ...connection, t: 0, speed: 0.003 + Math.random() * 0.003 });
        lastElectronSpawn = elapsed;
      }

      const electronAttribute = electronGeometry.getAttribute("position") as THREE.BufferAttribute;
      const electronArray = electronAttribute.array as Float32Array;
      let aliveElectrons = 0;
      for (let i = activeElectrons.length - 1; i >= 0; i -= 1) {
        const electron = activeElectrons[i];
        electron.t += electron.speed;
        if (electron.t >= 1) {
          activeElectrons.splice(i, 1);
          continue;
        }
        const index = aliveElectrons * 3;
        electronArray[index] = electron.x1 + (electron.x2 - electron.x1) * electron.t;
        electronArray[index + 1] = electron.y1 + (electron.y2 - electron.y1) * electron.t;
        electronArray[index + 2] = electron.z1 + (electron.z2 - electron.z1) * electron.t;
        aliveElectrons += 1;
      }
      electronGeometry.setDrawRange(0, aliveElectrons);
      electronAttribute.needsUpdate = true;
      electrons.rotation.set(spinX, spinY, spinZ);
      electrons.position.z = cloudZ;

      particleMaterial.opacity = currentBrightness;
      particleMaterial.size = currentSize;
      const targetColor = currentState === "thinking"
        ? 0x6ec4ff
        : currentState === "speaking"
          ? 0x5ab8f0
          : currentState === "error"
            ? 0xff5577
            : 0x4ca8e8;
      particleMaterial.color.lerp(new THREE.Color(targetColor), 0.015);
      lineMaterial.color.lerp(new THREE.Color(targetColor), 0.015);

      camera.position.x = Math.sin(elapsed * 0.02) * 5;
      camera.position.y = Math.cos(elapsed * 0.03) * 3;
      camera.lookAt(0, 0, cloudZ * 0.2);
      renderer.render(scene, camera);
    }

    function onResize() {
      camera.aspect = window.innerWidth / window.innerHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(window.innerWidth, window.innerHeight);
    }

    let brainCleanup: (() => void) | undefined;
    if (onSceneReady) {
      brainCleanup = onSceneReady({ scene, clock, camera, renderer });
    }

    window.addEventListener("resize", onResize);
    animate();

    return () => {
      destroyed = true;
      brainCleanup?.();
      window.removeEventListener("resize", onResize);
      particleGeometry.dispose();
      particleMaterial.dispose();
      lineGeometry.dispose();
      lineMaterial.dispose();
      electronGeometry.dispose();
      electronMaterial.dispose();
      renderer.dispose();
    };
  }, []);

  return <canvas ref={canvasRef} aria-label="Jarvis orb" />;
}
