// 환경미화원 내려찍기 바람이 무대 끝에서 솟구침 (이 게임용): 바닥을 타고 온 바람이 끝에 부딪혀 위로 말려 올라감.
// 판정 config.SLAM_WIND_WALLS (무대 끝 칸, 화면 px)을 이 그림 1px = 화면 2px로 덮음.
// 솟구친 바람 줄기의 위 끝은 무대 안쪽으로 둥글게 말림 (나선, _wind.js).
// 원점 = 그 칸 왼쪽 아래, 오른쪽·위로 w x h (그림 px) 안에 그림. w, h, wall(벽 쪽: 1 오른쪽 / -1 왼쪽)은 굽기 옵션
//   왼쪽 끝: --opts '{"w":190,"h":140,"wall":-1}'  오른쪽 끝: --opts '{"w":40,"h":105,"wall":1}'
import { fit, clamp, smooth, rand } from "../../core/index.js";
import { curl } from "./_wind.js";

export const meta = {
  name: "Boss gust wall",
  desc: "Wind slams into the end of the stage and curls up it: dust and streaks climb in a rolling plume and fall away.",
  tags: ["impact", "wind", "gust", "dust", "boss", "one-shot"],
  size: [196, 146],
  origin: [2, 143],
  duration: 0.8,
  loop: false,
  fps: 30,
  bg: "ground",
  options: {
    palette: ["#8a7660", "#a08a70", "#b8a080", "#cdb896", "#e0ceb0", "#f0e4cc", "#fffaf0"],
    seed: 23,
    w: 190,
    h: 140,
    wall: -1,
  },
};

export function draw(p, t, o) {
  const C = fit(o.palette, 7), W = o.w, H = o.h, wall = o.wall;
  const wx = wall > 0 ? W : 0;                 // 벽(무대 끝) x
  const fade = 1 - smooth(0.35, 0.75, t);
  if (fade <= 0) return;
  // 솟구치는 바람 줄기: 바닥에서 벽 쪽으로 휘며 위로
  for (let i = 0; i < 8; i++) {
    const lag = 0.04 * rand(i, 1, o.seed), k = clamp((t - lag) / 0.25);
    if (k <= 0) continue;
    const off = (0.15 + 0.8 * rand(i, 2, o.seed)) * W;       // 벽에서 떨어진 거리
    const top = H * (0.5 + 0.5 * rand(i, 3, o.seed)) * k;
    let px = wx - wall * off, py = -1;
    for (let s = 1; s <= 10; s++) {
      const u = s / 10, y = -top * u, x = wx - wall * off * (1 - u * u * 0.45);
      p.line(px, py, x, y, u > 0.6 ? C[6] : C[5], 0.75 * fade);
      px = x;
      py = y;
    }
    // 위 끝: 벽에서 떨어지는 쪽(무대 안쪽)으로 말림
    const r = Math.max(4, Math.min(W * 0.3, 6 + 8 * rand(i, 9, o.seed)));
    const spin = Math.PI * 2.2 * clamp((t - lag - 0.12) / 0.3);
    curl(p, px, py, -Math.PI / 2, -wall, r, spin, C[4], C[6], 0.8 * fade);
  }
  // 흙먼지 기둥: 칸 안에서 아래부터 위로 말려 올라감
  const N = Math.round(10 + W * 0.12);
  for (let i = 0; i < N; i++) {
    const start = 0.03 + 0.12 * rand(i, 4, o.seed), life = 0.4 + 0.3 * rand(i, 5, o.seed), age = t - start;
    if (age < 0 || age > life) continue;
    const k = age / life;
    const x = W * rand(i, 6, o.seed) * (1 - 0.3 * k) + (wall > 0 ? 0.3 * W * k : 0);
    const y = -3 - (H - 10) * rand(i, 7, o.seed) * Math.pow(k, 0.6);
    const r = (2.5 + 4 * rand(i, 8, o.seed)) * (0.6 + 0.6 * k);
    p.disc(Math.min(W - 1, x), y, r, k < 0.35 ? C[5] : k < 0.7 ? C[4] : C[3], 0.8 * Math.min(1, k * 8) * (1 - k));
  }
}
