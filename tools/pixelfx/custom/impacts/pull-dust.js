// 쓰레받기 끌어당김 (이 게임용): 박스 둘레로 쓰레받기 쪽(오른쪽, 왼쪽은 뒤집음)을 향해 흐르는 바람 줄기와 발밑 먼지.
// 박스를 따라다니며 반복 재생. 게임에서 3배로 그림 (1px = 화면 3px).
import { cycle, fit } from "../../core/index.js";

export const meta = {
  name: "Pull dust",
  desc: "A pulling draft around a small body: pale wind streaks slide toward one side, and dust skids off the feet the same way.",
  tags: ["wind", "pull", "dust", "loop", "boss"],
  size: [60, 34],
  origin: [30, 30],
  duration: 0.5,
  loop: true,
  fps: 30,
  bg: "ground",
  options: { palette: ["#5f5a66", "#7d7884", "#a7a2ac", "#e6e3ea"], seed: 9 },
};

export function draw(p, t, o) {
  const C = fit(o.palette, 4);
  const D = meta.duration;
  // 바람 줄기: 왼쪽에서 오른쪽으로 미끄러지는 가는 선 (몸 높이 여기저기)
  cycle(t, D, 7, o.seed, (g) => g.range(0.25, 0.4), (age, L, g) => {
    const k = age / L;
    const y = -Math.round(g.range(4, 24));
    const len = Math.round(g.range(5, 10));
    const x = Math.round(-26 + 46 * k);
    const a = Math.sin(Math.PI * k);
    p.line(x, y, x + len, y, k > 0.5 ? C[3] : C[2], 0.9 * a);
    p.dot(x + len + 1, y, C[3], 0.7 * a);
  });
  // 발밑 먼지: 끌리는 쪽으로 밀려 나감
  cycle(t, D, 5, o.seed + 3, (g) => g.range(0.3, 0.45), (age, L, g) => {
    const k = age / L;
    const x = g.range(-10, 4) + 16 * k;
    const r = g.range(1.6, 2.6) * (1 - 0.4 * k);
    p.disc(x, -r * 0.8, r, k < 0.5 ? C[2] : C[1], 0.85 * (1 - k));
  });
}
