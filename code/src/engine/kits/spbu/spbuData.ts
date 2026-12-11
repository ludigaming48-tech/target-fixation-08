// ENGINE kit "spbu": layout + checker data for the Indonesian petrol-station set. PURE data (no canvas / THREE materials) so the
// checkers (gates.ts, run in plain node) can import it through '@story/solids'.
// World: x right, z toward the camera (people stand at z 2..16, like the downtown street).  One long set, cut between ZONES:
//   warung kopi (x -24) | gudang (x -12) | SPBU forecourt + canopy (x -9..9) | pengawas booth (x 6) | bengkel (x 22) | road (z 12..20)
//   gudang INTERIOR is a separate dark room far away (x -32) so the camera can cut inside without being inside the outer walls.
type Box = [number, number, number, number, number, number, string];
export type V3 = [number, number, number];
export const ZONES = {
  forecourt: [0, 8] as [number, number], warung: [-24, 4] as [number, number], gudang: [-12, 8.4] as [number, number], gudangIn: [-32, 8] as [number, number],
  booth: [6, 3] as [number, number], bengkel: [21, 4] as [number, number], road: [0, 14.6] as [number, number],
};
/** pumps: x, z (display faces +z). POMPA 1..3 */
export const PUMPS: [number, number][] = [[-3.2, 7.2], [0, 7.2], [3.2, 7.2]];
export const CANOPY = {x0: -6.2, x1: 6.2, z0: 4.6, z1: 10.2, y: 3.5};
/** glow sprites (Video.tsx LAMPS) and light shafts for this set */
export const LAMPS: V3[] = PUMPS.map(([x, z]) => [x, 3.36, z] as V3).concat([[-22, 2.55, 2.4], [-24, 2.55, 2.4], [-26, 2.55, 2.4]]);
export const SHAFTS: [number, number][] = [[-2, 5.5], [2.5, 9]];
/** gate waivers need a human reason; the SPBU kit needs none */
export const CABLE_PTS: V3[] = [[0, 0.02, 7.7], [-0.4, 0.02, 9.3], [-3.5, 0.02, 10.6], [-8, 0.02, 10.0], [-10.8, 0.02, 9.4], [-11.9, 0.02, 8.6]];
/** footprint half sizes for the logic checker (CarP.hl / hw) */
export const SCOOTER = {hl: 0.58, hw: 0.2};
export const POLICE_CAR = {hl: 2.12, hw: 0.88};
/** scooter seat for a rider (PersonP: sit + inCar): world position from a scooter pose {p, ry} */
export const seatOnScooter = (c: {p: V3; ry?: number}): V3 => { const r = c.ry ?? 0, lx = -0.12; return [c.p[0] + lx * Math.cos(r), 0.06, c.p[2] - lx * Math.sin(r)]; };

/** Indonesian number formats: 121.347 (thousands dot), 12,13 (decimal comma) */
export const fmtRp = (n: number) => Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, '.');
export const fmtL = (l: number) => l.toFixed(2).replace('.', ',');
export const PRICE = 10000;   // Rp per litre (shown on the price board)
/** what a pump display shows for a fill. honest: litres = u * target. cheat: the number runs ahead (gain > 1), the can fills only `real` litres */
export const pumpShow = (u: number, target = 20, gain = 1) => { const l = Math.min(target, u * target * gain); return {liter: l, rp: l * PRICE}; };

/** pasar (market): 5 stalls in a row, counter in front, seller behind (z 2.3), customers in front (z 4.4); aisle z 6..10 */
export const PASAR_X = [-16, -8, 0, 8, 16];
export const pasarSolids = (): Box[] => PASAR_X.flatMap((x, i) => [[x - 2, x + 2, 0, 0.9, 2.9, 3.5, 'counter ' + (i + 1)] as Box, [x - 2.5, x + 2.5, 0, 2.6, 1.3, 1.6, 'bldg stall ' + (i + 1)] as Box]);
/** solids SawahWorld (07_padi_salibu): gubuk, 2 papan, karung, tonggak sabit */
export function sawahSolids(): Box[] {
  return [[-10.1, -7.9, 0, 1.9, -5.9, -4.1, 'bldg gubuk'], [2, 4, 0, 1.8, 2.3, 2.5, 'papan panen'], [7, 9, 0, 1.8, 2.3, 2.5, 'papan ilustrasi'],
    [11.9, 13.6, 0, 1.0, 2.9, 3.5, 'karung'], [-1.3, -0.7, 0, 1.3, 4.0, 4.4, 'tonggak sabit']];
}
/** solids TikunganWorld (08_target_fixation): bengkel kecil di belakang jalan + tiang/tunggul/papan/rambu di tikungan.
 *  Tiang + tunggul berbagi tapak (10,-2): keduanya kotak tipis (tebal 0,3-0,44 m) supaya bidikan kamera CU ke
 *  titiknya tidak tertutup ekor segmen 0,3 m pemeriksa OCCL. Papan/rambu papan tipis (0,12 m). Tidak ada solid
 *  di antara kamera (z 6..12) dan subjek: semua kotak di z <= -0,94 (di belakang garis jalan). */
export function tikunganSolids(): Box[] {
  return [[-14.25, -9.75, 0, 2.6, -9.5, -6.5, 'bldg bengkel'],
    [9.78, 10.22, 0, 4.4, -2.15, -1.85, 'tiang'], [9.78, 10.22, 0, 0.55, -2.22, -1.78, 'tunggul'],
    [8.2, 9.8, 0, 1.75, -2.06, -1.94, 'papan'], [10.8, 13.2, 0.6, 2.7, -1.06, -0.94, 'rambu']];
}
/** collision solids [x0, x1, y0, y1, z0, z1, name] for LOGIC / CAMIN / OCCL (same format as townSolids) */
export function spbuSolids(): Box[] {
  const o: Box[] = [];
  PUMPS.forEach(([x, z], i) => o.push([x - 0.4, x + 0.4, 0, 1.75, z - 0.3, z + 0.3, 'pump ' + (i + 1)]));
  for (const x of [-5.6, 5.6]) for (const z of [5.0, 9.8]) o.push([x - 0.16, x + 0.16, 0, CANOPY.y, z - 0.16, z + 0.16, 'canopy pillar']);
  o.push([CANOPY.x0, CANOPY.x1, CANOPY.y, CANOPY.y + 0.5, CANOPY.z0, CANOPY.z1, 'canopy roof']);
  o.push([-9.5, -4, 0, 3.4, 0.6, 3.0, 'bldg bakso'], [4, 8.2, 0, 2.7, 0.6, 0.9, 'bldg booth back'], [8.0, 8.2, 0, 2.7, 0.9, 4.2, 'bldg booth side'], [6.8, 7.8, 0, 0.78, 1.6, 3.2, 'desk'], [5.55, 6.05, 0, 0.34, 3.05, 3.55, 'stool']);
  o.push([-14.2, -9.8, 0, 3.0, 3, 7.5, 'bldg gudang']);
  o.push([-29, -19, 0, 3.2, 1.2, 1.7, 'bldg warung']);
  o.push([15, 29, 0, 3.6, 0.2, 1.6, 'bldg bengkel'], [19, 24.4, 0, 1.0, 2.6, 3.2, 'counter'], [26, 27.2, 0, 0.9, 2.2, 3.4, 'tyres']);
  return o;
}
