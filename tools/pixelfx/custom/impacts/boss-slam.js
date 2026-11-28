// 환경미화원 내려찍기 자리 (이 게임용): 빗자루가 바닥을 때린 자리에서 흙먼지 기둥이 확 솟았다 가라앉음.
// 판정 config.SLAM_ZONE (앞 60~205 x 바닥~190, 화면 px) = 이 그림 72 x 95 (1px = 화면 2px).
// 원점 = 찍은 자리 가운데 바닥.
import { fit, clamp, smooth, rand } from "../../core/index.js";

export const meta = {
  name: "Boss slam",
  desc: "A broom slams the floor: a flash and a ring of grit at the spot, then a tall column of dust bursts up and slumps back.",
  tags: ["impact", "slam", "dust", "boss", "one-shot"],
  size: [84, 104],
  origin: [42, 100],
  duration: 0.9,
  loop: false,
  fps: 30,
  bg: "ground",
  options: {
    palette: ["#8a7660", "#a08a70", "#b8a080", "#cdb896", "#e0ceb0", "#f0e4cc", "#fffaf0"],
    seed: 11,
  },
};

const HW = 36, TALL = 95;      // 판정 반폭, 높이 (그림 px)

export function draw(p, t, o) {
  const C = fit(o.palette, 7);
  // 때린 순간 바닥 번쩍임 + 낮게 퍼지는 흙 줄
  const f = 1 - smooth(0, 0.15, t);
  if (f > 0) {
    p.glow(0, -3, 16, C[6], 0.6 * f);
    p.line(-HW * (1 - f * 0.5), -1, HW * (1 - f * 0.5), -1, C[6], f);
  }
  // 먼지 기둥: 방울들이 빠르게 솟았다가 느려지며 퍼지고 흐려짐
  const N = 26;
  for (let i = 0; i < N; i++) {
    const start = 0.02 * rand(i, 1, o.seed), life = 0.45 + 0.35 * rand(i, 2, o.seed), age = t - start;
    if (age < 0 || age > life) continue;
    const k = age / life, up = 1 - Math.pow(1 - Math.min(1, k * 1.6), 3);
    const x = (rand(i, 3, o.seed) - 0.5) * HW * 1.85 * (0.6 + 0.6 * k);
    const y = -4 - (TALL - 8) * rand(i, 4, o.seed) * up;
    const r = (3 + 5 * rand(i, 5, o.seed)) * (0.6 + 0.6 * k);
    const a = Math.min(1, k * 10) * Math.pow(1 - k, 1.3);
    p.disc(x, y, r, k < 0.3 ? C[5] : k < 0.6 ? C[4] : C[3], 0.85 * a);
    if (k < 0.35) p.disc(x - r * 0.25, y - r * 0.3, r * 0.5, C[6], 0.6 * a);
  }
  // 튀는 돌 부스러기
  for (let i = 0; i < 10; i++) {
    const life = 0.5, age = t - 0.02, k = clamp(age / life);
    if (age < 0 || k >= 1) continue;
    const vx = (rand(i, 6, o.seed) - 0.5) * 120, vy = -(120 + 100 * rand(i, 7, o.seed));
    const x = vx * age, y = Math.min(0, vy * age + 300 * age * age);
    p.dot(x, y - 1, C[2], 1 - k);
  }
}
