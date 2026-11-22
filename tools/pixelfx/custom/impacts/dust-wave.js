// 보스 내려찍기 충격파 (이 게임용): 바닥을 따라 구르는 흙먼지 덩어리. 게임이 오른쪽으로 옮기며 반복 재생 (왼쪽은 뒤집음).
// 앞쪽 볏에서 먼지 공이 계속 솟아 뒤로 처지며 작아지고, 흙 알갱이가 앞으로 튐. 게임에서 3배로 그림 (1px = 화면 3px).
import { cycle, fit } from "../../core/index.js";

export const meta = {
  name: "Dust wave",
  desc: "A rolling lump of dirt racing along the floor: dust balls well up at the leading crest, trail back and shrink, and grit kicks forward. Moved by the game, loops in place.",
  tags: ["shockwave", "dust", "ground", "loop", "boss"],
  size: [40, 22],
  origin: [18, 20],
  duration: 0.6,
  loop: true,
  fps: 30,
  bg: "ground",
  options: { palette: ["#6e5438", "#957252", "#b8946c", "#d6b48a", "#efdcb8"], seed: 4 },
};

export function draw(p, t, o) {
  const C = fit(o.palette, 5);
  const D = meta.duration;
  // 바닥에 깔린 그늘 띠
  for (let x = -12; x <= 10; x++) p.blend(x, 0, C[0], 0.55);
  // 뒤로 처지는 먼지 공: 앞(볏)에서 태어나 뒤로·위로 가며 작아짐
  cycle(t, D, 9, o.seed, (g) => g.range(0.35, 0.55), (age, L, g) => {
    const k = age / L;
    const x = g.range(4, 9) - 18 * k;
    const y = -g.range(2, 4) - 7 * Math.sin(Math.PI * Math.min(k * 1.3, 1));
    const r = (g.range(3.2, 4.6)) * (1 - 0.55 * k);
    const col = k < 0.3 ? C[3] : k < 0.65 ? C[2] : C[1];
    p.disc(x, y, r, col, 0.95 - 0.5 * k);
    p.disc(x - r * 0.3, y - r * 0.35, r * 0.45, C[4], 0.7 * (1 - k));
  });
  // 볏 (항상 있는 앞쪽 큰 덩어리)
  p.disc(7, -4, 4.2, C[2], 0.95);
  p.disc(6, -6, 2.4, C[3], 0.9);
  p.disc(5, -7, 1.2, C[4], 0.9);
  // 앞으로 튀는 흙 알갱이
  cycle(t, D, 6, o.seed + 1, (g) => g.range(0.18, 0.3), (age, L, g) => {
    const k = age / L;
    const x = 8 + g.range(2, 7) * k * 2;
    const y = -g.range(5, 9) * Math.sin(Math.PI * k);
    p.px(x, y, C[0]);
  });
}
