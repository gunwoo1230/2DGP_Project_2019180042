// 점프 먼지 (이 게임용): 발을 차고 오를 때 양옆으로 작은 먼지 두 덩이와 납작한 고리, 잔돌 몇 개.
// 게임에서 3배로 그림 (1px = 화면 3px), 상자는 이 좌표로 약 36px 폭.
import { Particles, P, Rng, fit, clamp, ease } from "../../core/index.js";
import { dustRing } from "./_lib.js";

export const meta = {
  name: "Jump puff",
  desc: "A small kick of dust as something jumps off the floor: two soft puffs pushed out sideways, a flat ring and a few hopping specks, gone in under half a second.",
  tags: ["jump", "dust", "ground", "small", "one-shot"],
  size: [64, 28],
  origin: [32, 20],
  duration: 0.5,
  loop: false,
  fps: 30,
  bg: "ground",
  options: { palette: ["#4f4b55", "#7a7580", "#a39ea8", "#c9c4cc", "#ebe8ee"], seed: 3 },
};

export function create(o) {
  const C = fit(o.palette, 5), R = new Rng(o.seed);
  const ps = new Particles({ rng: R, ground: () => 0 });
  for (const side of [-1, 1]) {
    for (let i = 0; i < 3; i++)
      ps.spawn(P.DUST, side * R.range(5, 9), R.range(-2, 0), side * R.range(30, 60), R.range(-14, -4),
        R.range(0.25, 0.4), C[i === 0 ? 2 : 1], R.range(2.4, 3.4));
    for (let i = 0; i < 2; i++)
      ps.spawn(P.GRIT, side * R.range(4, 10), -1, side * R.range(25, 55), R.range(-60, -35), R.range(0.25, 0.4), C[0], 1);
  }
  let t = 0;
  return {
    update(dt) { t += dt; ps.update(dt); },
    drawBack(p) {
      // 고리의 먼 쪽 반 (뒤)
      const k = 1 - clamp(t / 0.32);
      dustRing(p, 0, 0, 4 + 12 * ease.outQuart(clamp(t / 0.3)), 1.8, 0.75 * k, C[1], { sy: 0.28, half: -1, lit: 0.4 });
    },
    draw(p) {
      const k = 1 - clamp(t / 0.32);
      dustRing(p, 0, 0, 4 + 12 * ease.outQuart(clamp(t / 0.3)), 1.8, 0.85 * k, C[2], { sy: 0.28, half: 1, lit: 0.4 });
      ps.draw(p);
    },
  };
}
