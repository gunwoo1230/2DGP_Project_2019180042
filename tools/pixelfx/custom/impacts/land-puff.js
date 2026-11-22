// 기본 착지 먼지 (이 게임용): 보통 높이에서 내려앉을 때 납작한 먼지 고리가 퍼지고 양옆으로 낮게 먼지가 깔림.
// 높이 떨어질 때는 impacts/heavy-landing. 게임에서 3배로 그림 (1px = 화면 3px).
import { Particles, P, Rng, fit, clamp, ease } from "../../core/index.js";
import { dustRing } from "./_lib.js";

export const meta = {
  name: "Land puff",
  desc: "A light landing: a flat ring of dust squashes out along the floor and low puffs roll out both ways, settling in about half a second.",
  tags: ["landing", "dust", "ground", "small", "one-shot"],
  size: [80, 28],
  origin: [40, 20],
  duration: 0.6,
  loop: false,
  fps: 30,
  bg: "ground",
  options: { palette: ["#4f4b55", "#7a7580", "#a39ea8", "#c9c4cc", "#ebe8ee"], seed: 7 },
};

export function create(o) {
  const C = fit(o.palette, 5), R = new Rng(o.seed);
  const ps = new Particles({ rng: R, ground: () => 0 });
  for (const side of [-1, 1])
    for (let i = 0; i < 4; i++)
      ps.spawn(P.DUST, side * R.range(8, 14), R.range(-1.5, 0), side * R.range(40, 80), R.range(-6, -1),
        R.range(0.3, 0.5), C[i % 2 ? 1 : 2], R.range(2.2, 3.2), i * 0.02);
  for (let i = 0; i < 3; i++)
    ps.spawn(P.GRIT, R.range(-12, 12), -1, R.range(-40, 40), R.range(-45, -25), R.range(0.25, 0.4), C[0], 1);
  let t = 0;
  return {
    update(dt) { t += dt; ps.update(dt); },
    drawBack(p) {
      const k = 1 - clamp(t / 0.4);
      dustRing(p, 0, 0, 6 + 18 * ease.outQuart(clamp(t / 0.35)), 2, 0.7 * k, C[1], { sy: 0.24, half: -1, lit: 0.4 });
    },
    draw(p) {
      const k = 1 - clamp(t / 0.4);
      dustRing(p, 0, 0, 6 + 18 * ease.outQuart(clamp(t / 0.35)), 2.2, 0.9 * k, C[2], { sy: 0.24, half: 1, lit: 0.45 });
      ps.draw(p);
    },
  };
}
