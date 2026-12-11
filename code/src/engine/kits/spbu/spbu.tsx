// ENGINE kit "spbu": an Indonesian petrol station (SPBU) + the places around it. Built from the analysis of a viral Indonesian
// 3D-stick-figure short (references/09_ANALISIS_REFERENSI_SPBU.md). Same style as the other kits: flat toon materials (lookToon),
// canvas-painted signs, ink outlines come from the post pass. All geometry is cheap primitives, built once.
// Props with a story state take a small *P pose object: Pump (display, eyes, flow-meter wheel, hose pulses), Scooter (fuel gauge,
// delivery box), Can (20 L test can), Doc (berita acara + PAS stamp), PoliceCar. Static scenery: <SpbuWorld/> and <GudangInside/>.
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {LOOK_RAMP as ramp, lookToon} from '../../look/look';
import {drawAsphalt, drawSidewalk, drawPegboard, drawWood, rep} from '../../look/draw';
import {Car, type CarP} from '../downtown/street';
import {PUMPS, CANOPY, CABLE_PTS, ZONES, PASAR_X, fmtRp, fmtL, type V3} from './spbuData';

const INK = '#241726', FONT = '"Archivo Black", Impact, sans-serif', toon = lookToon;
const cv = (w: number, h: number) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
const tex = (c: HTMLCanvasElement) => { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; };
const box = new THREE.BoxGeometry(1, 1, 1), cyl = new THREE.CylinderGeometry(1, 1, 1, 20), sph = new THREE.SphereGeometry(1, 16, 12), plane = new THREE.PlaneGeometry(1, 1), circ = new THREE.CircleGeometry(1, 24);

// ---------- painted textures (cached) ----------
const signCache = new Map<string, THREE.Texture>();
/** lettered sign: lines separated by \n, fitted to the plate */
const signTex = (text: string, bg = '#241726', fg = '#f2e3c0', w = 512, h = 128) => { const k = [text, bg, fg, w, h].join('|'); if (!signCache.has(k)) {
  const c = cv(w, h), g = c.getContext('2d')!, L = text.split('\n'); g.fillStyle = bg; g.fillRect(0, 0, w, h); g.lineWidth = h * 0.07; g.strokeStyle = fg; g.strokeRect(g.lineWidth, g.lineWidth, w - 2 * g.lineWidth, h - 2 * g.lineWidth);
  g.fillStyle = fg; g.textAlign = 'center'; g.textBaseline = 'middle'; let fs = (h * 0.62) / L.length; const fit = () => { g.font = `900 ${fs}px ${FONT}`; return Math.max(...L.map((s) => g.measureText(s).width)); };
  while (fit() > w * 0.86) fs -= 2; L.forEach((s, i) => g.fillText(s, w / 2, h / 2 + (i - (L.length - 1) / 2) * fs * 1.1)); signCache.set(k, tex(c)); } return signCache.get(k)!; };
const dispCache = new Map<string, THREE.Texture>();
/** pump display: navy panel, yellow digits. rp / liter already formatted ("121.347", "12,13") */
const dispTex = (rp: string, l: string) => { const k = rp + '|' + l; if (!dispCache.has(k)) {
  const c = cv(512, 300), g = c.getContext('2d')!; g.fillStyle = '#0d1b3e'; g.fillRect(0, 0, 512, 300); g.textBaseline = 'middle';
  g.fillStyle = '#e8f0ff'; g.font = `900 40px ${FONT}`; g.textAlign = 'left'; g.fillText('Rp', 26, 52); g.fillText('LITER', 26, 200);
  g.fillStyle = '#ffe24a'; g.textAlign = 'right'; let fs = 112; g.font = `900 ${fs}px ${FONT}`; while (g.measureText(rp).width > 380) { fs -= 4; g.font = `900 ${fs}px ${FONT}`; } g.fillText(rp, 490, 56);
  fs = 112; g.font = `900 ${fs}px ${FONT}`; while (g.measureText(l).width > 380) { fs -= 4; g.font = `900 ${fs}px ${FONT}`; } g.fillText(l, 490, 204); dispCache.set(k, tex(c)); } return dispCache.get(k)!; };
const gaugeTex = () => { const c = cv(256, 256), g = c.getContext('2d')!; g.fillStyle = '#17181f'; g.beginPath(); g.arc(128, 128, 124, 0, 7); g.fill(); g.fillStyle = '#f4efe2'; g.beginPath(); g.arc(128, 128, 108, 0, 7); g.fill();
  g.lineCap = 'round'; for (let i = 0; i <= 8; i++) { const a = -Math.PI * 0.5 - 1.0 + (i / 8) * 2.0, r0 = i % 4 === 0 ? 70 : 82; g.strokeStyle = i < 2 ? '#d8342a' : '#241726'; g.lineWidth = i % 4 === 0 ? 10 : 6; g.beginPath(); g.moveTo(128 + Math.cos(a) * r0, 128 + Math.sin(a) * r0); g.lineTo(128 + Math.cos(a) * 98, 128 + Math.sin(a) * 98); g.stroke(); }
  g.fillStyle = '#241726'; g.font = `900 34px ${FONT}`; g.textAlign = 'center'; g.fillText('E', 64, 176); g.fillText('F', 192, 176); g.beginPath(); g.arc(128, 128, 12, 0, 7); g.fill(); return tex(c); };
const docTex = () => { const c = cv(512, 680), g = c.getContext('2d')!; g.fillStyle = '#f6f1e2'; g.fillRect(0, 0, 512, 680); g.fillStyle = '#241726'; g.textAlign = 'center'; g.font = `900 40px ${FONT}`; g.fillText('BERITA ACARA', 256, 70); g.fillText('UJI TERA', 256, 118); g.font = `900 26px ${FONT}`; g.fillText('METROLOGI LEGAL', 256, 160);
  g.strokeStyle = '#3a63b8'; g.lineWidth = 5; for (let i = 0; i < 6; i++) { g.beginPath(); g.moveTo(46, 220 + i * 56); g.lineTo(420, 220 + i * 56); g.stroke(); g.strokeRect(440, 200 + i * 56, 28, 28); } return tex(c); };
const stampTex = () => { const c = cv(512, 256), g = c.getContext('2d')!; g.strokeStyle = '#d8342a'; g.fillStyle = '#d8342a'; g.lineWidth = 22; g.strokeRect(20, 20, 472, 216); g.font = `900 170px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('PAS', 256, 138); return tex(c); };
const skyTex = () => { const c = cv(1024, 512), g = c.getContext('2d')!, gr = g.createLinearGradient(0, 0, 0, 512); gr.addColorStop(0, '#3f86dc'); gr.addColorStop(0.55, '#8fc4f0'); gr.addColorStop(1, '#d8eefc'); g.fillStyle = gr; g.fillRect(0, 0, 1024, 512);
  let s = 7; const r = () => ((s = (s * 16807 + 11) % 2147483647) / 2147483647); g.fillStyle = 'rgba(255,255,255,.85)'; for (let i = 0; i < 9; i++) { const x = r() * 1024, y = 150 + r() * 170; for (let k = 0; k < 5; k++) { g.beginPath(); g.ellipse(x + k * 34 - 70, y + (k % 2) * 8, 60 + r() * 30, 22 + r() * 8, 0, 0, 7); g.fill(); } }
  const t = tex(c); t.wrapS = THREE.RepeatWrapping; t.repeat.set(2, 1); return t; };
const lightTex = () => { const c = cv(64, 64), g = c.getContext('2d')!, r = g.createRadialGradient(32, 32, 0, 32, 32, 32); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 64, 64); return tex(c); };

// ---------- materials (built once, on first render) ----------
let _M: any; const M = () => (_M ??= (() => { const flat = (c: string, gl = 0) => toon({color: c}, gl), basic = (c: any, o: any = {}) => new THREE.MeshBasicMaterial({color: c, ...o}); return {
  flat, basic, white: flat('#f1ede2'), teal: flat('#2a9a8c'), yellow: flat('#f4bc2a'), green: flat('#2a9d5c'), navy: flat('#101c3c'), black: flat('#1b1c24'), grey: flat('#9aa0a6'), metal: toon({color: '#c9ced6', emissive: '#2a2e36'}, 1.4),
  red: flat('#c8372a'), wood: flat('#8a5a32'), cream: flat('#e8dcc0'), tyre: flat('#26222a'), blue: flat('#3a7fd0'), grass: flat('#6fae4a'), trunk: flat('#6b4a32'), leaf: flat('#4f9a45'), leaf2: flat('#5fae52'), conc: flat('#d6d0c4'),
  concT: new THREE.MeshToonMaterial({gradientMap: ramp, map: rep(drawSidewalk('#c9c3b6'), 14, 6)}), asph: new THREE.MeshToonMaterial({gradientMap: ramp, map: rep(drawAsphalt('#5e606e'), 24, 3)}),
  sky: basic('#fff', {map: skyTex(), side: THREE.BackSide, fog: false, depthWrite: false}), glass: basic('#a8d4ee', {transparent: true, opacity: 0.35, depthWrite: false, side: THREE.DoubleSide}),
  lamp: basic(new THREE.Color(1.6, 1.5, 1.2)), ledG: basic(new THREE.Color(0.3, 2.2, 0.5)), ledR: basic(new THREE.Color(2.2, 0.3, 0.3)), ledB: basic(new THREE.Color(0.4, 0.9, 2.4)), pulse: basic(new THREE.Color(0.5, 1.7, 2.0)),
  screen: basic(new THREE.Color(0.6, 1.4, 2.2)), blob: basic('#000', {transparent: true, opacity: 0.3, depthWrite: false}), glow: basic('#ffd9a0', {map: lightTex(), transparent: true, opacity: 0.7, depthWrite: false, blending: THREE.AdditiveBlending, fog: false}),
  gauge: new THREE.MeshBasicMaterial({map: gaugeTex()}), doc: new THREE.MeshToonMaterial({gradientMap: ramp, map: docTex(), side: THREE.DoubleSide}), stamp: basic('#fff', {map: stampTex(), transparent: true, alphaTest: 0.2, side: THREE.DoubleSide}),
  peg: new THREE.MeshToonMaterial({gradientMap: ramp, map: drawPegboard()}), plank: new THREE.MeshToonMaterial({gradientMap: ramp, map: drawWood('#8a4a2a', {planks: 6, vertical: true})}),
  sign: (t: string, bg?: string, fg?: string, w?: number, h?: number) => new THREE.MeshBasicMaterial({map: signTex(t, bg, fg, w, h)}),
}; })());
const cbCache = new Map<string, any>(); const cb = (c: string) => { if (!cbCache.has(c)) cbCache.set(c, new THREE.MeshBasicMaterial({color: c})); return cbCache.get(c); };
const dispMatCache = new Map<string, any>(); const dispMat = (rp: string, l: string) => { const k = rp + '|' + l; if (!dispMatCache.has(k)) dispMatCache.set(k, new THREE.MeshBasicMaterial({map: dispTex(rp, l)})); return dispMatCache.get(k); };
let _sky: any; const skyGeo = () => (_sky ??= new THREE.CylinderGeometry(170, 170, 140, 24, 1, true));
const Sign: React.FC<{t: string; bg?: string; fg?: string; p: V3; s: [number, number]; ry?: number; px?: [number, number]}> = ({t, bg, fg, p, s, ry = 0, px}) => <mesh geometry={plane} material={M().sign(t, bg, fg, px?.[0], px?.[1])} position={p} rotation={[0, ry, 0]} scale={[s[0], s[1], 1]} />;
const B: React.FC<{m: any; p: V3; s: V3; r?: V3; shadow?: boolean}> = ({m, p, s, r = [0, 0, 0], shadow = true}) => <mesh geometry={box} material={m} position={p} rotation={r} scale={s} castShadow={shadow} receiveShadow />;
const Cy: React.FC<{m: any; p: V3; s: V3; r?: V3}> = ({m, p, s, r = [0, 0, 0]}) => <mesh geometry={cyl} material={m} position={p} rotation={r} scale={s} castShadow />;
const Sp: React.FC<{m: any; p: V3; s: V3}> = ({m, p, s}) => <mesh geometry={sph} material={m} position={p} scale={s} castShadow />;
const tube = (pts: V3[], r: number, seg = 28) => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map((q) => new THREE.Vector3(...q))), seg, r, 6, false);

// ============ PUMP ============
/** n = pump number on the plate; rp / liter = what the display shows (numbers); eyes 0..1 = googly eyes pop on the display; spin = flow-meter wheel angle (rad);
 *  pulse = phase 0..1 of the light pulses running along the hose (undefined = off); lit 0..1 = display on */
export type PumpP = {p: V3; ry?: number; n?: number; rp?: number; liter?: number; eyes?: number; spin?: number; pulse?: number; lit?: number};
const HOSE: V3[] = [[0.36, 1.62, 0], [0.64, 1.3, 0.1], [0.72, 0.8, 0.2], [0.5, 0.42, 0.3], [0.3, 0.3, 0.32]];
const hoseGeo = () => ((globalThis as any).__spbuHose ??= tube(HOSE, 0.024)); const hoseCurve = () => ((globalThis as any).__spbuHoseC ??= new THREE.CatmullRomCurve3(HOSE.map((q) => new THREE.Vector3(...q))));
export const Pump: React.FC<{c: PumpP}> = ({c}) => {
  const m = M(), on = c.lit ?? 1, e = c.eyes ?? 0, pulses = c.pulse === undefined ? [] : [0, 1, 2, 3, 4, 5].map((i) => hoseCurve().getPoint(((c.pulse as number) + i / 6) % 1));
  return (
    <group position={c.p} rotation={[0, c.ry ?? 0, 0]}>
      <B m={m.yellow} p={[0, 0.06, 0]} s={[0.82, 0.12, 0.58]} /><B m={m.white} p={[0, 0.6, 0]} s={[0.7, 0.96, 0.5]} /><B m={m.teal} p={[0, 1.02, 0]} s={[0.72, 0.16, 0.52]} />
      <B m={m.yellow} p={[0, 1.4, 0]} s={[0.78, 0.62, 0.52]} /><B m={m.green} p={[0, 1.76, 0]} s={[0.82, 0.08, 0.56]} />
      <B m={m.navy} p={[0, 1.4, 0.262]} s={[0.64, 0.46, 0.03]} shadow={false} />
      <mesh geometry={plane} material={on > 0.5 ? dispMat(fmtRp(c.rp ?? 0), fmtL(c.liter ?? 0)) : m.navy} position={[0, 1.4, 0.279]} scale={[0.58, 0.34, 1]} />
      {[-0.18, -0.06, 0.06, 0.18].map((x, i) => <B key={i} m={i === 3 ? cb('#f08a2a') : m.grey} p={[x, 1.13, 0.265]} s={[0.07, 0.05, 0.02]} shadow={false} />)}
      <Sign t={'POMPA ' + (c.n ?? 2)} bg="#f1ede2" fg="#2a6a5a" p={[0, 0.45, 0.255]} s={[0.4, 0.1]} px={[256, 64]} /><Sign t={'DILARANG\nMEROKOK'} bg="#f4bc2a" fg="#241726" p={[-0.2, 0.75, 0.255]} s={[0.2, 0.14]} px={[160, 112]} />
      <B m={m.black} p={[0.4, 1.0, 0]} s={[0.08, 0.34, 0.2]} />
      <mesh geometry={hoseGeo()} material={m.black} castShadow />
      <Cy m={m.black} p={[0.3, 0.26, 0.32]} s={[0.03, 0.14, 0.03]} r={[0, 0, 0.5]} />
      {pulses.map((q: any, i: number) => <mesh key={i} geometry={sph} material={m.pulse} position={[q.x, q.y, q.z]} scale={0.04} />)}
      <group position={[-0.2, 0.42, 0.262]} rotation={[0, 0, c.spin ?? 0]}>
        <Cy m={m.tyre} p={[0, 0, 0]} s={[0.17, 0.06, 0.17]} r={[Math.PI / 2, 0, 0]} />
        {[0, 1, 2].map((i) => <B key={i} m={m.yellow} p={[0, 0, 0.034]} s={[0.26, 0.04, 0.012]} r={[0, 0, i * Math.PI / 3]} shadow={false} />)}
      </group>
      {e > 0.01 && [-0.14, 0.14].map((x) => <group key={x} position={[x, 1.93, 0.18]} scale={e}>
        <Sp m={m.white} p={[0, 0, 0]} s={[0.1, 0.1, 0.06]} /><Sp m={m.black} p={[0, -0.01, 0.045]} s={[0.04, 0.045, 0.02]} /></group>)}
    </group>
  );
};

// ============ SCOOTER (ojol motor) ============
const Gauge: React.FC<{fuel: number}> = ({fuel}) => (
  <group rotation={[0, -Math.PI / 2, 0]}><group rotation={[-0.95, 0, 0]}>
    <mesh geometry={circ} material={M().gauge} scale={0.1} />
    <group position={[0, 0, 0.004]} rotation={[0, 0, 1.0 - 2.0 * Math.max(0, Math.min(1, fuel))]}><B m={M().red} p={[0, 0.045, 0]} s={[0.012, 0.09, 0.004]} shadow={false} /></group>
  </group></group>
);
export const Scooter: React.FC<{c: CarP}> = ({c}) => {
  const m = M(), col = useMemo(() => toon({color: c.col ?? '#c8432a'}, 1), [c.col]), sp = c.spin ?? 0, boxM = useMemo(() => toon({color: c.box ?? '#2f8a50'}, 0.5), [c.box]);
  return (
    <group position={c.p} rotation={[0, c.ry ?? 0, 0]}>
      <mesh geometry={circ} material={m.blob} rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.01, 0]} scale={[0.75, 0.3, 1]} />
      {[0.44, -0.42].map((x) => <group key={x} position={[x, 0.17, 0]} rotation={[Math.PI / 2, sp, 0]}><Cy m={m.tyre} p={[0, 0, 0]} s={[0.17, 0.07, 0.17]} /><Cy m={m.white} p={[0, 0, 0]} s={[0.1, 0.075, 0.1]} /><B m={m.tyre} p={[0, 0, 0]} s={[0.02, 0.078, 0.15]} shadow={false} /></group>)}
      <B m={col} p={[0.05, 0.22, 0]} s={[0.55, 0.07, 0.34]} />
      <Sp m={col} p={[-0.34, 0.42, 0]} s={[0.42, 0.26, 0.19]} /><B m={col} p={[0.3, 0.52, 0]} s={[0.07, 0.6, 0.3]} r={[0, 0, -0.22]} /><Sp m={col} p={[0.44, 0.36, 0]} s={[0.2, 0.1, 0.12]} />
      <B m={col} p={[0.36, 0.84, 0]} s={[0.1, 0.1, 0.3]} /><Cy m={m.black} p={[0.34, 0.9, 0]} s={[0.018, 0.5, 0.018]} r={[Math.PI / 2, 0, 0]} />
      <Sp m={m.lamp} p={[0.45, 0.86, 0]} s={[0.07, 0.07, 0.07]} /><B m={m.tyre} p={[-0.18, 0.63, 0]} s={[0.5, 0.07, 0.28]} />
      <group position={[0.3, 0.97, 0]}><Gauge fuel={c.fuel ?? 0.7} /></group>
      {c.box && <group position={[-0.58, 0.8, 0]}><B m={m.metal} p={[0, -0.22, 0]} s={[0.4, 0.04, 0.34]} /><B m={boxM} p={[0, 0, 0]} s={[0.42, 0.4, 0.4]} /><B m={m.white} p={[0, 0.215, 0]} s={[0.44, 0.03, 0.42]} shadow={false} /></group>}
    </group>
  );
};

// ============ POLICE CAR ============
export const PoliceCar: React.FC<{c: CarP}> = ({c}) => {
  const m = M(), fl = (c.lights ?? 0) > 0.5;
  return (<group>
    <Car c={{...c, col: c.col ?? '#e9ecf2'}} />
    <group position={c.p} rotation={[0, c.ry ?? 0, 0]}><B m={fl ? m.ledR : m.red} p={[-0.2, 1.78, -0.24]} s={[0.22, 0.1, 0.3]} /><B m={fl ? cb('#ffffff') : m.blue} p={[-0.2, 1.78, 0.24]} s={[0.22, 0.1, 0.3]} /><B m={m.black} p={[0.9, 0.78, 0]} s={[0.04, 0.12, 1.2]} shadow={false} /></group>
  </group>);
};

// ============ 20 L TEST CAN + BERITA ACARA ============
/** level 0..1 fill of the sight glass; the can is ~0.7 m tall */
export type CanP = {p: V3; level?: number; ry?: number};
export const Can: React.FC<{c: CanP}> = ({c}) => {
  const m = M(), lv = Math.max(0, Math.min(1, c.level ?? 0));
  return (<group position={c.p} rotation={[0, c.ry ?? 0, 0]}>
    <mesh geometry={circ} material={m.blob} rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.01, 0]} scale={0.3} />
    <Cy m={m.metal} p={[0, 0.28, 0]} s={[0.2, 0.56, 0.2]} /><Cy m={m.metal} p={[0, 0.62, 0]} s={[0.09, 0.14, 0.09]} /><Cy m={m.grey} p={[0, 0.58, 0]} s={[0.21, 0.03, 0.21]} />
    <Cy m={m.glass} p={[0.22, 0.38, 0]} s={[0.035, 0.34, 0.035]} />{lv > 0.01 && <Cy m={cb('#7fe0ff')} p={[0.22, 0.21 + lv * 0.17, 0]} s={[0.026, 0.17 * lv + 0.001, 0.026]} />}
    <Sign t="20 L" bg="#f4bc2a" fg="#241726" p={[0, 0.2, 0.202]} s={[0.22, 0.1]} px={[160, 72]} />
  </group>);
};
/** stamp 0..1 = PAS stamp slams on (pop) */
export type DocP = {p: V3; ry?: number; stamp?: number; s?: number};
export const Doc: React.FC<{c: DocP}> = ({c}) => { const m = M(), st = c.stamp ?? 0, k = c.s ?? 1;
  return (<group position={c.p} rotation={[0, c.ry ?? 0, 0]} scale={k}><mesh geometry={plane} material={m.doc} scale={[0.6, 0.8, 1]} />{st > 0.01 && <mesh geometry={plane} material={m.stamp} position={[0.05, -0.18, 0.004]} rotation={[0, 0, -0.18]} scale={[0.46 * (1 + (1 - st) * 1.2), 0.23 * (1 + (1 - st) * 1.2), 1]} />}</group>); };

// ============ SCENERY ============
const Tree: React.FC<{p: V3; s?: number}> = ({p, s = 1}) => { const m = M(); return (<group position={p} scale={s}><Cy m={m.trunk} p={[0, 0.9, 0]} s={[0.14, 1.8, 0.14]} /><Sp m={m.leaf} p={[0, 2.5, 0]} s={[1.0, 0.9, 1.0]} /><Sp m={m.leaf2} p={[0.45, 2.1, 0.2]} s={[0.7, 0.6, 0.7]} /><Sp m={m.leaf2} p={[-0.4, 2.2, -0.1]} s={[0.7, 0.65, 0.7]} /></group>); };
const Pole: React.FC<{x: number}> = ({x}) => { const m = M(); return (<group position={[x, 0, 12.6]}><Cy m={m.trunk} p={[0, 3.2, 0]} s={[0.1, 6.4, 0.1]} /><B m={m.trunk} p={[0, 6.0, 0]} s={[0.08, 0.08, 1.2]} /><B m={m.trunk} p={[0, 5.5, 0]} s={[0.08, 0.08, 0.9]} /></group>); };
const wires = (() => { const o: [V3, V3][] = []; for (const z of [-0.5, 0.5]) for (const [a, b] of [[-20, 10], [10, 40]]) o.push([[a, 6.0, 12.6 + z * 1.2], [b, 6.0, 12.6 + z * 1.2]]); return o; })();
const Wires: React.FC = () => { const m = M(), g = useMemo(() => wires.map(([a, b]) => tube([a, [(a[0] + b[0]) / 2, a[1] - 0.7, a[2]], b], 0.012, 12)), []); return <>{g.map((q, i) => <mesh key={i} geometry={q} material={m.black} />)}</>; };
const Canopy: React.FC = () => { const m = M(), W = CANOPY.x1 - CANOPY.x0, D = CANOPY.z1 - CANOPY.z0, cx = (CANOPY.x0 + CANOPY.x1) / 2, cz = (CANOPY.z0 + CANOPY.z1) / 2; return (<group>
  <B m={m.white} p={[cx, CANOPY.y + 0.2, cz]} s={[W, 0.3, D]} /><B m={m.teal} p={[cx, CANOPY.y + 0.2, CANOPY.z1 + 0.01]} s={[W + 0.04, 0.34, 0.06]} /><B m={m.yellow} p={[cx, CANOPY.y + 0.02, CANOPY.z1 + 0.01]} s={[W + 0.04, 0.08, 0.07]} />
  {[-5.6, 5.6].map((x) => [5.0, 9.8].map((z) => <group key={x + '_' + z}><Cy m={m.white} p={[x, CANOPY.y / 2, z]} s={[0.16, CANOPY.y, 0.16]} /><Cy m={m.yellow} p={[x, 0.3, z]} s={[0.17, 0.6, 0.17]} /></group>))}
  {PUMPS.map(([x, z], i) => <group key={i}><B m={m.lamp} p={[x, CANOPY.y - 0.04, z]} s={[0.9, 0.04, 0.5]} shadow={false} /><B m={m.conc} p={[x, 0.07, z]} s={[1.3, 0.14, 1.1]} /><B m={m.yellow} p={[x, 0.15, z + 0.55]} s={[1.3, 0.025, 0.05]} shadow={false} />
    {[-0.6, 0.6].map((dx) => <Cy key={dx} m={m.yellow} p={[x + dx, 0.5, z + 0.5]} s={[0.05, 1.0, 0.05]} />)}</group>)}
  <Cy m={m.red} p={[PUMPS[1][0] + 0.78, 0.36, PUMPS[1][1] + 0.1]} s={[0.09, 0.5, 0.09]} />
</group>); };
const Shops: React.FC = () => { const m = M(); return (<group>
  {/* bakso shop behind the pumps */}
  <B m={m.flat('#e8c07a')} p={[-6.75, 1.7, 1.8]} s={[5.5, 3.4, 2.4]} /><Sign t="BAKSO" bg="#c8372a" fg="#fbf3e0" p={[-6.75, 2.9, 3.01]} s={[3.0, 0.7]} />
  <B m={m.navy} p={[-8.4, 1.3, 3.02]} s={[1.5, 1.1, 0.04]} shadow={false} /><B m={m.navy} p={[-5.1, 1.3, 3.02]} s={[1.5, 1.1, 0.04]} shadow={false} />
  {/* pengawas booth: back wall, side wall, desk, chair (seat 0.46 m), red stool */}
  <B m={m.cream} p={[6.1, 1.35, 0.75]} s={[4.2, 2.7, 0.3]} /><B m={m.cream} p={[8.1, 1.35, 2.55]} s={[0.2, 2.7, 3.3]} /><B m={m.teal} p={[6.1, 2.75, 2.4]} s={[4.4, 0.1, 3.6]} />
  <Sign t="PENGAWAS" bg="#2a6a5a" fg="#fbf3e0" p={[6.1, 2.2, 0.92]} s={[1.5, 0.36]} />
  <B m={m.wood} p={[7.3, 0.7, 2.4]} s={[1.0, 0.06, 1.6]} /><B m={m.wood} p={[7.3, 0.35, 2.4]} s={[0.9, 0.7, 1.5]} /><B m={m.red} p={[7.3, 0.8, 2.9]} s={[0.1, 0.1, 0.08]} shadow={false} />
  <group position={[5.8, 0, 2.6]}><B m={m.black} p={[0, 0.46, 0]} s={[0.42, 0.07, 0.42]} /><B m={m.black} p={[0, 0.78, -0.2]} s={[0.4, 0.56, 0.06]} r={[-0.12, 0, 0]} /><Cy m={m.black} p={[0, 0.22, 0]} s={[0.04, 0.42, 0.04]} /><B m={m.black} p={[0, 0.03, 0]} s={[0.5, 0.04, 0.06]} /><B m={m.black} p={[0, 0.03, 0]} s={[0.06, 0.04, 0.5]} /></group>
  <Cy m={m.red} p={[5.8, 0.17, 3.3]} s={[0.2, 0.34, 0.2]} />
  {/* gudang (warehouse), door on the front */}
  <B m={m.cream} p={[-12, 1.5, 5.25]} s={[4.2, 3.0, 4.5]} /><B m={m.grey} p={[-12, 3.05, 5.25]} s={[4.5, 0.12, 4.8]} /><Sign t="GUDANG" bg="#e8c33a" fg="#241726" p={[-12, 2.55, 7.53]} s={[1.6, 0.4]} />
  <B m={m.teal} p={[-12, 1.0, 7.52]} s={[1.0, 2.0, 0.04]} shadow={false} />
  {/* price board near the road */}
  <Cy m={m.grey} p={[9.6, 1.6, 11.3]} s={[0.06, 3.2, 0.06]} /><Sign t={'BENSIN 10.000\nSOLAR 6.800'} bg="#1f6f5a" fg="#ffe24a" p={[9.6, 3.2, 11.34]} s={[1.5, 0.8]} px={[384, 192]} />
</group>); };
export const Warung: React.FC<{name?: string; fg?: string}> = ({name = 'WARUNG KOPI', fg = '#f4bc2a'}) => { const m = M(), [x, z] = ZONES.warung; return (<group>
  <B m={m.plank} p={[x, 1.6, 1.45]} s={[10, 3.2, 0.5]} /><B m={m.teal} p={[x, 3.0, 1.75]} s={[10.2, 0.4, 0.12]} /><Sign t={name} bg="#241726" fg={fg} p={[x, 2.45, 1.73]} s={[3.2, 0.7]} />
  {Array.from({length: 11}, (_, i) => <Sp key={i} m={m.lamp} p={[x - 4.5 + i * 0.9, 2.95 - (i % 2) * 0.08, 1.85]} s={[0.07, 0.07, 0.07]} />)}
  <pointLight position={[x, 2.4, z]} intensity={6} distance={9} decay={1.6} color="#ffb36a" />
  {Array.from({length: 3}, (_, i) => <mesh key={i} geometry={plane} material={m.glow} position={[x - 3 + i * 3, 2.7, 1.9]} scale={1.2} />)}
</group>); };
export const Bengkel: React.FC<{name?: string; bg?: string}> = ({name = 'BENGKEL MOTOR', bg = '#c8372a'}) => { const m = M(), [x, z] = ZONES.bengkel; return (<group>
  <B m={m.grey} p={[x + 1, 1.7, 0.9]} s={[14, 3.4, 1.4]} /><mesh geometry={plane} material={m.peg} position={[x - 1.5, 1.6, 1.62]} scale={[4.2, 2.1, 1]} />
  <B m={m.grey} p={[15, 1.7, 3]} s={[0.3, 3.4, 4.8]} /><B m={m.grey} p={[29, 1.7, 3]} s={[0.3, 3.4, 4.8]} /><B m={m.white} p={[x + 1, 3.5, 3]} s={[14.3, 0.2, 5]} /><Sign t={name} bg={bg} fg="#ffffff" p={[x + 1, 3.0, 5.52]} s={[4.4, 0.7]} />
  <B m={m.blue} p={[21.7, 0.5, 2.9]} s={[5.4, 1.0, 0.6]} /><B m={m.wood} p={[21.7, 1.02, 2.9]} s={[5.5, 0.06, 0.7]} />
  {[0, 1, 2].map((i) => <Cy key={i} m={m.tyre} p={[26.6, 0.12 + i * 0.24, 2.8]} s={[0.4, 0.24, 0.4]} />)}
  <B m={m.lamp} p={[x + 1, 3.35, 3]} s={[2.4, 0.05, 0.4]} shadow={false} /><pointLight position={[x + 1, 3.0, 3.2]} intensity={7} distance={9} decay={1.5} color="#fff0d4" />
</group>); };
/** the dark room inside the gudang (far away at x = -32): junction box with LEDs, a phone, a red wire. f = frame (LED blink) */
export const GudangInside: React.FC<{f?: number}> = ({f = 0}) => { const m = M(), [x, z] = ZONES.gudangIn, on = Math.floor(f / 8) % 2 === 0; return (<group>
  <B m={cb('#3a3226')} p={[x, 0, z]} s={[6, 0.1, 6]} shadow={false} /><B m={cb('#4a4034')} p={[x, 1.6, z - 3]} s={[6, 3.2, 0.2]} shadow={false} /><B m={cb('#40382c')} p={[x - 3, 1.6, z]} s={[0.2, 3.2, 6]} shadow={false} /><B m={cb('#40382c')} p={[x + 3, 1.6, z]} s={[0.2, 3.2, 6]} shadow={false} /><B m={cb('#2e281f')} p={[x, 3.2, z]} s={[6, 0.2, 6]} shadow={false} />
  <pointLight position={[x, 2.4, z - 1]} intensity={5} distance={8} decay={1.6} color="#ffb36a" />
  <group position={[x - 0.2, 1.2, z - 2.85]}><B m={m.black} p={[0, 0, 0]} s={[0.3, 0.22, 0.08]} /><Sp m={on ? m.ledG : m.black} p={[-0.08, 0.02, 0.05]} s={[0.025, 0.025, 0.02]} /><Sp m={m.ledR} p={[0, 0.02, 0.05]} s={[0.025, 0.025, 0.02]} /><Sp m={on ? m.black : m.ledB} p={[0.08, 0.02, 0.05]} s={[0.025, 0.025, 0.02]} /></group>
  <mesh geometry={tube([[x - 0.1, 1.2, z - 2.82], [x + 0.3, 1.0, z - 2.7], [x + 0.6, 0.8, z - 2.5]], 0.012, 10)} material={m.red} />
  <group position={[x + 0.65, 0.8, z - 2.45]} rotation={[0, 0, 0.1]}><B m={m.black} p={[0, 0, 0]} s={[0.1, 0.2, 0.012]} /><mesh geometry={plane} material={m.screen} position={[0, 0, 0.008]} scale={[0.085, 0.17, 1]} /></group>
</group>); };
/** the cable from pump 2 to the gudang, lying on the ground (the policeman follows it); pulse = phase of a light running along it */
export const Cable: React.FC<{pulse?: number}> = ({pulse}) => { const m = M(), g = useMemo(() => tube(CABLE_PTS, 0.016, 40), []), cu = useMemo(() => new THREE.CatmullRomCurve3(CABLE_PTS.map((q) => new THREE.Vector3(...q))), []);
  return (<group><mesh geometry={g} material={m.black} />{pulse !== undefined && [0, 1, 2, 3].map((i) => { const q = cu.getPoint(((pulse + i / 4) % 1)); return <mesh key={i} geometry={sph} material={m.pulse} position={[q.x, q.y + 0.02, q.z]} scale={0.04} />; })}</group>); };
/** shared scenery: sky, ground, road, trees, poles (no petrol parts) */
export const Ground: React.FC = () => { const m = M(); return (<group>
  <mesh geometry={skyGeo()} material={m.sky} position={[0, 40, 8]} />
  <mesh geometry={plane} material={m.grass} rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.03, 0]} scale={[400, 400, 1]} receiveShadow />
  <mesh geometry={plane} material={m.concT} rotation={[-Math.PI / 2, 0, 0]} position={[-2, 0.005, 6]} scale={[72, 12, 1]} receiveShadow />
  <mesh geometry={plane} material={m.asph} rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.006, 16.6]} scale={[240, 9.2, 1]} receiveShadow />
  <B m={m.conc} p={[0, 0.06, 12.05]} s={[240, 0.12, 0.3]} shadow={false} />{Array.from({length: 24}, (_, i) => <mesh key={i} geometry={plane} material={m.white} rotation={[-Math.PI / 2, 0, 0]} position={[-60 + i * 5, 0.012, 16.6]} scale={[2.2, 0.14, 1]} />)}
  {/* FIX test-run 48681843332: 2 pohon dipindah menjauhi tiang (10,-2) — pohon (11,-2) berdiri 1 m dari tiang dan
      menumpuk kanopinya di frame hook; (14,-1) di samping rambu. Posisi baru di rumput timur tikungan, tidak di jalan. */}
  {[[-9, -1.5, 1.1], [19, -3, 1.3], [-16, -2.5, 1.2], [31, -1.5, 1.2], [-31, -2, 1.1], [24, -2.5, 1.0]].map(([x, z, s], i) => <Tree key={i} p={[x, 0, z]} s={s} />)}
  {[-20, 10, 40].map((x) => <Pole key={x} x={x} />)}<Wires />
</group>); };
/** a petrol station: ground + canopy/pumps + shops + warung + bengkel */
export const SpbuWorld: React.FC = () => (<group><Ground /><Canopy /><Shops /><Warung /><Bengkel /></group>);
/** a kampung street without any petrol parts: ground + a warung + a workshop (names / colours are yours) */
export const KampungWorld: React.FC<{warung?: string; bengkel?: string; bengkelBg?: string}> = ({warung = 'WARUNG KOPI', bengkel = 'BENGKEL MOTOR', bengkelBg = '#c8372a'}) => (<group><Ground /><Warung name={warung} fg="#7fe0c8" /><Bengkel name={bengkel} bg={bengkelBg} /></group>);

/** SawahWorld (07_padi_salibu): 3 petak sawah + pematang + gubuk + papan + karung + sabit.
 *  Dibangun dari primitif kit (B/Cy/Sp/Sign/Ground); air = material glass kit. */
export const SawahWorld: React.FC = () => { const m = M(); return (<group><Ground />
  {/* bidang air tiap petak (y 0,02, di atas rumput) */}
  <mesh geometry={plane} material={m.basic('#2a7fb8', {transparent: true, opacity: 0.55, depthWrite: false})} rotation={[-Math.PI / 2, 0, 0]} position={[-9, 0.02, 0]} scale={[10, 7, 1]} />
  <mesh geometry={plane} material={m.basic('#2a7fb8', {transparent: true, opacity: 0.55, depthWrite: false})} rotation={[-Math.PI / 2, 0, 0]} position={[1, 0.02, 0]} scale={[8, 7, 1]} />
  <mesh geometry={plane} material={m.basic('#2a7fb8', {transparent: true, opacity: 0.55, depthWrite: false})} rotation={[-Math.PI / 2, 0, 0]} position={[11, 0.02, 0]} scale={[10, 7, 1]} />
  {/* pematang: strip tanah di depan petak + pembatas antar petak */}
  <B m={m.trunk} p={[-4.5, 0.06, 0]} s={[0.8, 0.12, 7]} shadow={false} />
  <B m={m.trunk} p={[5.5, 0.06, 0]} s={[0.8, 0.12, 7]} shadow={false} />
  {/* petak A: padi tinggi hijau (24 rumpun) */}
  {Array.from({length: 24}, (_, i) => { const x = -13.5 + (i % 8) * 1.3, z = -3 + Math.floor(i / 8) * 1.8; return (<group key={'a' + i}><Cy m={m.leaf} p={[x, 0.45, z]} s={[0.09, 0.9, 0.09]} />{i % 4 === 0 && <Sp m={m.flat('#d8b83a')} p={[x, 0.95, z]} s={[0.14, 0.2, 0.14]} />}</group>); })}
  {/* petak B: tunggul pendek + tunas hijau (16 rumpun) */}
  {Array.from({length: 16}, (_, i) => { const x = -2.5 + (i % 8) * 0.9, z = -2.5 + Math.floor(i / 8) * 2.2; return (<group key={'b' + i}><Cy m={m.flat('#7a5a32')} p={[x, 0.11, z]} s={[0.08, 0.22, 0.08]} /><Cy m={m.flat('#7ed321')} p={[x + 0.12, 0.17, z]} s={[0.035, 0.35, 0.035]} /></group>); })}
  {/* petak C: padi menguning (24 rumpun) */}
  {Array.from({length: 24}, (_, i) => { const x = 6.5 + (i % 8) * 1.3, z = -3 + Math.floor(i / 8) * 1.8; return (<group key={'c' + i}><Cy m={m.flat('#d8b83a')} p={[x, 0.4, z]} s={[0.09, 0.8, 0.09]} />{i % 4 === 0 && <Sp m={m.flat('#b8902a')} p={[x, 0.85, z]} s={[0.14, 0.2, 0.14]} />}</group>); })}
  {/* gubuk (x -9, z -5) */}
  <B m={m.wood} p={[-9, 0.8, -5]} s={[2.2, 1.6, 1.8]} /><B m={m.flat('#8a5a32')} p={[-9, 1.75, -5]} s={[2.8, 0.15, 2.4]} r={[0, 0, 0.22]} /><B m={m.flat('#a86a3a')} p={[-9, 1.75, -5]} s={[2.8, 0.15, 2.4]} r={[0, 0, -0.22]} />
  {/* papan PANEN + papan ILUSTRASI */}
  <Cy m={m.trunk} p={[2.2, 0.6, 2.4]} s={[0.05, 1.2, 0.05]} /><Cy m={m.trunk} p={[3.8, 0.6, 2.4]} s={[0.05, 1.2, 0.05]} />
  <Sign t={'PANEN 1\n8 KARUNG'} bg="#241726" fg="#f2e3c0" p={[3, 1.3, 2.4]} s={[2.2, 0.9]} />
  <Cy m={m.trunk} p={[7.2, 0.6, 2.4]} s={[0.05, 1.2, 0.05]} /><Cy m={m.trunk} p={[8.8, 0.6, 2.4]} s={[0.05, 1.2, 0.05]} />
  <Sign t={'POTONG 20 CM\n7 HARI, 3 CM'} bg="#2a7fb8" fg="#fbf7ee" p={[8, 1.3, 2.4]} s={[2.6, 0.9]} />
  {/* karung panen kedua (5) di petak C depan */}
  {[0, 1, 2, 3, 4].map((i) => <B key={'k' + i} m={m.flat(i % 2 ? '#f2c230' : '#e8dcc0')} p={[11.5 + (i % 3) * 0.8, 0.25 + Math.floor(i / 3) * 0.5, 3.2]} s={[0.7, 0.5, 0.5]} />)}
  <Sign t="5 KARUNG" bg="#f4bc2a" fg="#241726" p={[12.5, 1.15, 3.2]} s={[1.8, 0.5]} />
  {/* sabit di tonggak kayu (x -1, z 4,2) */}
  <Cy m={m.trunk} p={[-1, 0.6, 4.2]} s={[0.1, 1.2, 0.1]} /><B m={m.flat('#c9ced6')} p={[-0.8, 1.25, 4.2]} s={[0.5, 0.06, 0.12]} r={[0, 0, 0.5]} />
</group>); };

/** TikunganWorld (08_target_fixation): jalan aspal 2 lajur + tikungan kanan + tiang + papan + rambu + lapangan latihan + bengkel kecil.
 *  Dibangun dari primitif kit (B/Cy/Sp/Sign/Ground) seperti SawahWorld; aspal = flat '#474542' (palet VISUALISASI §2, tanpa tekstur
 *  karena UV cincin tikungan tidak se-skala dengan jalan lurus). Denah VISUALISASI §3: x kanan/timur, z ke kamera, kamera z 9..12.
 *  Jalan lurus x -18..+8 (z -4..2), tikungan kanan = cincin seperempat lingkaran pusat (8,5) jari-jari 3..9 yang membelok
 *  ke +z (ke arah kamera) lalu lurus lagi x 11..17, z 5..10. Tiang berdiri DI jalan di tepi tikungan (10,-2) — sesuai
 *  cerita (satu-satunya benda di jalan, yang ditabrak) — bukan di bahu jalan. f = frame lama (dari set.tsx):
 *  fellAt = frame kata 'tunggul' di shot tunggul (tiang ditebang -> tinggal tunggul), flipAt = frame kata 'nol'
 *  di shot montase (papan 7 -> 0). Diagram ILUSTRASI S9 + stang S10 bukan mesh dunia: diagram = overlay 2D,
 *  stang = bagian motor Scooter; keduanya hanya jangkar kamera (props). */
export const TikunganWorld: React.FC<{f: number; fellAt: number; flipAt: number; bengkel?: string}> = ({f, fellAt, flipAt, bengkel = 'BENGKEL KECIL'}) => {
  const m = M();
  const ring = useMemo(() => new THREE.RingGeometry(3, 9, 32, 1, 0, Math.PI / 2), []);
  const cone = useMemo(() => new THREE.ConeGeometry(0.16, 0.45, 12), []);
  const arrowHead = useMemo(() => new THREE.ConeGeometry(0.18, 0.42, 12), []);
  const felled = f >= fellAt, flipped = f >= flipAt, ledOn = Math.floor(f / 12) % 2 === 0;
  const asphalt = m.flat('#474542'), markYellow = m.flat('#f2c230');
  return (<group><Ground />
    {/* bahu rumput hijau #6b7f37 (palet VISUALISASI §2) menutup trotoar beton kit di area terlihat */}
    <mesh geometry={plane} material={m.flat('#6b7f37')} rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.012, 2.5]} scale={[60, 13, 1]} receiveShadow />
    {/* jalan lurus x -18..+8, z -4..2 */}
    <mesh geometry={plane} material={asphalt} rotation={[-Math.PI / 2, 0, 0]} position={[-5, 0.02, -1]} scale={[26, 6, 1]} receiveShadow />
    {/* tikungan kanan: cincin pusat (8,5), dari (8,-1) membelok ke (14,5) menuju kamera */}
    <mesh geometry={ring} material={asphalt} rotation={[-Math.PI / 2, 0, 0]} position={[8, 0.02, 5]} receiveShadow />
    {/* lanjutan tikungan ke arah kamera x 11..17, z 5..10 */}
    <mesh geometry={plane} material={asphalt} rotation={[-Math.PI / 2, 0, 0]} position={[14, 0.02, 7.5]} scale={[6, 5, 1]} receiveShadow />
    {/* garis kuning ganda di tengah jalan lurus */}
    <B m={markYellow} p={[-4.5, 0.03, -1.15]} s={[25, 0.02, 0.12]} shadow={false} />
    <B m={markYellow} p={[-4.5, 0.03, -0.85]} s={[25, 0.02, 0.12]} shadow={false} />
    {/* garis kuning mengikuti tikungan (3 segmen singgung busur, putar = sudut busur + 90°) */}
    {[[13.2, 2.0, 2.09], [12.24, 0.76, 2.36], [11, -0.2, 2.62]].map(([x, z, a], i) => <B key={'mk' + i} m={markYellow} p={[x, 0.03, z]} s={[1.3, 0.02, 0.14]} r={[0, a, 0]} shadow={false} />)}
    {/* garis START latihan (cat putih, x -6, z 3,6) di tepi lapangan */}
    <B m={m.white} p={[-6, 0.03, 3.6]} s={[2.4, 0.02, 0.18]} shadow={false} />
    {/* cone latihan di lapangan (x -12..-4, z 4,0/4,4) */}
    {[[-12, 4.0], [-10, 4.4], [-8, 4.0], [-6, 4.4], [-4, 4.0]].map(([x, z], i) => <mesh key={'cone' + i} geometry={cone} material={m.flat('#e8662a')} position={[x, 0.225, z]} castShadow />)}
    {/* TIANG di tikungan (10,-2): batang cokelat + daun lebat, titik hijau tertinggi di jalan abu; hilang setelah ditebang */}
    {!felled && (<group>
      <Cy m={m.flat('#7a5a32')} p={[10, 0.03, -2]} s={[0.55, 0.06, 0.55]} />
      <Cy m={m.trunk} p={[10, 2.2, -2]} s={[0.22, 4.4, 0.22]} />
      <Sp m={m.leaf} p={[10, 5.0, -2]} s={[1.5, 1.25, 1.5]} /><Sp m={m.leaf2} p={[11.1, 4.45, -1.7]} s={[1.0, 0.85, 1.0]} /><Sp m={m.leaf2} p={[8.9, 4.55, -2.3]} s={[1.05, 0.9, 1.05]} />
    </group>)}
    {/* TUNGGUL setinggi lutut di titik yang sama, muncul setelah tiang ditebang */}
    {felled && (<group>
      <Cy m={m.flat('#7a5a32')} p={[10, 0.25, -2]} s={[0.22, 0.5, 0.22]} />
      <Cy m={m.flat('#c9a06a')} p={[10, 0.51, -2]} s={[0.2, 0.04, 0.2]} />
    </group>)}
    {/* PAPAN hitung hari di kaki tiang (9,-2): 7 HARI -> 0 HARI saat kata 'nol' di montase */}
    <Cy m={m.trunk} p={[8.4, 0.6, -2]} s={[0.05, 1.2, 0.05]} /><Cy m={m.trunk} p={[9.6, 0.6, -2]} s={[0.05, 1.2, 0.05]} />
    <B m={m.flat('#241726')} p={[9, 1.3, -2]} s={[1.75, 0.9, 0.05]} />
    <Sign t={flipped ? '0 HARI\nTANPA TABRAKAN' : '7 HARI\nTANPA TABRAKAN'} bg="#241726" fg="#f2e3c0" p={[9, 1.3, -1.97]} s={[1.7, 0.85]} px={[512, 256]} />
    {/* RAMBU raksasa (12,-1): papan merah + panah ke tiang + lampu merah berkedip tipis */}
    <Cy m={m.grey} p={[11.2, 1.35, -1]} s={[0.06, 2.7, 0.06]} /><Cy m={m.grey} p={[12.8, 1.35, -1]} s={[0.06, 2.7, 0.06]} />
    <B m={m.white} p={[12, 2.0, -1]} s={[2.5, 1.4, 0.06]} />
    <Sign t={'JANGAN LIHAT\nTIANG'} bg="#c0392b" fg="#ffffff" p={[12, 2.0, -0.96]} s={[2.4, 1.3]} px={[512, 256]} />
    <B m={m.flat('#c0392b')} p={[12.1, 1.15, -0.95]} s={[1.2, 0.14, 0.04]} shadow={false} />
    <mesh geometry={arrowHead} material={m.flat('#c0392b')} position={[11.35, 1.15, -0.95]} rotation={[0, 0, Math.PI / 2]} castShadow />
    {ledOn ? <Sp m={m.ledR} p={[13.35, 2.55, -0.95]} s={[0.07, 0.07, 0.07]} /> : <Sp m={m.black} p={[13.35, 2.55, -0.95]} s={[0.07, 0.07, 0.07]} />}
    {/* BENGKEL KECIL (x -12, z -8): bangunan + atap seng miring + pintu + papan nama + 2 ban */}
    <B m={m.flat('#9aa0a6')} p={[-12, 1.3, -8]} s={[4.5, 2.6, 3.0]} />
    <B m={m.flat('#474542')} p={[-12, 2.72, -8]} s={[5.0, 0.16, 3.5]} r={[0, 0, 0.06]} />
    <B m={m.flat('#2c3449')} p={[-12, 1.0, -6.48]} s={[1.2, 2.0, 0.06]} shadow={false} />
    <Sign t={bengkel} bg="#474542" fg="#ffffff" p={[-12, 2.2, -6.44]} s={[3.4, 0.5]} />
    {[0, 1].map((i) => <Cy key={'ty' + i} m={m.tyre} p={[-9.4, 0.12 + i * 0.24, -6.9]} s={[0.38, 0.24, 0.38]} />)}
  </group>); };


// ============ PASAR (market) ============
const tmCache = new Map<string, any>(); const tm = (c: string) => { if (!tmCache.has(c)) tmCache.set(c, toon({color: c}, 0)); return tmCache.get(c); };
const GOODS: Record<string, string[]> = {buah: ['#e8452c', '#f2b92a', '#7bbf3a'], sayur: ['#3f9a3f', '#5fae52', '#2f7a3a'], ikan: ['#aab4c0', '#8895a6', '#c3ccd6'], bumbu: ['#e0a22a', '#a8321a', '#d9c27a'], kelontong: ['#3a7fd0', '#f2c230', '#e0507a']};
/** one market stall at x: counter, back wall, striped awning, a heap of goods, a sign. goods = buah | sayur | ikan | bumbu | kelontong */
export const Stall: React.FC<{x: number; name: string; awn?: [string, string]; goods?: string}> = ({x, name, awn = ['#d8342a', '#fbf3e0'], goods = 'buah'}) => { const m = M(), cols = GOODS[goods] ?? GOODS.buah; return (<group>
  <B m={m.cream} p={[x, 1.3, 1.45]} s={[5, 2.6, 0.3]} /><B m={m.wood} p={[x, 0.45, 3.2]} s={[4, 0.9, 0.6]} /><B m={m.wood} p={[x, 0.92, 3.2]} s={[4.1, 0.06, 0.7]} />
  {[-2.2, 2.2].map((dx) => <Cy key={dx} m={m.grey} p={[x + dx, 1.3, 4.9]} s={[0.05, 2.6, 0.05]} />)}{[-2.2, 2.2].map((dx) => <Cy key={'b' + dx} m={m.grey} p={[x + dx, 1.3, 1.9]} s={[0.05, 2.6, 0.05]} />)}
  {Array.from({length: 8}, (_, i) => <B key={i} m={tm(i % 2 ? awn[1] : awn[0])} p={[x - 2.19 + i * 0.625, 2.62, 3.4]} s={[0.625, 0.07, 3.3]} r={[0.1, 0, 0]} />)}
  {Array.from({length: 12}, (_, i) => { const gx = x - 1.5 + (i % 6) * 0.6, gz = 3.05 + Math.floor(i / 6) * 0.3; return goods === 'ikan' ? <Sp key={i} m={tm(cols[i % 3])} p={[gx, 1.02, gz]} s={[0.22, 0.07, 0.09]} /> : <Sp key={i} m={tm(cols[i % 3])} p={[gx, 1.04, gz]} s={[0.12, 0.12, 0.12]} />; })}
  {goods === 'ikan' && <B m={m.white} p={[x, 0.97, 3.2]} s={[3.8, 0.04, 0.6]} />}
  <Sign t={name} bg="#241726" fg="#f4bc2a" p={[x, 2.2, 1.62]} s={[2.8, 0.55]} />
</group>); };
const STALLS: {name: string; awn: [string, string]; goods: string}[] = [{name: 'BUAH SEGAR', awn: ['#d8342a', '#fbf3e0'], goods: 'buah'}, {name: 'SAYUR MAMA', awn: ['#2f8a50', '#fbf3e0'], goods: 'sayur'}, {name: 'IKAN PAK DIN', awn: ['#3a7fd0', '#fbf3e0'], goods: 'ikan'}, {name: 'BUMBU RAMAI', awn: ['#e0a22a', '#fbf3e0'], goods: 'bumbu'}, {name: 'KELONTONG', awn: ['#7a3aa8', '#fbf3e0'], goods: 'kelontong'}];
/** a traditional market: ground + road + 5 stalls (names / awnings / goods overridable) */
export const PasarWorld: React.FC<{stalls?: {name: string; awn?: [string, string]; goods?: string}[]}> = ({stalls}) => (<group><Ground />{PASAR_X.map((x, i) => { const st = {...STALLS[i], ...(stalls?.[i] ?? {})}; return <Stall key={x} x={x} name={st.name} awn={st.awn as [string, string]} goods={st.goods} />; })}</group>);
