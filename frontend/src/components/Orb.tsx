import { useEffect, useRef, useState, useCallback } from "react";
import * as THREE from "three";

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
  typingActivity?: number; // 0-1, driven by InputBar
  eventSignal?: OrbEventSignal | null;
  onNodeClick?: (nodeId: number, state: OrbState) => void;
}

const NEURAL_CONTENT: Record<OrbState, Array<{ label: string; desc: string; active: number; conn: number; energy: number }>> = {
  idle: [
    { label: "Ruhepotenzial", desc: "Neuron hält Basismembranspannung.\nKeine aktive Signalübertragung.", active: 15, conn: 8, energy: 12 },
    { label: "Hintergrundtakt", desc: "Langwelliger Sync-Puls läuft\ndurch Ruhezustandscluster.", active: 22, conn: 14, energy: 18 },
    { label: "Speicher-Refresh", desc: "Kurzzeitspeicher wird zyklisch\ndurchlaufen und stabilisiert.", active: 30, conn: 20, energy: 25 },
    { label: "Thermisches Rauschen", desc: "Stochastische Grundaktivität\nohne semantischen Inhalt.", active: 8, conn: 5, energy: 9 },
  ],
  listening: [
    { label: "Auditory Cortex", desc: "Akustisches Signal wird in\nFrequenzbänder zerlegt.", active: 68, conn: 52, energy: 61 },
    { label: "Sprachfilter aktiv", desc: "Wortsegmentierung läuft.\nSignal/Rausch-Trennung aktiv.", active: 74, conn: 60, energy: 70 },
    { label: "Kontext-Matching", desc: "Eingehende Phrasen gegen\nbekannte Muster abgeglichen.", active: 55, conn: 48, energy: 58 },
    { label: "Aufmerksamkeit", desc: "Selektive Inhibition aktiv.\nIrrelevante Kanäle gedämpft.", active: 80, conn: 65, energy: 75 },
  ],
  thinking: [
    { label: "Inferenz-Cluster", desc: "Kausale Schlussfolgerungskette\nläuft. Mehrere Pfade parallel.", active: 92, conn: 88, energy: 95 },
    { label: "Arbeitsgedächtnis", desc: "Temporäre Repräsentation des\nProblems im Fokuspuffer.", active: 85, conn: 79, energy: 88 },
    { label: "Analogie-Suche", desc: "Semantische Ähnlichkeitssuche\nüber Langzeitgedächtnis.", active: 78, conn: 85, energy: 82 },
    { label: "Konflikt-Resolver", desc: "Widersprüchliche Hypothesen\nwerden abgewogen.", active: 88, conn: 91, energy: 90 },
    { label: "Token-Sampling", desc: "Wahrscheinlichkeitsverteilung\nüber Ausgabe-Tokens berechnet.", active: 96, conn: 94, energy: 97 },
    { label: "Attention-Head #7", desc: "Query/Key/Value-Transformation\naktiv auf aktuellem Kontext.", active: 90, conn: 87, energy: 93 },
  ],
  speaking: [
    { label: "Sprachgenerator", desc: "Token-Sequenz wird in\nAusgabesignal konvertiert.", active: 82, conn: 70, energy: 78 },
    { label: "Prosodie-Modul", desc: "Rhythmus und Betonung werden\ndem Inhalt angepasst.", active: 65, conn: 58, energy: 62 },
    { label: "Buffer-Flush", desc: "Ausgabepuffer wird geleert.\nNächste Sequenz wird geladen.", active: 75, conn: 60, energy: 71 },
    { label: "Feedback-Loop", desc: "Eigene Ausgabe wird überwacht\nund auf Kohärenz geprüft.", active: 70, conn: 65, energy: 68 },
  ],
  error: [
    { label: "Systemfehler", desc: "Kritischer Fehler erkannt.\nSubsystem antwortet nicht.", active: 94, conn: 38, energy: 88 },
    { label: "Inkohärenz", desc: "Inferenzpfad unterbrochen.\nNeustart wird vorbereitet.", active: 87, conn: 29, energy: 91 },
    { label: "Stack-Trace aktiv", desc: "Fehlerprotokoll wird generiert.\nKontext-Dump läuft.", active: 91, conn: 44, energy: 85 },
    { label: "Notfall-Isolation", desc: "Betroffene Cluster isoliert.\nSicherheits-Shutdown aktiv.", active: 96, conn: 22, energy: 93 },
    { label: "Recovery-Probe", desc: "Wiederherstellungsversuch #1.\nPrüfe alternativen Pfad.", active: 82, conn: 35, energy: 79 },
  ],
};

interface NodePopup {
  nodeId: number; screenX: number; screenY: number;
  label: string; desc: string; active: number; conn: number; energy: number;
}
interface DualChannel {
  nodeA: number; nodeB: number;
  screenAX: number; screenAY: number; screenBX: number; screenBY: number;
  latency: number;
}

export function Orb({ state, heatmapActive = false, typingActivity = 0, eventSignal = null, onNodeClick }: OrbProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const lineCanvasRef = useRef<HTMLCanvasElement>(null);
  const stateRef = useRef<OrbState>(state);
  const heatmapRef = useRef(heatmapActive);
  const typingRef = useRef(typingActivity);
  const eventPulseRef = useRef({ kind: "", intensity: 0, ttl: 0 });
  const bootDoneRef = useRef(false);

  const [popup, setPopup] = useState<NodePopup | null>(null);
  const [dualChannel, setDualChannel] = useState<DualChannel | null>(null);

  const threeRef = useRef<{
    geo: THREE.BufferGeometry; camera: THREE.PerspectiveCamera;
    spinX: number; spinY: number; spinZ: number; cloudZ: number;
    selectIdxA: number; selectIdxB: number;
  } | null>(null);

  useEffect(() => { stateRef.current = state; }, [state]);
  useEffect(() => { heatmapRef.current = heatmapActive; }, [heatmapActive]);
  useEffect(() => { typingRef.current = typingActivity; }, [typingActivity]);
  useEffect(() => {
    if (!eventSignal) return;
    eventPulseRef.current = {
      kind: eventSignal.kind,
      intensity: Math.max(0.2, Math.min(1, eventSignal.intensity ?? 0.65)),
      ttl: 1,
    };
    const trigger = (threeRef.current as any)?.triggerMemoryFlash;
    if (typeof trigger === "function") {
      const bursts = eventSignal.kind.includes("memory") ? 3 : eventSignal.kind.includes("error") ? 2 : 1;
      for (let i = 0; i < bursts; i++) trigger();
    }
  }, [eventSignal]);

  const handleCanvasClick = useCallback((e: MouseEvent) => {
    const ref = threeRef.current;
    if (!ref || !bootDoneRef.current) return;
    const canvas = canvasRef.current;
    if (!canvas) return;
    const rect = canvas.getBoundingClientRect();
    const mx = ((e.clientX - rect.left) / rect.width) * 2 - 1;
    const my = -((e.clientY - rect.top) / rect.height) * 2 + 1;
    const a = ref.geo.getAttribute("position").array as Float32Array;
    const N = a.length / 3;
    let best = -1, bestDist = Infinity;
    for (let i = 0; i < N; i++) {
      const vec = new THREE.Vector3(a[i*3], a[i*3+1], a[i*3+2]);
      vec.applyEuler(new THREE.Euler(ref.spinX, ref.spinY, ref.spinZ));
      vec.z += ref.cloudZ; vec.project(ref.camera);
      const d = (vec.x-mx)**2 + (vec.y-my)**2;
      if (d < bestDist) { bestDist = d; best = i; }
    }
    if (bestDist > 0.003) {
      ref.selectIdxA = -1; ref.selectIdxB = -1;
      setPopup(null); setDualChannel(null);
      const lc = lineCanvasRef.current;
      if (lc) lc.getContext("2d")?.clearRect(0, 0, lc.width, lc.height);
      return;
    }
    const st = stateRef.current;
    const content = NEURAL_CONTENT[st];
    const entry = content[best % content.length];
    const project = (idx: number) => {
      const vec = new THREE.Vector3(a[idx*3], a[idx*3+1], a[idx*3+2]);
      vec.applyEuler(new THREE.Euler(ref.spinX, ref.spinY, ref.spinZ));
      vec.z += ref.cloudZ; vec.project(ref.camera);
      return { x: (vec.x*.5+.5)*window.innerWidth, y: (-vec.y*.5+.5)*window.innerHeight };
    };
    if (ref.selectIdxA < 0) {
      ref.selectIdxA = best; ref.selectIdxB = -1;
      const sc = project(best);
      setDualChannel(null);
      setPopup({ nodeId:best, screenX:sc.x, screenY:sc.y, label:entry.label, desc:entry.desc,
        active:Math.min(100,entry.active+(best%13)), conn:Math.min(100,entry.conn+(best%7)), energy:Math.min(100,entry.energy+(best%11)) });
      onNodeClick?.(best, st);
    } else if (ref.selectIdxB < 0 && best !== ref.selectIdxA) {
      ref.selectIdxB = best;
      const scA = project(ref.selectIdxA); const scB = project(best);
      const dx=a[ref.selectIdxA*3]-a[best*3], dy=a[ref.selectIdxA*3+1]-a[best*3+1], dz=a[ref.selectIdxA*3+2]-a[best*3+2];
      setPopup(null);
      setDualChannel({ nodeA:ref.selectIdxA, nodeB:best, screenAX:scA.x, screenAY:scA.y, screenBX:scB.x, screenBY:scB.y,
        latency: Math.round(Math.sqrt(dx*dx+dy*dy+dz*dz)*1.8+12) });
    } else {
      ref.selectIdxA = best; ref.selectIdxB = -1;
      const sc = project(best);
      setDualChannel(null);
      setPopup({ nodeId:best, screenX:sc.x, screenY:sc.y, label:entry.label, desc:entry.desc,
        active:Math.min(100,entry.active+(best%13)), conn:Math.min(100,entry.conn+(best%7)), energy:Math.min(100,entry.energy+(best%11)) });
    }
  }, [onNodeClick]);

  // Hover trail
  const handleMouseMove = useCallback((e: MouseEvent) => {
    const ref = threeRef.current;
    if (!ref || !bootDoneRef.current) return;
    const canvas = canvasRef.current; if (!canvas) return;
    const rect = canvas.getBoundingClientRect();
    const mx = ((e.clientX-rect.left)/rect.width)*2-1;
    const my = -((e.clientY-rect.top)/rect.height)*2+1;
    if ((ref as any).hoverMouse) { (ref as any).hoverMouse.x = mx; (ref as any).hoverMouse.y = my; }
  }, []);

  useEffect(() => {
    const canvasEl = canvasRef.current;
    const lineCanvasEl = lineCanvasRef.current;
    if (!canvasEl || !lineCanvasEl) return;
    const canvas: HTMLCanvasElement = canvasEl;
    const lineCanvas: HTMLCanvasElement = lineCanvasEl;
    let destroyed = false;
    const N = 2500;

    const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
    renderer.setPixelRatio(window.devicePixelRatio);
    renderer.setSize(canvas.clientWidth, canvas.clientHeight, false);
    renderer.setClearColor(0x010515, 1);
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(45, canvas.clientWidth/canvas.clientHeight, 1, 1000);
    camera.position.z = 80;

    // ── Nucleus (glowing core) ─────────────────────────────────
    const nucleusLayers = [
      { r: 0.8,  op: 1.00 },
      { r: 2.2,  op: 0.85 },
      { r: 5.0,  op: 0.22 },
      { r: 9.0,  op: 0.06 },
      { r: 14.0, op: 0.02 },
    ].map(({ r, op }) => {
      const g = new THREE.SphereGeometry(r, 20, 20);
      const m = new THREE.MeshBasicMaterial({
        color: 0x00d4ff, transparent: true, opacity: op,
        blending: THREE.AdditiveBlending, depthWrite: false,
      });
      const mesh = new THREE.Mesh(g, m);
      scene.add(mesh);
      return { mesh, mat: m, baseOp: op };
    });

    // ── Orbital Rings ─────────────────────────────────────────
    type RingEntry = {
      mesh: THREE.Mesh;
      mat: THREE.MeshBasicMaterial;
      baseOp: number;
      rotSpeed: number;
      baseColor: THREE.Color;
    };
    const RING_DEFS = [
      { r:  8, tube: 0.14, baseOp: 0, rotSpeed:  0.32, col: 0x44eeff },
      { r: 12, tube: 0.10, baseOp: 0, rotSpeed: -0.22, col: 0x00bbff },
      { r: 16, tube: 0.08, baseOp: 0, rotSpeed:  0.15, col: 0x0099ff },
      { r: 20, tube: 0.07, baseOp: 0, rotSpeed: -0.10, col: 0xcc44ff },
      { r: 24, tube: 0.06, baseOp: 0, rotSpeed:  0.07, col: 0x00ccff },
      { r: 27, tube: 0.10, baseOp: 0, rotSpeed: -0.04, col: 0x00d4ff },
    ];
    const RING_TILTS = [
      { rx: 0.00, rz: 0.00 },
      { rx: 0.00, rz: 0.00 },
      { rx: 0.00, rz: 0.00 },
      { rx: 0.00, rz: 0.00 },
      { rx: 0.00, rz: 0.00 },
      { rx: 0.00, rz: 0.00 },
    ];
    const orbRings: RingEntry[] = RING_DEFS.map((d, i) => {
      const g = new THREE.TorusGeometry(d.r, d.tube, 6, 160);
      const m = new THREE.MeshBasicMaterial({
        color: d.col, transparent: true, opacity: d.baseOp,
        blending: THREE.AdditiveBlending, depthWrite: false,
      });
      const mesh = new THREE.Mesh(g, m);
      mesh.rotation.x = RING_TILTS[i].rx;
      mesh.rotation.z = RING_TILTS[i].rz;
      scene.add(mesh);
      return { mesh, mat: m, baseOp: d.baseOp, rotSpeed: d.rotSpeed, baseColor: new THREE.Color(d.col) };
    });

    // ── Particles ──────────────────────────────────────────────
    const geo = new THREE.BufferGeometry();
    const pos = new Float32Array(N * 3);
    const vel = new Float32Array(N * 3);
    const phase = new Float32Array(N);
    // Start all particles at center for boot animation
    for (let i = 0; i < N; i++) {
      pos[i*3]=0; pos[i*3+1]=0; pos[i*3+2]=0;
      phase[i] = Math.random() * 1000;
    }
    geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));

    // Target positions (sphere)
    const targetPos = new Float32Array(N * 3);
    for (let i = 0; i < N; i++) {
      const theta = Math.random()*Math.PI*2;
      const phi = Math.acos(2*Math.random()-1);
      const r = Math.pow(Math.random(), 0.5) * 25;
      targetPos[i*3]   = r*Math.sin(phi)*Math.cos(theta);
      targetPos[i*3+1] = r*Math.sin(phi)*Math.sin(theta);
      targetPos[i*3+2] = r*Math.cos(phi);
    }

    const mat = new THREE.PointsMaterial({
      color: 0x4ca8e8, size: 0.4, transparent: true, opacity: 0,
      sizeAttenuation: true, blending: THREE.AdditiveBlending, depthWrite: false,
    });
    const points = new THREE.Points(geo, mat);
    scene.add(points);

    // ── Heatmap layer ──────────────────────────────────────────
    const heatColors = new Float32Array(N * 3);
    const heatPos = new Float32Array(N * 3);
    const heatGeo = new THREE.BufferGeometry();
    heatGeo.setAttribute("position", new THREE.BufferAttribute(heatPos, 3));
    const colorAttr = new THREE.BufferAttribute(heatColors, 3);
    heatGeo.setAttribute("color", colorAttr);
    const heatMat = new THREE.PointsMaterial({
      size: 0.5, transparent: true, opacity: 0.8,
      sizeAttenuation: true, blending: THREE.AdditiveBlending, depthWrite: false,
      vertexColors: true,
    });
    const heatPoints = new THREE.Points(heatGeo, heatMat);
    heatPoints.visible = false;
    scene.add(heatPoints);
    const heatValues = new Float32Array(N);
    const heatTargets = new Float32Array(N);
    for (let i=0;i<N;i++){heatValues[i]=Math.random();heatTargets[i]=Math.random();}
    let heatShiftTimer = 0;

    // ── Lines ──────────────────────────────────────────────────
    const MAX_LINES = 8000;
    const linePos2 = new Float32Array(MAX_LINES * 6);
    const lineGeo = new THREE.BufferGeometry();
    lineGeo.setAttribute("position", new THREE.BufferAttribute(linePos2, 3));
    lineGeo.setDrawRange(0, 0);
    const lineMat = new THREE.LineBasicMaterial({
      color: 0x4ca8e8, transparent: true, opacity: 0,
      blending: THREE.AdditiveBlending, depthWrite: false,
    });
    const lines = new THREE.LineSegments(lineGeo, lineMat);
    scene.add(lines);


    // ── Hover trail ────────────────────────────────────────────
    const TRAIL_MAX = 40;
    const trailPos = new Float32Array(TRAIL_MAX * 3);
    const trailGeo = new THREE.BufferGeometry();
    trailGeo.setAttribute("position", new THREE.BufferAttribute(trailPos, 3));
    trailGeo.setDrawRange(0, 0);
    const trailMat = new THREE.PointsMaterial({
      color: 0x8dd8ff, size: 0.6, transparent: true, opacity: 0.5,
      sizeAttenuation: true, blending: THREE.AdditiveBlending, depthWrite: false,
    });
    const trailPoints = new THREE.Points(trailGeo, trailMat);
    scene.add(trailPoints);

    // ── Memory flash geo ───────────────────────────────────────
    // Persistent bright spots for memory events
    const MEM_MAX = 20;
    const memBrightness = new Float32Array(MEM_MAX); // 0-1
    const memPos = new Float32Array(MEM_MAX * 3);
    const memGeo = new THREE.BufferGeometry();
    memGeo.setAttribute("position", new THREE.BufferAttribute(memPos, 3));
    memGeo.setDrawRange(0, 0);
    const memMat = new THREE.PointsMaterial({
      color: 0xffffff, size: 1.5, transparent: true, opacity: 0,
      sizeAttenuation: true, blending: THREE.AdditiveBlending, depthWrite: false,
    });
    const memPoints = new THREE.Points(memGeo, memMat);
    scene.add(memPoints);
    let memCount = 0;

    // ── Highlights ─────────────────────────────────────────────
    const hlGeoA = new THREE.BufferGeometry();
    hlGeoA.setAttribute("position", new THREE.BufferAttribute(new Float32Array(3), 3));
    const hlMatA = new THREE.PointsMaterial({ color:0xffffff, size:2.4, transparent:true, opacity:0, sizeAttenuation:true, blending:THREE.AdditiveBlending, depthWrite:false });
    const hlA = new THREE.Points(hlGeoA, hlMatA); scene.add(hlA);
    const hlGeoB = new THREE.BufferGeometry();
    hlGeoB.setAttribute("position", new THREE.BufferAttribute(new Float32Array(3), 3));
    const hlMatB = new THREE.PointsMaterial({ color:0x4ce8a0, size:2.4, transparent:true, opacity:0, sizeAttenuation:true, blending:THREE.AdditiveBlending, depthWrite:false });
    const hlB = new THREE.Points(hlGeoB, hlMatB); scene.add(hlB);

    threeRef.current = { geo, camera, spinX:0, spinY:0, spinZ:0, cloudZ:0, selectIdxA:-1, selectIdxB:-1,
      hoverMouse: { x: -99, y: -99 } } as any;

    // ── Line canvas ────────────────────────────────────────────
    lineCanvas.width = canvas.clientWidth;
    lineCanvas.height = canvas.clientHeight;
    const lctx = lineCanvas.getContext("2d")!;

    // ── Anim state ─────────────────────────────────────────────
    let bootProgress = 0; // 0 → 1
    let targetRadius=28, currentRadius=28;
    let targetSpeed=0.2, currentSpeed=0.2;
    let targetBright=0.5, currentBright=0.5;
    let targetSize=0.35, currentSize=0.35;
    let lineAmount=0, targetLineAmount=0;

    // State color targets (vivid per-state palette)
    const STATE_PARTICLE_COLORS: Record<OrbState, THREE.Color> = {
      idle:     new THREE.Color(0x00d4ff),
      listening:new THREE.Color(0xffbb00),
      thinking: new THREE.Color(0xff2055),
      speaking: new THREE.Color(0x00ff88),
      error:    new THREE.Color(0xff2200),
    };
    const STATE_LINE_COLORS: Record<OrbState, THREE.Color> = {
      idle:     new THREE.Color(0x0088bb),
      listening:new THREE.Color(0xcc8800),
      thinking: new THREE.Color(0xcc0033),
      speaking: new THREE.Color(0x00cc66),
      error:    new THREE.Color(0xcc1100),
    };
    const STATE_NUCLEUS_COLORS: Record<OrbState, THREE.Color> = {
      idle:     new THREE.Color(0x22eeff),
      listening:new THREE.Color(0xffcc22),
      thinking: new THREE.Color(0xff3366),
      speaking: new THREE.Color(0x22ffaa),
      error:    new THREE.Color(0xff3300),
    };
    let shockwaveProgress = 0; // 0=inactive, >0=active shockwave expanding
    let spinX=0, spinY=0, spinZ=0;
    let transitionEnergy=0, lastOrbState: OrbState="idle";
    let cloudZ=0, cloudZVel=0;
    let bass=0;
    type SynapticBolt = {sx:number;sy:number;sz:number;ex:number;ey:number;ez:number;t:number;speed:number;cascadeLeft:number;intensity:number;};
    type NodeFlash = {x:number;y:number;z:number;life:number;};
    const BOLT_MAX: Record<OrbState,number> = {idle:2,listening:6,thinking:18,speaking:8,error:12};
    const BOLT_INTERVAL: Record<OrbState,number> = {idle:2.5,listening:0.6,thinking:0.08,speaking:0.35,error:0.12};
    const BOLT_CASCADE: Record<OrbState,number> = {idle:0,listening:1,thinking:2,speaking:1,error:2};
    const BOLT_SPEED: Record<OrbState,number> = {idle:0.018,listening:0.036,thinking:0.055,speaking:0.04,error:0.06};
    const STATE_BOLT_COLORS: Record<OrbState,{glow:string;core:string}> = {
      idle:     {glow:"rgba(0,212,255,",   core:"rgba(180,238,255,"},
      listening:{glow:"rgba(255,187,0,",   core:"rgba(255,230,120,"},
      thinking: {glow:"rgba(255,32,85,",   core:"rgba(255,175,195,"},
      speaking: {glow:"rgba(0,255,136,",   core:"rgba(160,255,200,"},
      error:    {glow:"rgba(255,44,0,",    core:"rgba(255,180,160,"},
    };
    const activeBolts: SynapticBolt[] = [];
    const nodeFlashes: NodeFlash[] = [];
    let lastBoltSpawn = 0;
    let activeConnections: Array<{x1:number;y1:number;z1:number;x2:number;y2:number;z2:number}> = [];

    // Hover trail state
    const trailBuf: Array<{x:number;y:number;z:number;age:number}> = [];
    let lastHoverSample = 0;

    // Typing attention
    let currentTypingAttention = 0;

    function project3D(x: number, y: number, z: number) {
      const vec = new THREE.Vector3(x, y, z);
      vec.applyEuler(new THREE.Euler(spinX, spinY, spinZ));
      vec.z += cloudZ; vec.project(camera);
      return { x:(vec.x*.5+.5)*lineCanvas.width, y:(-vec.y*.5+.5)*lineCanvas.height };
    }

    function drawFractalLightning(
      ctx: CanvasRenderingContext2D,
      x1: number, y1: number, x2: number, y2: number,
      depth: number, jitter: number, alpha: number,
      glowColor: string, coreColor: string
    ) {
      if (depth <= 0) {
        ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2);
        ctx.strokeStyle = coreColor + (alpha * 0.6) + ')';
        ctx.lineWidth = 0.8; ctx.stroke();
        return;
      }
      const mx = (x1 + x2) / 2 + (Math.random() - 0.5) * 2 * jitter;
      const my = (y1 + y2) / 2 + (Math.random() - 0.5) * 2 * jitter;
      ctx.beginPath(); ctx.moveTo(x1, y1); ctx.quadraticCurveTo(mx, my, x2, y2);
      ctx.strokeStyle = glowColor + (alpha * 0.09) + ')';
      ctx.lineWidth = 9; ctx.lineCap = 'round'; ctx.stroke();
      ctx.beginPath(); ctx.moveTo(x1, y1); ctx.quadraticCurveTo(mx, my, x2, y2);
      ctx.strokeStyle = glowColor + (alpha * 0.22) + ')';
      ctx.lineWidth = 3.5; ctx.lineCap = 'round'; ctx.stroke();
      ctx.beginPath(); ctx.moveTo(x1, y1); ctx.quadraticCurveTo(mx, my, x2, y2);
      ctx.strokeStyle = coreColor + (alpha * 0.88) + ')';
      ctx.lineWidth = 0.8; ctx.lineCap = 'round'; ctx.stroke();
      if (depth >= 2 && Math.random() < 0.52) {
        const segAngle = Math.atan2(y2 - y1, x2 - x1);
        const branchAngle = segAngle + (Math.random() - 0.5) * Math.PI * 0.85;
        const segLen = Math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2);
        const branchLen = segLen * (0.28 + Math.random() * 0.32);
        const bx = mx + Math.cos(branchAngle) * branchLen;
        const by = my + Math.sin(branchAngle) * branchLen;
        drawFractalLightning(ctx, mx, my, bx, by, depth - 2, jitter * 0.48, alpha * 0.42, glowColor, coreColor);
      }
      drawFractalLightning(ctx, x1, y1, mx, my, depth - 1, jitter * 0.6, alpha, glowColor, coreColor);
      drawFractalLightning(ctx, mx, my, x2, y2, depth - 1, jitter * 0.6, alpha, glowColor, coreColor);
    }

    function drawNeuralWeb(pixPerUnit: number, cx2d: number, cy2d: number, t: number, st: OrbState) {
      const WEB_RING_R = [7, 10, 13, 16, 19, 22];
      const webNodes: Array<Array<{x:number;y:number}>> = WEB_RING_R.map((r, ri) => {
        const sr = r * pixPerUnit;
        const n = 8 + ri * 2;
        return Array.from({length: n}, (_, i) => {
          const angle = (i / n) * Math.PI * 2 + ri * 0.618 + t * 0.04;
          return { x: cx2d + Math.cos(angle) * sr, y: cy2d + Math.sin(angle) * sr };
        });
      });
      const lineAlpha = st === 'thinking' ? 0.22 : st === 'listening' ? 0.18 : 0.12;
      lctx.lineWidth = 0.5;
      webNodes.forEach((ring, ri) => {
        if (ri === 0) return;
        const innerRing = webNodes[ri - 1];
        ring.forEach(node => {
          const sorted = [...innerRing].sort((a, b) =>
            ((node.x-a.x)**2+(node.y-a.y)**2) - ((node.x-b.x)**2+(node.y-b.y)**2)
          );
          sorted.slice(0, 2).forEach(inner => {
            lctx.beginPath(); lctx.moveTo(node.x, node.y); lctx.lineTo(inner.x, inner.y);
            lctx.strokeStyle = `rgba(0,180,255,${lineAlpha})`; lctx.stroke();
          });
        });
        // Cross-connect within same ring
        ring.forEach((node, ni) => {
          const next = ring[(ni + 2) % ring.length];
          lctx.beginPath(); lctx.moveTo(node.x, node.y); lctx.lineTo(next.x, next.y);
          lctx.strokeStyle = `rgba(0,160,240,${lineAlpha * 0.6})`; lctx.stroke();
        });
      });
    }

    function drawHeroCanvas(t: number, st: OrbState, pulsePower: number) {
      const pixPerUnit = lineCanvas.height / (2 * Math.tan(Math.PI / 8) * 80);
      const cx2d = lineCanvas.width / 2;
      const cy2d = lineCanvas.height / 2;
      const bColors = STATE_BOLT_COLORS[st];
      const isThinking = st === 'thinking';
      const isError = st === 'error';

      // ── Canvas ring glows — triple-pass for bloom ───────────
      const RING_R = [7, 9, 12, 15, 18, 20.5, 23, 26.5, 28];
      const RING_CFG = [
        { col:'68,238,255',  isOuter:false, isPurple:false },
        { col:'0,200,255',   isOuter:false, isPurple:false },
        { col:'0,175,245',   isOuter:false, isPurple:false },
        { col:'0,150,230',   isOuter:false, isPurple:false },
        { col:'180,55,255',  isOuter:false, isPurple:true  },
        { col:'220,90,255',  isOuter:false, isPurple:true  },
        { col:'0,170,255',   isOuter:false, isPurple:false },
        { col:'0,212,255',   isOuter:true,  isPurple:false },
        { col:'120,230,255', isOuter:true,  isPurple:false },
      ];
      const stateBoost = isThinking ? 1.65 : st === 'error' ? 1.75 : st === 'speaking' ? 1.35 : st === 'listening' ? 1.3 : 1.0;
      RING_R.forEach((r, i) => {
        const sr = r * pixPerUnit;
        const cfg = RING_CFG[i];
        const pulse = 0.80 + Math.sin(t * 2.4 + i * 0.75) * 0.20;
        const boost = stateBoost * pulse * (1 + pulsePower * 0.35);
        const isOuter = cfg.isOuter;
        // Pass 1: deep outer glow
        lctx.shadowColor = `rgb(${cfg.col})`;
        lctx.shadowBlur = isOuter ? 45 : 22;
        lctx.beginPath(); lctx.arc(cx2d, cy2d, sr, 0, Math.PI * 2);
        lctx.strokeStyle = `rgba(${cfg.col},${Math.min(1, 0.06 * boost)})`;
        lctx.lineWidth = isOuter ? 14 : 8;
        lctx.stroke();
        // Pass 2: mid glow
        lctx.shadowBlur = isOuter ? 28 : 14;
        lctx.beginPath(); lctx.arc(cx2d, cy2d, sr, 0, Math.PI * 2);
        lctx.strokeStyle = `rgba(${cfg.col},${Math.min(1, 0.18 * boost)})`;
        lctx.lineWidth = isOuter ? 5 : 2.5;
        lctx.stroke();
        // Pass 3: bright thin line
        lctx.shadowBlur = isOuter ? 14 : 7;
        lctx.beginPath(); lctx.arc(cx2d, cy2d, sr, 0, Math.PI * 2);
        lctx.strokeStyle = `rgba(${cfg.col},${Math.min(1, (isOuter ? 0.95 : 0.72) * boost)})`;
        lctx.lineWidth = isOuter ? 1.8 : 1.0;
        lctx.stroke();
        lctx.shadowBlur = 0;
      });

      // ── Neural web ──────────────────────────────────────────
      drawNeuralWeb(pixPerUnit, cx2d, cy2d, t, st);

      // ── Plasma containment tendrils ─────────────────────────
      const containR = RING_R[3] * pixPerUnit;  // r=20: containment boundary
      const outerR   = RING_R[5] * pixPerUnit;  // r=27: hard outer boundary
      const branchCount = isThinking ? 16 : isError ? 14 : st === 'listening' ? 12 : st === 'speaking' ? 11 : 10;
      const intensity   = isThinking ? 1.0 : isError ? 0.88 : st === 'speaking' ? 0.72 : st === 'listening' ? 0.65 : 0.38;
      const angDrift    = isThinking ? 1.4 : st === 'listening' ? 0.6 : 0.15;

      for (let b = 0; b < branchCount; b++) {
        const baseAngle = (b / branchCount) * Math.PI * 2 + t * angDrift + Math.sin(t * 0.7 + b) * 0.3;
        const reachFrac = 0.52 + Math.abs(Math.sin(t * 1.9 + b * 1.4)) * 0.44;
        const maxR = isThinking
          ? containR * (0.88 + Math.sin(t * 4 + b) * 0.12) + (outerR - containR) * 0.25
          : containR * reachFrac;
        const tx = cx2d + Math.cos(baseAngle) * maxR;
        const ty = cy2d + Math.sin(baseAngle) * maxR;
        const jitter = maxR * (isThinking ? 0.15 : 0.10);
        drawFractalLightning(lctx, cx2d, cy2d, tx, ty, isThinking ? 5 : 4, jitter, intensity, bColors.glow, bColors.core);
        const flashA = intensity * (0.55 + Math.sin(t * 8 + b) * 0.45);
        const flashR = (isThinking ? 8 : 5) * intensity;
        const grad = lctx.createRadialGradient(tx, ty, 0, tx, ty, flashR * 3.5);
        grad.addColorStop(0, `rgba(255,255,255,${flashA * 0.98})`);
        grad.addColorStop(0.2, bColors.glow + (flashA * 0.72) + ')');
        grad.addColorStop(1, 'rgba(0,0,0,0)');
        lctx.beginPath(); lctx.arc(tx, ty, flashR * 3.5, 0, Math.PI * 2);
        lctx.fillStyle = grad; lctx.fill();
      }

      // ── Central core burst ──────────────────────────────────
      const coreR = RING_R[0] * pixPerUnit * 0.55;
      const corePulse = 0.72 + Math.abs(Math.sin(t * (isThinking ? 10 : 4))) * 0.28;
      const coreGrad = lctx.createRadialGradient(cx2d, cy2d, 0, cx2d, cy2d, coreR * (isThinking ? 2.8 : 2.0));
      coreGrad.addColorStop(0, `rgba(255,255,255,${corePulse * 0.98})`);
      coreGrad.addColorStop(0.15, `rgba(210,248,255,${corePulse * 0.85})`);
      coreGrad.addColorStop(0.4, bColors.glow + (corePulse * 0.55) + ')');
      coreGrad.addColorStop(1, 'rgba(0,0,0,0)');
      lctx.beginPath(); lctx.arc(cx2d, cy2d, coreR * (isThinking ? 2.8 : 2.0), 0, Math.PI * 2);
      lctx.fillStyle = coreGrad; lctx.fill();

      // ── Ring node glows ─────────────────────────────────────
      const NODE_RINGS = [
        { r: 8,  count: 8,  color: '68,238,255',  size: 3.5, phase: 0 },
        { r: 12, count: 10, color: '0,187,255',   size: 3.0, phase: 0.6 },
        { r: 16, count: 12, color: '170,68,255',  size: 2.8, phase: 1.2 },
        { r: 20, count: 8,  color: '220,100,255', size: 4.0, phase: 1.8 },
      ];
      NODE_RINGS.forEach(ring => {
        const sr = ring.r * pixPerUnit;
        const stateSpeedMult = isThinking ? 3.5 : st === 'listening' ? 2.0 : 1.0;
        for (let n = 0; n < ring.count; n++) {
          const angle = (n / ring.count) * Math.PI * 2 + t * 0.08 + ring.phase;
          const pulse = 0.55 + Math.abs(Math.sin(t * stateSpeedMult * 4 + n * 1.3 + ring.phase)) * 0.45;
          const nodeAlpha = pulse * (isThinking ? 1.0 : 0.75) * (1 + pulsePower * 0.3);
          const nx = cx2d + Math.cos(angle) * sr;
          const ny = cy2d + Math.sin(angle) * sr;
          // Glow halo
          lctx.shadowColor = `rgb(${ring.color})`;
          lctx.shadowBlur = 12 * pulse;
          lctx.beginPath();
          lctx.arc(nx, ny, ring.size * pulse * (isThinking ? 1.4 : 1.0), 0, Math.PI * 2);
          lctx.fillStyle = `rgba(${ring.color},${Math.min(1, nodeAlpha * 0.6)})`;
          lctx.fill();
          // Bright core dot
          lctx.shadowBlur = 0;
          lctx.beginPath();
          lctx.arc(nx, ny, ring.size * 0.45 * pulse, 0, Math.PI * 2);
          lctx.fillStyle = `rgba(255,255,255,${Math.min(1, nodeAlpha * 0.95)})`;
          lctx.fill();
        }
      });
      lctx.shadowBlur = 0;

      // ── HUD side elements ───────────────────────────────────
      {
        const outerSr = RING_R[5] * pixPerUnit;
        const hudAlpha = isThinking ? 0.55 : 0.30;
        const hudColor = bColors.glow;
        const leftX  = cx2d - outerSr * 1.12;
        const rightX = cx2d + outerSr * 1.12;
        const lineOffsets = [-22, -11, 0, 11, 22];
        const lineWidths  = [28, 40, 55, 40, 28];
        lctx.lineWidth = 1;
        lctx.setLineDash([3, 6]);
        lineOffsets.forEach((dy, i) => {
          const a = hudAlpha * (dy === 0 ? 1.0 : 0.65);
          lctx.strokeStyle = hudColor + a + ')';
          lctx.beginPath(); lctx.moveTo(leftX - lineWidths[i], cy2d + dy); lctx.lineTo(leftX - 4, cy2d + dy); lctx.stroke();
          lctx.beginPath(); lctx.moveTo(rightX + 4, cy2d + dy); lctx.lineTo(rightX + lineWidths[i], cy2d + dy); lctx.stroke();
        });
        lctx.setLineDash([]);
        lctx.strokeStyle = hudColor + hudAlpha + ')';
        lctx.lineWidth = 1.2;
        lctx.beginPath(); lctx.moveTo(leftX - 4, cy2d - 22); lctx.lineTo(leftX - 4, cy2d + 22); lctx.stroke();
        lctx.beginPath(); lctx.moveTo(rightX + 4, cy2d - 22); lctx.lineTo(rightX + 4, cy2d + 22); lctx.stroke();
        // Corner accent dots
        [[-22], [22]].forEach(([dy]) => {
          lctx.beginPath(); lctx.arc(leftX - 4, cy2d + dy, 2, 0, Math.PI * 2);
          lctx.fillStyle = hudColor + hudAlpha + ')'; lctx.fill();
          lctx.beginPath(); lctx.arc(rightX + 4, cy2d + dy, 2, 0, Math.PI * 2);
          lctx.fillStyle = hudColor + hudAlpha + ')'; lctx.fill();
        });
        // Short diagonal tick marks at left/right of outermost ring
        const tickAngle = Math.PI / 12;
        [0, Math.PI].forEach((side, si) => {
          const tx2 = cx2d + Math.cos(side) * outerSr;
          const ty2 = cy2d + Math.sin(side) * outerSr;
          for (let k = -2; k <= 2; k++) {
            const a2 = side + k * tickAngle;
            const ix = cx2d + Math.cos(a2) * outerSr;
            const iy = cy2d + Math.sin(a2) * outerSr;
            const ox = cx2d + Math.cos(a2) * (outerSr + 8);
            const oy = cy2d + Math.sin(a2) * (outerSr + 8);
            lctx.strokeStyle = hudColor + (hudAlpha * (k === 0 ? 1.0 : 0.5)) + ')';
            lctx.lineWidth = k === 0 ? 1.5 : 0.8;
            lctx.beginPath(); lctx.moveTo(ix, iy); lctx.lineTo(ox, oy); lctx.stroke();
          }
        });
      }
    }

    function onResize() {
      const w=canvas.clientWidth, h=canvas.clientHeight;
      renderer.setSize(w,h,false); camera.aspect=w/h; camera.updateProjectionMatrix();
      lineCanvas.width=w; lineCanvas.height=h;
    }
    window.addEventListener("resize", onResize);
    canvas.addEventListener("click", handleCanvasClick);
    canvas.addEventListener("mousemove", handleMouseMove);

    // Public: trigger memory flash
    (threeRef.current as any).triggerMemoryFlash = () => {
      const a = geo.getAttribute("position").array as Float32Array;
      const idx = Math.floor(Math.random() * N);
      const slot = memCount % MEM_MAX;
      memPos[slot*3]=a[idx*3]; memPos[slot*3+1]=a[idx*3+1]; memPos[slot*3+2]=a[idx*3+2];
      memBrightness[slot] = 1.0;
      memCount++;
      memGeo.setDrawRange(0, Math.min(memCount, MEM_MAX));
      (memGeo.getAttribute("position") as THREE.BufferAttribute).needsUpdate = true;
    };

    const clock = new THREE.Clock();

    function animate() {
      if (destroyed) return;
      requestAnimationFrame(animate);
      const t = clock.getElapsedTime();
      const st = stateRef.current;
      const hm = heatmapRef.current;
      const typing = typingRef.current;
      const eventPulse = eventPulseRef.current;
      if (eventPulse.ttl > 0) eventPulse.ttl *= 0.96;
      const pulsePower = eventPulse.ttl * eventPulse.intensity;
      const pulseKind = eventPulse.kind;

      // ── Boot animation ───────────────────────────────────────
      if (bootProgress < 1) {
        bootProgress = Math.min(1, bootProgress + 0.006);
        const ease = 1 - Math.pow(1 - bootProgress, 3);
        const a = geo.getAttribute("position").array as Float32Array;
        for (let i=0;i<N;i++) {
          a[i*3]   = targetPos[i*3]   * ease;
          a[i*3+1] = targetPos[i*3+1] * ease;
          a[i*3+2] = targetPos[i*3+2] * ease;
        }
        (geo.getAttribute("position") as THREE.BufferAttribute).needsUpdate = true;
        mat.opacity = ease * 0.6;
        mat.size = 0.2 + ease * 0.2;
        lineMat.opacity = ease * 0.05;
        if (bootProgress >= 1) bootDoneRef.current = true;
        renderer.render(scene, camera);
        return; // skip physics during boot
      }

      lctx.clearRect(0, 0, lineCanvas.width, lineCanvas.height);

      // ── Hero canvas layer (rings + plasma tendrils + core) ───
      drawHeroCanvas(t, st, pulsePower);

      // ── Typing attention ─────────────────────────────────────
      currentTypingAttention += (typing - currentTypingAttention) * 0.08;

      // ── State targets ────────────────────────────────────────
      switch (st) {
        case "idle":     targetRadius=28-currentTypingAttention*4; targetSpeed=0.2+currentTypingAttention*0.15; targetBright=0.55; targetSize=0.38; targetLineAmount=0.18+currentTypingAttention*0.2; break;
        case "listening":targetRadius=22; targetSpeed=0.35;  targetBright=0.72; targetSize=0.42;  targetLineAmount=0.45; break;
        case "thinking": targetRadius=16; targetSpeed=0.55;  targetBright=0.78;  targetSize=0.32;  targetLineAmount=1.0; break;
        case "speaking": targetRadius=18; targetSpeed=0.25;  targetBright=0.75;  targetSize=0.42;  targetLineAmount=0.85; break;
        case "error":    targetRadius=20; targetSpeed=0.85; targetBright=0.9; targetSize=0.38; targetLineAmount=0.65; break;
      }
      if (pulsePower > 0.03) {
        targetBright = Math.min(1, targetBright + pulsePower * 0.3);
        targetLineAmount = Math.min(1.25, targetLineAmount + pulsePower * 0.35);
        if (pulseKind.includes("error")) targetSpeed += pulsePower * 0.25;
      }

      const lf = 0.038 + transitionEnergy * 0.04;
      currentRadius+=(targetRadius-currentRadius)*lf; currentSpeed+=(targetSpeed-currentSpeed)*lf;
      currentBright+=(targetBright-currentBright)*lf; currentSize+=(targetSize-currentSize)*lf;
      lineAmount+=(targetLineAmount-lineAmount)*lf;

      if (st!==lastOrbState){transitionEnergy=1.0; shockwaveProgress=1.0; lastOrbState=st;}
      transitionEnergy*=0.985;
      if (transitionEnergy>0.05){spinX+=transitionEnergy*0.012*Math.sin(t*1.7);spinY+=transitionEnergy*0.015;spinZ+=transitionEnergy*0.008*Math.cos(t*1.3);}

      if (st==="speaking"){bass=0.3+Math.abs(Math.sin(t*4))*0.25+Math.random()*0.1;}
      else if (st==="thinking"){bass=0.1+Math.sin(t*2)*0.05;}
      else if (st==="listening"){bass=0.08+Math.random()*0.1;}
      else if (st==="error"){bass=0.18+Math.abs(Math.sin(t*7+Math.random()*0.5))*0.18+Math.random()*0.12;}
      else {bass=0.02+Math.sin(t*0.8)*0.02+currentTypingAttention*0.06;}

      let zTarget=Math.sin(t*0.12)*8;
      if (st==="thinking") zTarget=Math.sin(t*0.3)*15+Math.sin(t*0.9)*6;
      else if (st==="speaking") zTarget=Math.sin(t*0.15)*6-bass*10;
      else if (currentTypingAttention>0.1) zTarget=Math.sin(t*0.2)*4;
      cloudZVel+=(zTarget-cloudZ)*0.008; cloudZVel*=0.94; cloudZ+=cloudZVel;

      if (threeRef.current) { threeRef.current.spinX=spinX; threeRef.current.spinY=spinY; threeRef.current.spinZ=spinZ; threeRef.current.cloudZ=cloudZ; }
      [points,lines,hlA,hlB,trailPoints,memPoints].forEach(o=>{o.rotation.x=spinX;o.rotation.y=spinY;o.rotation.z=spinZ;o.position.z=cloudZ;});
      // ── Animate orbital rings ──────────────────────────────
      {
        const ringPulse = 0.82 + Math.sin(t * 2.5) * 0.18;
        const stateRingMult = st === "thinking" ? 1.35 : st === "listening" ? 1.2 : st === "speaking" ? 1.25 : st === "error" ? 1.5 : 1.0;
        const ringTarget = STATE_NUCLEUS_COLORS[st];
        const colorLFring = 0.025 + transitionEnergy * 0.04;
        orbRings.forEach((ring) => {
          ring.mesh.rotation.z += ring.rotSpeed * 0.016;
          ring.mat.opacity = ring.baseOp * ringPulse * stateRingMult * (1 + pulsePower * 0.2);
          ring.mat.color.lerp(ringTarget, colorLFring);
        });
      }

      // ── Particle physics ─────────────────────────────────────
      const p=geo.getAttribute("position"); const a=p.array as Float32Array;
      for (let i=0;i<N;i++){
        const i3=i*3; const x=a[i3],y=a[i3+1],z=a[i3+2]; const px=phase[i];
        vel[i3]  +=Math.sin(t*0.05+px)*0.001*currentSpeed;
        vel[i3+1]+=Math.cos(t*0.06+px*1.3)*0.001*currentSpeed;
        vel[i3+2]+=Math.sin(t*0.055+px*0.7)*0.001*currentSpeed;
        const dist=Math.sqrt(x*x+y*y+z*z)||0.01;
        const pull=Math.max(0,dist-currentRadius)*0.002+0.0003;
        vel[i3]-=(x/dist)*pull; vel[i3+1]-=(y/dist)*pull; vel[i3+2]-=(z/dist)*pull;
        if (bass>0.05){vel[i3]+=(x/dist)*bass*0.02;vel[i3+1]+=(y/dist)*bass*0.02;vel[i3+2]+=(z/dist)*bass*0.02;}
        // Typing repulsion pulse
        if (currentTypingAttention>0.05&&Math.random()<0.002){
          const ang=Math.random()*Math.PI*2; vel[i3]+=Math.cos(ang)*currentTypingAttention*0.04; vel[i3+1]+=Math.sin(ang)*currentTypingAttention*0.04;
        }
        vel[i3]*=0.992; vel[i3+1]*=0.992; vel[i3+2]*=0.992;
        a[i3]+=vel[i3]; a[i3+1]+=vel[i3+1]; a[i3+2]+=vel[i3+2];
      }
      (p as THREE.BufferAttribute).needsUpdate=true;

      // ── Hover trail ───────────────────────────────────────────
      const hoverMouse = (threeRef.current as any)?.hoverMouse;
      if (hoverMouse && t - lastHoverSample > 0.04) {
        lastHoverSample = t;
        // Find nearest particle to mouse
        let bestI=-1, bestD=Infinity;
        for (let i=0;i<N;i+=4){
          const vec=new THREE.Vector3(a[i*3],a[i*3+1],a[i*3+2]);
          vec.applyEuler(new THREE.Euler(spinX,spinY,spinZ)); vec.z+=cloudZ; vec.project(camera);
          const d=(vec.x-hoverMouse.x)**2+(vec.y-hoverMouse.y)**2;
          if(d<bestD){bestD=d;bestI=i;}
        }
        if (bestI>=0 && bestD<0.05) {
          trailBuf.push({x:a[bestI*3],y:a[bestI*3+1],z:a[bestI*3+2],age:0});
          if (trailBuf.length>TRAIL_MAX) trailBuf.shift();
        }
      }
      // Age trail & write
      let alive=0;
      const tpa=trailGeo.getAttribute("position").array as Float32Array;
      for (let i=trailBuf.length-1;i>=0;i--){
        trailBuf[i].age+=0.025;
        if(trailBuf[i].age>1){trailBuf.splice(i,1);continue;}
        tpa[alive*3]=trailBuf[i].x; tpa[alive*3+1]=trailBuf[i].y; tpa[alive*3+2]=trailBuf[i].z; alive++;
      }
      trailGeo.setDrawRange(0,alive); (trailGeo.getAttribute("position") as THREE.BufferAttribute).needsUpdate=true;
      trailMat.opacity = 0.4 + Math.sin(t*3)*0.1;

      // ── Memory flash points ───────────────────────────────────
      let memAlive=0;
      const mpa=memGeo.getAttribute("position").array as Float32Array;
      for (let i=0;i<Math.min(memCount,MEM_MAX);i++){
        memBrightness[i]*=0.97; // slow fade, stays for a while
        if(memBrightness[i]>0.05){
          mpa[memAlive*3]=memPos[i*3]; mpa[memAlive*3+1]=memPos[i*3+1]; mpa[memAlive*3+2]=memPos[i*3+2]; memAlive++;
        }
      }
      memGeo.setDrawRange(0,memAlive); (memGeo.getAttribute("position") as THREE.BufferAttribute).needsUpdate=true;
      memMat.opacity=memAlive>0?0.9:0; memMat.size=1.8+Math.sin(t*2)*0.3;

      // ── Highlights ────────────────────────────────────────────
      const ref=threeRef.current;
      if(ref&&ref.selectIdxA>=0){
        const hi=ref.selectIdxA*3; const hp=hlGeoA.getAttribute("position");
        hp.array[0]=a[hi];hp.array[1]=a[hi+1];hp.array[2]=a[hi+2];(hp as THREE.BufferAttribute).needsUpdate=true;
        hlA.rotation.x=spinX;hlA.rotation.y=spinY;hlA.rotation.z=spinZ;hlA.position.z=cloudZ;
        hlMatA.opacity=0.85+Math.sin(t*5)*0.15;
      } else { hlMatA.opacity=0; }
      if(ref&&ref.selectIdxB>=0){
        const hi=ref.selectIdxB*3; const hp=hlGeoB.getAttribute("position");
        hp.array[0]=a[hi];hp.array[1]=a[hi+1];hp.array[2]=a[hi+2];(hp as THREE.BufferAttribute).needsUpdate=true;
        hlB.rotation.x=spinX;hlB.rotation.y=spinY;hlB.rotation.z=spinZ;hlB.position.z=cloudZ; hlMatB.opacity=0.85+Math.sin(t*5+1)*0.15;
        if(ref.selectIdxA>=0){
          const scA=project3D(a[ref.selectIdxA*3],a[ref.selectIdxA*3+1],a[ref.selectIdxA*3+2]);
          const scB=project3D(a[hi],a[hi+1],a[hi+2]);
          lctx.beginPath();lctx.moveTo(scA.x,scA.y);lctx.lineTo(scB.x,scB.y);
          lctx.strokeStyle="rgba(76,232,160,0.3)";lctx.lineWidth=1;lctx.setLineDash([4,8]);lctx.stroke();lctx.setLineDash([]);
          lctx.beginPath();lctx.arc(scA.x,scA.y,3,0,Math.PI*2);lctx.fillStyle="rgba(255,255,255,0.7)";lctx.fill();
          lctx.beginPath();lctx.arc(scB.x,scB.y,3,0,Math.PI*2);lctx.fillStyle="rgba(76,232,160,0.8)";lctx.fill();
        }
      } else {
        hlMatB.opacity=0;
        if(ref&&ref.selectIdxA>=0&&ref.selectIdxB<0){
          const hi=ref.selectIdxA*3; const sc=project3D(a[hi],a[hi+1],a[hi+2]);
          lctx.beginPath();lctx.arc(sc.x,sc.y,4,0,Math.PI*2);
          lctx.strokeStyle="rgba(76,168,232,0.6)";lctx.lineWidth=1.5;lctx.stroke();
        }
      }

      // ── Synaptic lines ────────────────────────────────────────
      if(lineAmount>0.01){
        const lp=lineGeo.getAttribute("position"); const la=lp.array as Float32Array;
        let lc=0; const mds=(8*(1+bass*0.5))**2; const step=Math.max(1,Math.floor(N/600));
        for(let i=0;i<N&&lc<MAX_LINES;i+=step){
          const i3=i*3; const x1=a[i3],y1=a[i3+1],z1=a[i3+2];
          for(let j=i+step;j<N&&lc<MAX_LINES;j+=step){
            const j3=j*3; const dx=a[j3]-x1,dy=a[j3+1]-y1,dz=a[j3+2]-z1;
            if(dx*dx+dy*dy+dz*dz<mds){const idx=lc*6;la[idx]=x1;la[idx+1]=y1;la[idx+2]=z1;la[idx+3]=a[j3];la[idx+4]=a[j3+1];la[idx+5]=a[j3+2];lc++;}
          }
        }
        lineGeo.setDrawRange(0,lc*2);(lp as THREE.BufferAttribute).needsUpdate=true;lineMat.opacity=lineAmount*0.12;
        activeConnections=[];
        for(let c=0;c<Math.min(lc,500);c++){const ci=c*6;activeConnections.push({x1:la[ci],y1:la[ci+1],z1:la[ci+2],x2:la[ci+3],y2:la[ci+4],z2:la[ci+5]});}
      } else {lineGeo.setDrawRange(0,0);activeConnections=[];}

      // ── Synaptic Lightning ──────────────────────────────
      {
        const boltMax = BOLT_MAX[st] + (pulsePower > 0.1 ? Math.round(pulsePower * 8) : 0);
        const boltInterval = BOLT_INTERVAL[st] * (pulsePower > 0.1 ? Math.max(0.4, 1 - pulsePower * 0.5) : 1);
        const boltSpeed = BOLT_SPEED[st] * (1 + transitionEnergy * 0.4);
        const bColors = STATE_BOLT_COLORS[st];

        if (activeConnections.length > 0 && activeBolts.length < boltMax && t - lastBoltSpawn > boltInterval) {
          const conn = activeConnections[Math.floor(Math.random() * activeConnections.length)];
          activeBolts.push({sx:conn.x1,sy:conn.y1,sz:conn.z1,ex:conn.x2,ey:conn.y2,ez:conn.z2,
            t:0, speed:boltSpeed*(0.75+Math.random()*0.5), cascadeLeft:BOLT_CASCADE[st], intensity:0.6+Math.random()*0.4});
          lastBoltSpawn = t;
        }

        for (let i = nodeFlashes.length-1; i >= 0; i--) {
          const f = nodeFlashes[i]; f.life -= 0.06;
          if (f.life <= 0) { nodeFlashes.splice(i,1); continue; }
          const fp = project3D(f.x, f.y, f.z);
          const r = (1-f.life)*18;
          lctx.beginPath(); lctx.arc(fp.x, fp.y, r, 0, Math.PI*2);
          lctx.strokeStyle = bColors.glow + (f.life*0.5) + ")";
          lctx.lineWidth = 1.5; lctx.stroke();
        }

        for (let i = activeBolts.length-1; i >= 0; i--) {
          const bolt = activeBolts[i]; bolt.t += bolt.speed;
          if (bolt.t >= 1) {
            if (bolt.cascadeLeft > 0 && activeConnections.length > 0) {
              const conn = activeConnections[Math.floor(Math.random()*activeConnections.length)];
              activeBolts.push({sx:bolt.ex,sy:bolt.ey,sz:bolt.ez,ex:conn.x2,ey:conn.y2,ez:conn.z2,
                t:0, speed:bolt.speed*1.1, cascadeLeft:bolt.cascadeLeft-1, intensity:bolt.intensity*0.8});
              nodeFlashes.push({x:bolt.ex, y:bolt.ey, z:bolt.ez, life:1.0});
            }
            activeBolts.splice(i,1); continue;
          }
          const startP = project3D(bolt.sx, bolt.sy, bolt.sz);
          const endP   = project3D(bolt.ex, bolt.ey, bolt.ez);
          const tipX = startP.x + (endP.x-startP.x)*bolt.t;
          const tipY = startP.y + (endP.y-startP.y)*bolt.t;
          const dx = endP.x-startP.x; const dy = endP.y-startP.y;
          const segLen = Math.sqrt(dx*dx+dy*dy);
          if (segLen < 2) continue;
          const segs = Math.max(3, Math.floor(segLen/12));
          const jScale = Math.min(segLen*0.08, 6) * bolt.intensity;
          const alpha = bolt.intensity;
          const passes: Array<{lw:number;colorStr:string;a:number}> = [
            {lw:7, colorStr:bColors.glow, a:alpha*0.12},
            {lw:3, colorStr:bColors.glow, a:alpha*0.35},
            {lw:1, colorStr:"rgba(255,255,255,", a:alpha*0.85},
          ];
          for (const pass of passes) {
            lctx.beginPath(); lctx.moveTo(startP.x, startP.y);
            for (let s = 1; s <= segs; s++) {
              const frac = s/segs; if (frac > bolt.t) break;
              const px = startP.x+dx*frac; const py = startP.y+dy*frac;
              const jx = (Math.random()-0.5)*2*jScale; const jy = (Math.random()-0.5)*2*jScale;
              lctx.quadraticCurveTo(px+jx*0.5, py+jy*0.5, px+jx, py+jy);
            }
            lctx.strokeStyle = pass.colorStr + pass.a + ")";
            lctx.lineWidth = pass.lw; lctx.lineCap = "round"; lctx.stroke();
          }
          lctx.beginPath(); lctx.arc(tipX, tipY, 2.5*bolt.intensity, 0, Math.PI*2);
          lctx.fillStyle = "rgba(255,255,255," + (alpha*0.9) + ")"; lctx.fill();
        }
      }

      // ── Ground reflection rings ───────────────────────────
      {
        const gcx = lineCanvas.width * 0.5;
        const gcy = lineCanvas.height * 0.80;
        const baseRx = currentRadius * 0.88 * (lineCanvas.width / 130);
        const bColors = STATE_BOLT_COLORS[st];
        const baseAlpha = st === "idle" ? 0.20 : st === "thinking" ? 0.45 : 0.30;
        [1.0, 0.62, 0.36].forEach((scale, i) => {
          const rx = baseRx * scale;
          const ry = rx * 0.17;
          lctx.beginPath();
          lctx.ellipse(gcx, gcy, rx, ry, 0, 0, Math.PI * 2);
          lctx.strokeStyle = bColors.glow + (baseAlpha * (1 - i * 0.28)) + ")";
          lctx.lineWidth = Math.max(0.5, 1.5 - i * 0.45);
          lctx.stroke();
        });
      }

      // ── Heatmap ───────────────────────────────────────────────
      if(hm){
        points.visible=false; heatPoints.visible=true;
        heatPoints.rotation.x=spinX;heatPoints.rotation.y=spinY;heatPoints.rotation.z=spinZ;heatPoints.position.z=cloudZ;
        heatPos.set(a.subarray(0,N*3));(heatGeo.getAttribute("position") as THREE.BufferAttribute).needsUpdate=true;
        heatShiftTimer-=0.016;
        if(heatShiftTimer<=0){
          heatShiftTimer=1.2+Math.random()*1.5;
          for(let i=0;i<N;i++){if(Math.random()<0.25)heatTargets[i]=Math.random();}
          if(st==="thinking"||st==="speaking"){
            const clusters = st === "thinking" ? 5 : 2;
            const radius = st === "thinking" ? 9 : 7;
            for(let k=0;k<clusters;k++){
              const cx=(Math.random()-.5)*20,cy=(Math.random()-.5)*20,cz=(Math.random()-.5)*20;
              for(let i=0;i<N;i++){const dx=a[i*3]-cx,dy=a[i*3+1]-cy,dz=a[i*3+2]-cz;if(Math.sqrt(dx*dx+dy*dy+dz*dz)<radius)heatTargets[i]=(st==="thinking"?0.88:0.75)+Math.random()*(st==="thinking"?0.12:0.25);}
            }
          }
          if(pulsePower>0.05){
            const clusters = pulseKind.includes("memory") ? 4 : pulseKind.includes("error") ? 6 : 3;
            const radius = pulseKind.includes("error") ? 10 : 8;
            for(let k=0;k<clusters;k++){
              const cx=(Math.random()-.5)*22,cy=(Math.random()-.5)*22,cz=(Math.random()-.5)*22;
              for(let i=0;i<N;i++){const dx=a[i*3]-cx,dy=a[i*3+1]-cy,dz=a[i*3+2]-cz;if(Math.sqrt(dx*dx+dy*dy+dz*dz)<radius)heatTargets[i]=Math.max(heatTargets[i], pulseKind.includes("provider") ? 0.62 : 0.86 + pulsePower*0.12);}
            }
          }
        }
        for(let i=0;i<N;i++)heatValues[i]+=(heatTargets[i]-heatValues[i])*0.035;
        for(let i=0;i<N;i++){
          const h=heatValues[i];let r,g,b;
          if(h<0.25){r=0.20;g=1.00;b=0.55;}else if(h<0.50){r=0.20;g=0.55;b=1.00;}else if(h<0.70){r=1.00;g=0.80;b=0.10;}else if(st==="thinking"){r=1.00;g=0.08;b=0.12;}else{r=1.00;g=0.18;b=0.18;}
          heatColors[i*3]=r;heatColors[i*3+1]=g;heatColors[i*3+2]=b;
        }
        colorAttr.array.set(heatColors);colorAttr.needsUpdate=true;
        heatMat.opacity=Math.max(0.7,currentBright+bass*0.1+pulsePower*0.12);heatMat.size=currentSize+bass*0.06+pulsePower*0.08;
      } else {
        heatPoints.visible=false; points.visible=true;
        mat.opacity=currentBright+bass*0.08+pulsePower*0.1; mat.size=currentSize+bass*0.05+pulsePower*0.05;
        const colorLF = 0.04 + transitionEnergy * 0.06;
        const targetPC = pulsePower > 0.2 && pulseKind.includes("memory")
          ? new THREE.Color(0xffffff)
          : STATE_PARTICLE_COLORS[st];
        const targetLC = STATE_LINE_COLORS[st];
        mat.color.lerp(targetPC, colorLF);
        lineMat.color.lerp(targetLC, colorLF);

        // Nucleus color and pulse
        const nucColor = STATE_NUCLEUS_COLORS[st];
        const nucPulse = 0.85 + Math.sin(t * (st === "thinking" ? 8 : st === "error" ? 12 : 3)) * 0.15;
        nucleusLayers.forEach(({ mat: nm, baseOp }, i) => {
          nm.color.lerp(nucColor, colorLF * 1.5);
          const stateOp = st === "thinking" ? 1.4 : st === "listening" ? 1.2 : st === "speaking" ? 1.3 : st === "error" ? 1.5 : 1.0;
          nm.opacity = baseOp * nucPulse * stateOp * (1 + pulsePower * 0.3);
        });

        // Shockwave: temporarily enlarge outer corona
        if (shockwaveProgress > 0.01) {
          shockwaveProgress *= 0.94;
          const sw = shockwaveProgress;
          mat.size = currentSize + sw * 0.4;
        }
      }

      camera.position.x=Math.sin(t*0.02)*5; camera.position.y=Math.cos(t*0.03)*3;
      camera.lookAt(0,0,cloudZ*0.2);
      renderer.render(scene,camera);
    }

    animate();

    return () => {
      destroyed=true;
      canvas.removeEventListener("click",handleCanvasClick);
      canvas.removeEventListener("mousemove",handleMouseMove);
      window.removeEventListener("resize",onResize);
      renderer.dispose();
      [geo,lineGeo,heatGeo,hlGeoA,hlGeoB,trailGeo,memGeo].forEach(g=>g.dispose());
      [mat,lineMat,heatMat,hlMatA,hlMatB,trailMat,memMat].forEach(m=>m.dispose());
      nucleusLayers.forEach(({ mesh, mat: nm }) => { mesh.geometry.dispose(); nm.dispose(); scene.remove(mesh); });
      orbRings.forEach(({ mesh, mat: rm }) => { mesh.geometry.dispose(); rm.dispose(); scene.remove(mesh); });
    };
  }, [handleCanvasClick, handleMouseMove]);

  const getPopupStyle = (sx:number,sy:number): React.CSSProperties => {
    const pw=270,ph=170; let left=sx+20,top=sy-20;
    if(left+pw>window.innerWidth-10)left=sx-pw-20;
    if(top+ph>window.innerHeight-10)top=window.innerHeight-ph-10;
    if(top<60)top=60;
    return {position:"fixed",left,top,zIndex:25,pointerEvents:"none"};
  };
  const getDualStyle = (ax:number,ay:number,bx:number,by:number): React.CSSProperties => {
    const mx=(ax+bx)/2,my=(ay+by)/2; let left=mx-110,top=my-120;
    if(top<60)top=my+20; if(left<10)left=10; if(left+220>window.innerWidth-10)left=window.innerWidth-230;
    return {position:"fixed",left,top,zIndex:25,pointerEvents:"none"};
  };

  return (
    <>
      <canvas ref={canvasRef} style={{position:"absolute",inset:0,width:"100%",height:"100%",display:"block",cursor:"crosshair"}} />
      <canvas ref={lineCanvasRef} style={{position:"absolute",inset:0,width:"100%",height:"100%",pointerEvents:"none",zIndex:15}} />
      {popup&&!dualChannel&&(
        <div style={getPopupStyle(popup.screenX,popup.screenY)} className="orb-popup">
          <div className="orb-popup-inner">
            <div className="orb-popup-dot"/><div className="orb-popup-corner tl"/><div className="orb-popup-corner tr"/>
            <div className="orb-popup-corner bl"/><div className="orb-popup-corner br"/>
            <div className="orb-popup-nodeid">NODE #{String(popup.nodeId).padStart(4,"0")}</div>
            <div className="orb-popup-label">{popup.label}</div>
            <div className="orb-popup-desc">{popup.desc}</div>
            <div className="orb-popup-bar-row"><span className="orb-popup-bar-label">AKTIV</span><div className="orb-popup-bar-track"><div className="orb-popup-bar-fill" style={{width:`${popup.active}%`}}/></div></div>
            <div className="orb-popup-bar-row"><span className="orb-popup-bar-label">VERBDG</span><div className="orb-popup-bar-track"><div className="orb-popup-bar-fill" style={{width:`${popup.conn}%`}}/></div></div>
            <div className="orb-popup-bar-row"><span className="orb-popup-bar-label">ENERGIE</span><div className="orb-popup-bar-track"><div className="orb-popup-bar-fill" style={{width:`${popup.energy}%`}}/></div></div>
          </div>
        </div>
      )}
      {dualChannel&&(
        <div style={getDualStyle(dualChannel.screenAX,dualChannel.screenAY,dualChannel.screenBX,dualChannel.screenBY)} className="orb-dual-popup">
          <div className="orb-dual-inner">
            <div className="orb-dual-title">SYNAPTISCHER KANAL</div>
            <div className="orb-dual-nodes"><span>NODE #{String(dualChannel.nodeA).padStart(4,"0")}</span><span>NODE #{String(dualChannel.nodeB).padStart(4,"0")}</span></div>
            <div className="orb-dual-signal"><div className="orb-signal-pulse"/></div>
            <div className="orb-dual-signal"><div className="orb-signal-pulse reverse"/></div>
            <div className="orb-dual-latency">LATENZ: {dualChannel.latency} ms</div>
          </div>
        </div>
      )}
    </>
  );
}
