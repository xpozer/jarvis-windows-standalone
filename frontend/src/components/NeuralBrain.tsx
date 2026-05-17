import { useCallback } from "react";
import * as THREE from "three";
import type { OrbSceneAPI } from "./Orb";

// ── Cluster config ─────────────────────────────────────────────────────────

const CLUSTER_COLORS: Record<string, number> = {
  "sap-fsm":     0x00aaff,
  "vde-dguv":    0xffaa00,
  "im-lernen":   0x00ffaa,
  "projekte":    0xff4466,
  "persoenlich": 0xcc88ff,
};

// Cluster offsets (how far outside orb shell per cluster)
const CLUSTER_RADIUS_OFFSET: Record<string, number> = {
  "projekte":    0,
  "sap-fsm":     1.5,
  "vde-dguv":    1.5,
  "im-lernen":   3,
  "persoenlich": 3,
};

// [theta (azimuth, radians), phi (polar from +y, radians)]
// Top / upper-right / upper-left / lower-right / lower-left
const CLUSTER_ANGLES: Record<string, [number, number]> = {
  "projekte":    [0,                  Math.PI * 0.12],
  "sap-fsm":     [Math.PI * 0.28,    Math.PI * 0.32],
  "vde-dguv":    [-Math.PI * 0.28,   Math.PI * 0.32],
  "im-lernen":   [Math.PI * 0.38,    Math.PI * 0.65],
  "persoenlich": [-Math.PI * 0.38,   Math.PI * 0.65],
};

// ── Mock data ──────────────────────────────────────────────────────────────

interface BrainNode { id: string; cluster: string; size: number }
interface BrainEdge { source: string; target: string }

const MOCK_NODES: BrainNode[] = [
  { id: "jarvis-core",          cluster: "projekte",    size: 3 },
  { id: "orb-frontend",         cluster: "projekte",    size: 2 },
  { id: "knowledge-wiki",       cluster: "projekte",    size: 2 },
  { id: "sap-pm-grundlagen",    cluster: "sap-fsm",     size: 2 },
  { id: "fsm-workflow",         cluster: "sap-fsm",     size: 1 },
  { id: "vde-0100",             cluster: "vde-dguv",    size: 2 },
  { id: "dguv-v3",              cluster: "vde-dguv",    size: 1 },
  { id: "industriemeister-bwl", cluster: "im-lernen",   size: 2 },
  { id: "mikp-formeln",         cluster: "im-lernen",   size: 1 },
  { id: "zib-qualitaet",        cluster: "im-lernen",   size: 1 },
  { id: "workflows-daily",      cluster: "persoenlich", size: 2 },
  { id: "praeferenzen",         cluster: "persoenlich", size: 1 },
];

const MOCK_EDGES: BrainEdge[] = [
  { source: "jarvis-core",          target: "orb-frontend" },
  { source: "jarvis-core",          target: "knowledge-wiki" },
  { source: "jarvis-core",          target: "workflows-daily" },
  { source: "jarvis-core",          target: "sap-pm-grundlagen" },
  { source: "orb-frontend",         target: "knowledge-wiki" },
  { source: "sap-pm-grundlagen",    target: "fsm-workflow" },
  { source: "vde-0100",             target: "dguv-v3" },
  { source: "vde-0100",             target: "sap-pm-grundlagen" },
  { source: "industriemeister-bwl", target: "mikp-formeln" },
  { source: "industriemeister-bwl", target: "zib-qualitaet" },
  { source: "workflows-daily",      target: "praeferenzen" },
  { source: "workflows-daily",      target: "jarvis-core" },
  { source: "knowledge-wiki",       target: "vde-0100" },
  { source: "knowledge-wiki",       target: "industriemeister-bwl" },
  { source: "mikp-formeln",         target: "zib-qualitaet" },
  { source: "fsm-workflow",         target: "vde-0100" },
  { source: "praeferenzen",         target: "workflows-daily" },
  { source: "orb-frontend",         target: "jarvis-core" },
];

// ── Position helpers ───────────────────────────────────────────────────────

function hashStr(s: string): number {
  let h = 0x811c9dc5;
  for (let i = 0; i < s.length; i++) {
    h ^= s.charCodeAt(i);
    h = Math.imul(h, 0x01000193) | 0;
  }
  return h >>> 0;
}

function nodePosition(id: string, cluster: string): THREE.Vector3 {
  const BASE_RADIUS = 29;
  const offset = CLUSTER_RADIUS_OFFSET[cluster] ?? 0;
  const [baseTheta, basePhi] = CLUSTER_ANGLES[cluster] ?? [0, Math.PI / 2];
  const h = hashStr(id);
  const jitter = 0.32;
  const theta = baseTheta + ((h & 0xFF) / 127.5 - 1.0) * jitter;
  const phi = Math.max(0.06, Math.min(Math.PI - 0.06,
    basePhi + (((h >> 8) & 0xFF) / 127.5 - 1.0) * jitter * 0.65,
  ));
  const r = BASE_RADIUS + offset + (((h >> 16) & 0xFF) / 127.5 - 1.0) * 2;
  return new THREE.Vector3(
    r * Math.sin(phi) * Math.cos(theta),
    r * Math.cos(phi),
    r * Math.sin(phi) * Math.sin(theta),
  );
}

// ── Core mount function ────────────────────────────────────────────────────

export function mountBrainInScene({ scene, clock }: OrbSceneAPI): () => void {
  // Lights — MeshStandardMaterial needs them; PointsMaterial/LineBasicMaterial ignores them
  const ambient = new THREE.AmbientLight(0x334466, 0.9);
  const fill = new THREE.PointLight(0x88bbff, 2.5, 180);
  fill.position.set(15, 25, 60);
  scene.add(ambient, fill);

  // Shared group — slow rotation so brain follows orb's general motion feel
  const brainGroup = new THREE.Group();
  scene.add(brainGroup);

  // Pre-compute world positions
  const positions = new Map<string, THREE.Vector3>();
  MOCK_NODES.forEach(n => positions.set(n.id, nodePosition(n.id, n.cluster)));

  // Node meshes
  const nodeMeshes: THREE.Mesh[] = [];
  const basePositions: THREE.Vector3[] = [];
  const phases: number[] = [];

  MOCK_NODES.forEach((node, idx) => {
    const pos = positions.get(node.id)!;
    const nodeR = 0.42 + node.size * 0.2;
    const color = CLUSTER_COLORS[node.cluster] ?? 0xffffff;

    const geo = new THREE.SphereGeometry(nodeR, 10, 8);
    const mat = new THREE.MeshStandardMaterial({
      color,
      emissive: new THREE.Color(color),
      emissiveIntensity: 0.6,
      roughness: 0.28,
      metalness: 0.5,
    });
    const mesh = new THREE.Mesh(geo, mat);
    mesh.position.copy(pos);
    mesh.scale.setScalar(0);
    brainGroup.add(mesh);
    nodeMeshes.push(mesh);
    basePositions.push(pos.clone());
    phases.push((hashStr(node.id + "~phase") % 6284) / 1000);

    // Stagger materialize: scale 0 → 1.18 → 1 (spring overshoot)
    const delay = idx * 30;
    const startTime = performance.now() + delay;
    const duration = 500;
    const spring = () => {
      const elapsed = performance.now() - startTime;
      if (elapsed < 0) { requestAnimationFrame(spring); return; }
      const t = Math.min(1, elapsed / duration);
      const s = t < 0.75
        ? (t / 0.75) * 1.18
        : 1.18 - 0.18 * ((t - 0.75) / 0.25);
      mesh.scale.setScalar(Math.max(0, s));
      if (t < 1) requestAnimationFrame(spring);
      else mesh.scale.setScalar(1);
    };
    requestAnimationFrame(spring);
  });

  // Edge tubes
  const edgeMeshes: THREE.Mesh[] = [];
  MOCK_EDGES.forEach(edge => {
    const src = positions.get(edge.source);
    const tgt = positions.get(edge.target);
    if (!src || !tgt) return;
    const srcNode = MOCK_NODES.find(n => n.id === edge.source);
    const color = CLUSTER_COLORS[srcNode?.cluster ?? "projekte"] ?? 0xffffff;
    // Control point: midpoint pulled 62% toward orb center → inward arc
    const ctrl = src.clone().add(tgt).multiplyScalar(0.5).multiplyScalar(0.38);
    const curve = new THREE.QuadraticBezierCurve3(src.clone(), ctrl, tgt.clone());
    const geo = new THREE.TubeGeometry(curve, 24, 0.065, 4, false);
    const mat = new THREE.MeshBasicMaterial({
      color,
      transparent: true,
      opacity: 0.15,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
      side: THREE.DoubleSide,
    });
    const mesh = new THREE.Mesh(geo, mat);
    brainGroup.add(mesh);
    edgeMeshes.push(mesh);
  });

  // Idle drift + group rotation loop
  let animId: number;
  const tick = () => {
    animId = requestAnimationFrame(tick);
    const t = clock.getElapsedTime();
    // Slow group rotation mirrors the orb's general spin feel
    brainGroup.rotation.y = t * 0.11;
    brainGroup.rotation.x = Math.sin(t * 0.07) * 0.06;
    // Per-node breathing drift ±2%
    nodeMeshes.forEach((mesh, i) => {
      const drift = 1 + Math.sin(t * 0.75 + phases[i]) * 0.018;
      mesh.position.copy(basePositions[i]).multiplyScalar(drift);
    });
  };
  tick();

  return () => {
    cancelAnimationFrame(animId);
    scene.remove(ambient, fill, brainGroup);
    nodeMeshes.forEach(m => { m.geometry.dispose(); (m.material as THREE.Material).dispose(); });
    edgeMeshes.forEach(m => { m.geometry.dispose(); (m.material as THREE.Material).dispose(); });
  };
}

// ── Hook ──────────────────────────────────────────────────────────────────

export function useNeuralBrain(): (api: OrbSceneAPI) => () => void {
  return useCallback((api: OrbSceneAPI) => mountBrainInScene(api), []);
}
