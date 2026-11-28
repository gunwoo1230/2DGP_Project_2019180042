// Boss rage (this game): status/rage without the body, the eyes and the floor, so it can sit on any sprite's head.
// Adapted from pixelfx status/rage (MIT). The shaded, outlined anger mark and the embers are
// adapted from Sprite Fusion's open-source heal and fire (https://www.spritefusion.com/pixel-art-vfx/heal),
// MIT License, Copyright (c) 2026 Hugo Duprez.
import { fit, hex, rand, TAU } from "../../core/index.js";
import { icon, bitmap, travel } from "./_lib.js";

export const meta = {
  name: "Boss rage",
  desc: "Anger mark throbbing at the temple, steam jets and stress lines round the head on every heartbeat. Effect only: no body, eyes or floor.",
  tags: ["status", "rage", "anger", "loop", "head"],
  size: [80, 80],
  origin: [40, 70],
  duration: 1.2,
  loop: true,
  fps: 30,
  bg: "ground",
  actor: 2,
  options: {
    palette: ["#1a0208", "#4a0612", "#8a0c1c", "#c81828", "#ff3040", "#ff7a7a", "#ffc8c8", "#ffffff"],
    heat: ["#5a0a0a", "#c8281a", "#ff7a2a", "#ffd27a"],
    steam: "#f2e8ee",
    seed: 6,
  },
};

const D = meta.duration, LUB = 0.05, DUB = 0.29, G = 760;
const pulse = (t, at, w = 0.06) => Math.exp(-((((((t - at) % D) + D + D / 2) % D - D / 2) / w) ** 2));
const beat = (t) => pulse(t, LUB) + 0.65 * pulse(t, DUB);
// how long after the last lub or dub it is
const since = (t, at) => (((t - at) % D) + D) % D;
// the body judders for a moment on each beat
const shaking = (t) => since(t, LUB - 0.02) < 0.13 || since(t, DUB - 0.02) < 0.09;

// the anger mark: four curves round a cross-shaped gap, at two sizes for the throb
const MARK = [
  bitmap(["..#.#..", "..#.#..", "##...##", ".......", "##...##", "..#.#..", "..#.#.."]),
  bitmap(["...#.#...", "...#.#...", "..##.##..", "###...###", ".........", "###...###", "..##.##..", "...#.#...", "...#.#..."]),
];

export function draw(p, t, o) {
  const C = fit(o.palette, 8), a = o.actor, b = beat(t), steam = hex(o.steam);
  const shake = shaking(t), dx = shake ? (Math.floor(t * 60) % 2 ? 1 : -1) : 0, dy = shake && since(t, LUB - 0.02) < 0.06 ? -1 : 0;
  // the anger mark throbbing at the temple: big on the lub, smaller on the dub
  const big = pulse(t, LUB + 0.02, 0.05) > 0.35 || pulse(t, DUB + 0.02, 0.04) > 0.6;
  const mx = a.x + a.w * 0.86 + dx, my = a.y + 3 + dy;
  icon(p, mx, my, 5, MARK[big ? 1 : 0], [C[0], C[3], C[4], C[5]]);
  p.px(mx - (big ? 3 : 2), my - (big ? 3 : 2), C[6]);
  p.glow(mx, my, 8, C[4], 0.25 + 0.4 * b);
  // steam jetting off the head in short bursts after each beat
  for (const [at, n, power] of [[LUB + 0.04, 7, 1], [DUB + 0.04, 4, 0.75]])
    for (const side of [-1, 1])
      for (let i = 0; i < n; i++) {
        const age = since(t, at + i * 0.016), life = 0.22 + 0.12 * rand(i, side, 3);
        if (age >= life) continue;
        const u = age / life, ang = -Math.PI / 2 + side * (0.5 + 0.2 * rand(i, side, 5)), sp = (90 + 40 * rand(i, side, 7)) * power;
        const x = side * a.w * 0.36 + Math.cos(ang) * travel(sp, 0, 7, age), y = a.y + 3 + Math.sin(ang) * travel(sp, 0, 7, age) - 8 * age;
        const rad = (1 + 3.2 * Math.sqrt(u)) * (0.8 + 0.4 * rand(i, side, 9)), k = Math.min(1, u * 12) * Math.pow(1 - u, 2);
        p.disc(x, y, rad, steam, 0.7 * k);
        p.disc(x - rad * 0.2, y - rad * 0.25, rad * 0.6, 0xffffffff, 0.6 * k);
        if (u < 0.3) p.dot(x, y, 0xffffffff, 1 - u / 0.3);
      }
  // jagged stress lines flashing out round the head on the beat
  for (const [at, n, len] of [[LUB, 8, 7], [DUB, 6, 5]]) {
    const age = since(t, at);
    if (age > 0.2) continue;
    const k = age / 0.2;
    for (let i = 0; i < n; i++) {
      const ang = -Math.PI / 2 + ((i + 0.5) / n - 0.5) * 4.4, r0 = 15 + 6 * k, ca = Math.cos(ang), sa = Math.sin(ang), cx = 0, cy = a.y + 12;
      const pts = [];
      for (let j = 0; j <= 3; j++) {
        const r = r0 + (j / 3) * len, off = j % 2 ? 1.3 : -0.4;
        pts.push([cx + ca * r - sa * off, cy + sa * r + ca * off]);
      }
      p.polyline(pts, (u) => (u > 0.66 ? C[7] : u > 0.33 ? C[5] : C[4]), 1.2 - k);
      p.glowLine(pts[0][0], pts[0][1], pts[3][0], pts[3][1], 3, C[4], 0.3 * (1 - k));
    }
  }
  // the beat flares red light round the head
  p.glow(0, a.y + 10, 26, C[4], 0.12 + 0.4 * b);
}
