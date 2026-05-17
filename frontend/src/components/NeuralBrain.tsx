import { useCallback, useEffect, useRef } from "react";
import * as THREE from "three";
import type { OrbSceneAPI } from "./Orb";

// ── Types ──────────────────────────────────────────────────────────────────

interface BrainNode { id: string; label: string; cluster: string; size: number }
interface BrainEdge { source: string; target: string; weight: number }
interface GraphData { nodes: BrainNode[]; edges: BrainEdge[] }
interface SseEvent { event: string; id?: string; label?: string; cluster?: string; links?: string[]; timestamp?: string }

// ── Cluster config ─────────────────────────────────────────────────────────

const CLUSTER_COLORS: Record<string, number> = {
  "sap-fsm":     0x00aaff,
  "vde-dguv":    0xffaa00,
  "im-lernen":   0x00ffaa,
  "projekte":    0xff4466,
  "persoenlich": 0xcc88ff,
};

const CLUSTER_RADIUS_OFFSET: Record<string, number> = {
  "projekte": 0, "sap-fsm": 1.5, "vde-dguv": 1.5, "im-lernen": 3, "persoenlich": 3,
};

const CLUSTER_ANGLES: Record<string, [number, number]> = {
  "projekte":    [0,               Math.PI * 0.12],
  "sap-fsm":     [Math.PI * 0.28,  Math.PI * 0.32],
  "vde-dguv":    [-Math.PI * 0.28, Math.PI * 0.32],
  "im-lernen":   [Math.PI * 0.38,  Math.PI * 0.65],
  "persoenlich": [-Math.PI * 0.38, Math.PI * 0.65],
};

// ── Helpers ────────────────────────────────────────────────────────────────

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
  const phi = Math.max(0.06, Math.min(Math.PI - 0.06, basePhi + (((h >> 8) & 0xFF) / 127.5 - 1.0) * jitter * 0.65));
  const r = BASE_RADIUS + offset + (((h >> 16) & 0xFF) / 127.5 - 1.0) * 2;
  return new THREE.Vector3(r * Math.sin(phi) * Math.cos(theta), r * Math.cos(phi), r * Math.sin(phi) * Math.sin(theta));
}

function cappedEdges(edges: BrainEdge[], limit = 200): BrainEdge[] {
  if (edges.length <= limit) return edges;
  return [...edges].sort((a, b) => (b.weight ?? 1) - (a.weight ?? 1)).slice(0, limit);
}

function worldToScreen(pos: THREE.Vector3, camera: THREE.PerspectiveCamera, renderer: THREE.WebGLRenderer): { x: number; y: number } {
  const v = pos.clone().project(camera);
  const c = renderer.domElement;
  return { x: (v.x + 1) / 2 * c.clientWidth, y: (1 - v.y) / 2 * c.clientHeight };
}

function relativeTime(iso: string): string {
  const diff = Date.now() - new Date(iso).getTime();
  if (diff < 60000) return "gerade eben";
  if (diff < 3600000) return `vor ${Math.floor(diff / 60000)} Min`;
  if (diff < 86400000) return `vor ${Math.floor(diff / 3600000)} Std`;
  return `vor ${Math.floor(diff / 86400000)} Tagen`;
}

function makeEdgeMesh(src: THREE.Vector3, tgt: THREE.Vector3, cluster: string): THREE.Mesh {
  const color = CLUSTER_COLORS[cluster] ?? 0xffffff;
  const ctrl = src.clone().add(tgt).multiplyScalar(0.5).multiplyScalar(0.38);
  const curve = new THREE.QuadraticBezierCurve3(src.clone(), ctrl, tgt.clone());
  const geo = new THREE.TubeGeometry(curve, 24, 0.065, 4, false);
  const mat = new THREE.MeshBasicMaterial({
    color, transparent: true, opacity: 0,
    blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide,
  });
  return new THREE.Mesh(geo, mat);
}

function animateEdgeDraw(mesh: THREE.Mesh, targetOpacity: number, duration: number): void {
  const mat = mesh.material as THREE.MeshBasicMaterial;
  const geo = mesh.geometry;
  const total = geo.index ? geo.index.count : geo.getAttribute("position").count;
  const start = performance.now();
  const step = () => {
    const t = Math.min(1, (performance.now() - start) / duration);
    const ease = t < 0.5 ? 2 * t * t : -1 + (4 - 2 * t) * t;
    geo.setDrawRange(0, Math.floor(ease * total));
    mat.opacity = ease * targetOpacity;
    if (t < 1) requestAnimationFrame(step);
    else { geo.setDrawRange(0, Infinity); mat.opacity = targetOpacity; }
  };
  requestAnimationFrame(step);
}

function springScale(mesh: THREE.Mesh, delay = 0): void {
  const startTime = performance.now() + delay;
  const duration = 500;
  const step = () => {
    const elapsed = performance.now() - startTime;
    if (elapsed < 0) { requestAnimationFrame(step); return; }
    const t = Math.min(1, elapsed / duration);
    const s = t < 0.75 ? (t / 0.75) * 1.18 : 1.18 - 0.18 * ((t - 0.75) / 0.25);
    mesh.scale.setScalar(Math.max(0, s));
    if (t < 1) requestAnimationFrame(step);
    else mesh.scale.setScalar(1);
  };
  requestAnimationFrame(step);
}

// Tooltip cache for /api/knowledge/query results
const tooltipCache = new Map<string, string>();

async function fetchNodeSummary(label: string): Promise<string> {
  if (tooltipCache.has(label)) return tooltipCache.get(label)!;
  try {
    const res = await fetch("/api/knowledge/query", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question: label }),
    });
    const text = await res.text();
    const takeaway = text.match(/##\s*Key Takeaways[\s\S]*?[-•*]\s*(.+)/);
    const summary = takeaway ? takeaway[1].trim().slice(0, 140) : text.trim().slice(0, 140);
    tooltipCache.set(label, summary || "—");
    return tooltipCache.get(label)!;
  } catch {
    return "—";
  }
}

// ── Tooltip DOM ────────────────────────────────────────────────────────────

function createTooltipEl(): HTMLDivElement {
  const el = document.createElement("div");
  el.className = "brain-tooltip";
  document.body.appendChild(el);
  return el;
}

function updateTooltip(el: HTMLDivElement, node: BrainNode, x: number, y: number, summary: string): void {
  el.innerHTML = `<div class="brain-tooltip__label">${node.label}</div><div class="brain-tooltip__cluster">${node.cluster}</div><div class="brain-tooltip__summary">${summary}</div>`;
  el.style.left = `${x + 14}px`;
  el.style.top = `${y - 24}px`;
  el.classList.add("brain-tooltip--visible");
}

function hideTooltip(el: HTMLDivElement): void {
  el.classList.remove("brain-tooltip--visible");
}

// ── Core mount ─────────────────────────────────────────────────────────────

export type BrainMountOptions = { onStatsUpdate?: () => void };

export function mountBrainInScene(
  { scene, clock, camera, renderer }: OrbSceneAPI,
  opts: BrainMountOptions = {},
): () => void {
  let destroyed = false;

  // Lights
  const ambient = new THREE.AmbientLight(0x334466, 0.9);
  const fill = new THREE.PointLight(0x88bbff, 2.5, 180);
  fill.position.set(15, 25, 60);
  scene.add(ambient, fill);

  // Brain group (slow rotation)
  const brainGroup = new THREE.Group();
  scene.add(brainGroup);

  // Live state
  const nodeDataById = new Map<string, BrainNode>();
  const positionById = new Map<string, THREE.Vector3>();
  const meshById = new Map<string, THREE.Mesh>();
  const nodeMeshList: THREE.Mesh[] = [];
  const nodePhasesMap = new Map<string, number>();
  const edgeMeshList: THREE.Mesh[] = [];
  const edgeByNodeId = new Map<string, number[]>(); // nodeId → edge indices

  // Raycaster
  const raycaster = new THREE.Raycaster();
  raycaster.params.Points = { threshold: 1 };
  const mouse = new THREE.Vector2(-999, -999);
  let hoveredMeshRef: THREE.Mesh | null = null;
  let hoveredNodeRef: BrainNode | null = null;

  // Tooltip
  const tooltipEl = createTooltipEl();

  // Drift animation
  let animId: number;
  const tick = () => {
    if (destroyed) return;
    animId = requestAnimationFrame(tick);
    const t = clock.getElapsedTime();
    brainGroup.rotation.y = t * 0.11;
    brainGroup.rotation.x = Math.sin(t * 0.07) * 0.06;

    // Node drift
    nodeMeshList.forEach((mesh, i) => {
      const node = nodeMeshList[i];
      const id = [...meshById.entries()].find(([, m]) => m === node)?.[0];
      if (!id) return;
      const base = positionById.get(id);
      if (!base) return;
      const phase = nodePhasesMap.get(id) ?? 0;
      const drift = 1 + Math.sin(t * 0.75 + phase) * 0.018;
      mesh.position.copy(base).multiplyScalar(drift);
    });

    // Raycasting hover
    raycaster.setFromCamera(mouse, camera);
    const hits = raycaster.intersectObjects(nodeMeshList, false);
    const hit = (hits[0]?.object as THREE.Mesh | undefined) ?? null;

    if (hit !== hoveredMeshRef) {
      // un-hover previous
      if (hoveredMeshRef) {
        hoveredMeshRef.scale.setScalar(1);
        const prevId = [...meshById.entries()].find(([, m]) => m === hoveredMeshRef)?.[0];
        if (prevId) {
          (edgeByNodeId.get(prevId) ?? []).forEach(i => {
            (edgeMeshList[i].material as THREE.MeshBasicMaterial).opacity = 0.15;
          });
        }
        hideTooltip(tooltipEl);
      }
      hoveredMeshRef = hit;
      hoveredNodeRef = null;

      if (hit) {
        hit.scale.setScalar(1.4);
        const nodeId = [...meshById.entries()].find(([, m]) => m === hit)?.[0];
        if (nodeId) {
          hoveredNodeRef = nodeDataById.get(nodeId) ?? null;
          (edgeByNodeId.get(nodeId) ?? []).forEach(i => {
            (edgeMeshList[i].material as THREE.MeshBasicMaterial).opacity = 0.6;
          });
          if (hoveredNodeRef) {
            const worldPos = new THREE.Vector3();
            hit.getWorldPosition(worldPos);
            const sp = worldToScreen(worldPos, camera, renderer);
            updateTooltip(tooltipEl, hoveredNodeRef, sp.x, sp.y, tooltipCache.get(hoveredNodeRef.label) ?? "...");
            fetchNodeSummary(hoveredNodeRef.label).then(s => {
              if (hoveredNodeRef && tooltipEl.classList.contains("brain-tooltip--visible")) {
                const wPos = new THREE.Vector3();
                hit.getWorldPosition(wPos);
                const sp2 = worldToScreen(wPos, camera, renderer);
                updateTooltip(tooltipEl, hoveredNodeRef, sp2.x, sp2.y, s);
              }
            });
          }
        }
      }
    } else if (hoveredMeshRef && hoveredNodeRef) {
      // Update tooltip position as node drifts
      const worldPos = new THREE.Vector3();
      hoveredMeshRef.getWorldPosition(worldPos);
      const sp = worldToScreen(worldPos, camera, renderer);
      tooltipEl.style.left = `${sp.x + 14}px`;
      tooltipEl.style.top = `${sp.y - 24}px`;
    }
  };

  // ── Build graph from data ──────────────────────────────────────────────

  function addNode(node: BrainNode, delay = 0, pulse = false): void {
    if (meshById.has(node.id)) return;
    const pos = nodePosition(node.id, node.cluster);
    positionById.set(node.id, pos);
    nodeDataById.set(node.id, node);
    nodePhasesMap.set(node.id, (hashStr(node.id + "~phase") % 6284) / 1000);

    const nodeR = 0.42 + (node.size ?? 1) * 0.2;
    const color = CLUSTER_COLORS[node.cluster] ?? 0xffffff;
    const geo = new THREE.SphereGeometry(nodeR, 10, 8);
    const mat = new THREE.MeshStandardMaterial({
      color, emissive: new THREE.Color(color),
      emissiveIntensity: pulse ? 2.0 : 0.6,
      roughness: 0.28, metalness: 0.5,
    });
    const mesh = new THREE.Mesh(geo, mat);
    mesh.position.copy(pos);
    mesh.scale.setScalar(0);
    brainGroup.add(mesh);
    nodeMeshList.push(mesh);
    meshById.set(node.id, mesh);

    springScale(mesh, delay);

    if (pulse) {
      // Decay emissive from 2.0 → 0.6 over 1s
      const start = performance.now() + delay + 200;
      const decay = () => {
        const t = Math.min(1, (performance.now() - start) / 1000);
        mat.emissiveIntensity = 2.0 - 1.4 * t;
        if (t < 1) requestAnimationFrame(decay);
        else mat.emissiveIntensity = 0.6;
      };
      requestAnimationFrame(decay);
    }
  }

  function addEdge(edge: BrainEdge, animated = false): void {
    const src = positionById.get(edge.source);
    const tgt = positionById.get(edge.target);
    if (!src || !tgt) return;
    const srcNode = nodeDataById.get(edge.source);
    const mesh = makeEdgeMesh(src, tgt, srcNode?.cluster ?? "projekte");
    brainGroup.add(mesh);
    const idx = edgeMeshList.length;
    edgeMeshList.push(mesh);

    // Edge connectivity map
    [edge.source, edge.target].forEach(id => {
      if (!edgeByNodeId.has(id)) edgeByNodeId.set(id, []);
      edgeByNodeId.get(id)!.push(idx);
    });

    if (animated) {
      animateEdgeDraw(mesh, 0.15, 600);
    } else {
      (mesh.material as THREE.MeshBasicMaterial).opacity = 0.15;
    }
  }

  function buildGraph(data: GraphData): void {
    const edges = cappedEdges(data.edges);
    data.nodes.forEach((n, i) => addNode(n, i * 30));
    // Edges after all node positions are known
    setTimeout(() => {
      edges.forEach(e => addEdge(e, false));
      tick();
    }, data.nodes.length * 30 + 100);
  }

  // ── Fetch graph ────────────────────────────────────────────────────────

  fetch("/api/knowledge/graph")
    .then(r => r.json())
    .then((data: GraphData) => {
      if (!destroyed) buildGraph(data);
    })
    .catch(() => {
      // Backend not running — render nothing, SSE will populate
      if (!destroyed) tick();
    });

  // ── SSE subscription ───────────────────────────────────────────────────

  let sse: EventSource | null = null;

  function connectSSE(): void {
    sse = new EventSource("/api/knowledge/graph/events");
    sse.onmessage = (e: MessageEvent) => {
      if (destroyed) return;
      let event: SseEvent;
      try { event = JSON.parse(e.data as string) as SseEvent; } catch { return; }
      if (event.event !== "node_added") return;

      const newNode: BrainNode = {
        id: event.id ?? "",
        label: event.label ?? event.id ?? "",
        cluster: event.cluster ?? "projekte",
        size: 1,
      };
      addNode(newNode, 0, true);

      // Draw edges to linked nodes after node materializes
      setTimeout(() => {
        (event.links ?? []).forEach(targetId => {
          if (positionById.has(targetId)) {
            addEdge({ source: newNode.id, target: targetId, weight: 1 }, true);
          }
        });
      }, 300);

      opts.onStatsUpdate?.();
    };
    sse.onerror = () => {
      sse?.close();
      if (!destroyed) setTimeout(connectSSE, 5000);
    };
  }
  connectSSE();

  // ── Mouse listeners ────────────────────────────────────────────────────

  const canvas = renderer.domElement;
  const onMouseMove = (e: MouseEvent) => {
    const rect = canvas.getBoundingClientRect();
    mouse.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
    mouse.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
  };
  const onMouseLeave = () => { mouse.set(-999, -999); };
  canvas.addEventListener("mousemove", onMouseMove);
  canvas.addEventListener("mouseleave", onMouseLeave);

  // ── Cleanup ────────────────────────────────────────────────────────────

  return () => {
    destroyed = true;
    cancelAnimationFrame(animId);
    sse?.close();
    canvas.removeEventListener("mousemove", onMouseMove);
    canvas.removeEventListener("mouseleave", onMouseLeave);
    tooltipEl.remove();
    scene.remove(ambient, fill, brainGroup);
    nodeMeshList.forEach(m => { m.geometry.dispose(); (m.material as THREE.Material).dispose(); });
    edgeMeshList.forEach(m => { m.geometry.dispose(); (m.material as THREE.Material).dispose(); });
  };
}

// ── Hook ──────────────────────────────────────────────────────────────────

export function useNeuralBrain(onStatsUpdate?: () => void): (api: OrbSceneAPI) => () => void {
  const cbRef = useRef(onStatsUpdate);
  useEffect(() => { cbRef.current = onStatsUpdate; }, [onStatsUpdate]);
  return useCallback((api: OrbSceneAPI) => mountBrainInScene(api, { onStatsUpdate: () => cbRef.current?.() }), []);
}
