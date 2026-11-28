// 환경미화원 내려찍기 바람 (이 게임용): 찍는 순간 바닥을 따라 한쪽(오른쪽)으로 확 휩쓰는 낮은 바람.
// 판정 config.SLAM_WIND_H (바닥 위 40 화면 px) = 이 그림 높이 20. 게임이 찍은 자리에서 양쪽으로(한쪽은 뒤집어) 두 번 재생.
// 원점 = 찍은 자리 바닥, 길이 560 (화면 1120): 무대 끝까지 (끝은 boss-gust-wall이 솟구침).
// 바람 줄기 앞끝은 위로 둥글게 말림 (나선, _wind.js).
import { fit, clamp, smooth, rand } from "../../core/index.js";
import { curl } from "./_wind.js";

export const meta = {
  name: "Boss gust",
  desc: "A flat blast of wind racing along the floor from a slam: streaks shoot out low, kicking up a skirt of dust that rolls and settles behind them.",
  tags: ["impact", "wind", "gust", "dust", "boss", "one-shot"],
  size: [570, 26],
  origin: [4, 24],
  duration: 0.7,
  loop: false,
  fps: 30,
  bg: "ground",
  options: {
    palette: ["#8a7660", "#a08a70", "#b8a080", "#cdb896", "#e0ceb0", "#f0e4cc", "#fffaf0"],
    seed: 17,
  },
};

const L = 560, H = 20, RUN = 0.12;     // 길이, 높이, 끝까지 가는 시간 (판정은 찍는 순간 0.1초)

export function draw(p, t, o) {
  const C = fit(o.palette, 7);
  const front = L * clamp(t / RUN);
  const fade = 1 - smooth(RUN + 0.05, 0.6, t);
  if (fade <= 0) return;
  // 바람 줄기: 높이마다 다른 길이로 앞으로 쏘아지고, 앞끝이 위로 둥글게 말림 (멈춘 줄기일수록 더 감김)
  for (let i = 0; i < 9; i++) {
    const y = -2 - (H - 10) * rand(i, 1, o.seed);
    const lag = 0.02 * rand(i, 2, o.seed), go = clamp((t - lag) / RUN);
    const stop = (0.35 + 0.65 * rand(i, 7, o.seed)) * L;          // 줄기마다 다른 곳에서 말리며 멈춤
    const x1 = Math.min(L * go, stop), x0 = Math.max(0, x1 - (90 + 120 * rand(i, 3, o.seed)));
    if (x1 <= 0) continue;
    const c = i % 3 === 0 ? C[6] : C[5];
    p.line(x0, y, x1, y, c, 0.8 * fade);
    const r = 4 + 4 * rand(i, 8, o.seed);
    const spin = Math.PI * 2.2 * clamp((t - lag - RUN * 0.3) / 0.25);
    curl(p, x1, y, 0, -1, r, spin, C[4], c, 0.85 * fade);
  }
  // 바람 끝 번쩍임
  if (t < RUN + 0.03) p.glow(front, -6, 8, C[6], 0.5);
  // 흙먼지 치마: 바람이 지나간 자리에서 피었다 가라앉음
  const N = 40;
  for (let i = 0; i < N; i++) {
    const x = L * (i + rand(i, 4, o.seed)) / N, start = RUN * x / L, age = t - start, life = 0.35 + 0.2 * rand(i, 5, o.seed);
    if (age < 0 || age > life) continue;
    const k = age / life, r = (2 + 3 * rand(i, 6, o.seed)) * (0.6 + 0.5 * k);
    p.disc(x + 10 * k, -r * 0.8 - 3 * k, r, k < 0.4 ? C[4] : C[3], 0.8 * Math.min(1, k * 8) * (1 - k));
  }
}
