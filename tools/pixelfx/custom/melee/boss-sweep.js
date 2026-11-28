// 환경미화원 쓸기 (이 게임용): 빗자루를 아래에서 위로 휘둘러, 몸 앞 바닥에서 바람이 솟구쳐 머리 위를 넘어 등 뒤로 감.
// 판정 config.SWEEP_ZONES ('ㄱ'자: 몸 앞 기둥 앞 50~200 x 바닥~445, 머리 위 띠 뒤 300 ~ 앞 200 x 195~445, 화면 px)을
// 이 그림 1px = 화면 2px로 덮음 -> 그림 px: 기둥 x 25~100 / y 0~-222, 띠 x -150~100 / y -97~-222.
// 원점 = 보스 가운데 발 (바닥), 오른쪽이 보스 앞 (왼쪽을 보는 보스는 게임이 뒤집음).
// 큰 호는 pixelfx melee/_lib.js의 slash(Sprite Fusion slash 레시피, MIT)를 씀.
import { fit, clamp, smooth, rand } from "../../core/index.js";
import { swing, slash, onSwing } from "./_lib.js";

export const meta = {
  name: "Boss sweep",
  desc: "An upward broom swing: a gust bursts up off the floor in front of the body, curls over the head and pours away behind it, dragging streaks and dust along the same arch.",
  tags: ["melee", "sweep", "broom", "wind", "dust", "boss", "one-shot"],
  size: [272, 236],
  origin: [160, 232],
  duration: 0.8,
  loop: false,
  fps: 30,
  bg: "ground",
  options: {
    palette: ["#8a7660", "#a08a70", "#b8a080", "#cdb896", "#e0ceb0", "#f0e4cc", "#fffaf0"],
    seed: 5,
  },
};

const SWEEP = 0.22;     // 호가 앞 바닥에서 등 뒤까지 가는 시간 (게임 쓸기 공격 0.25초 안)
// 'ㄱ'자 안을 지나는 아치: 앞 바닥(62, -10)에서 위로 솟아 머리 위를 넘어 등 뒤 위(-143, -198)까지
const ARCH = { cx: -88, cy: -10, R: 150, sy: 1.35, a0: 0, dir: -1, span: Math.PI * 0.62 };

export function draw(p, t, o) {
  const C = fit(o.palette, 7);
  // 큰 호 (빗자루 끝이 그리는 바람 날)
  const s = swing({ ...ARCH, W: 18, t0: 0, sweep: SWEEP, hold: 0.06, trail: 0.3, ramp: C, lens: true });
  slash(p, s, t);
  // 바람 줄기: 같은 아치를 조금 안쪽·바깥쪽으로 따라가는 가는 선, 호를 조금씩 늦게 쫓아감
  for (let i = 0; i < 7; i++) {
    const dr = -28 + 8 * i + 4 * rand(i, 1, o.seed);
    const sw = swing({ ...ARCH, R: ARCH.R + dr });
    const lag = 0.03 + 0.05 * rand(i, 2, o.seed), len = 0.35 + 0.25 * rand(i, 3, o.seed);
    const head = clamp((t - lag) / (SWEEP * 1.3)) * sw.span, tail = Math.max(0, head - len);
    const fade = 1 - smooth(SWEEP + 0.1, SWEEP + 0.45, t - lag);
    if (head <= 0 || fade <= 0) continue;
    let [px, py] = onSwing(sw, sw.R, tail);
    for (let u = tail + 0.04; u <= head; u += 0.04) {
      const [x, y] = onSwing(sw, sw.R, u);
      p.line(px, py, x, y, (u - tail) / (head - tail + 1e-6) > 0.6 ? C[5] : C[3], 0.75 * fade);
      px = x;
      py = y;
    }
  }
  // 바닥 먼지: 기둥 아래(앞 25~100)에서 튀어 올라 아치를 따라 위로 빨려 올라감
  const N = 18;
  for (let i = 0; i < N; i++) {
    const start = 0.01 + 0.12 * rand(i, 4, o.seed), life = 0.35 + 0.25 * rand(i, 5, o.seed), age = t - start;
    if (age < 0 || age > life) continue;
    const k = age / life;
    const x0 = 28 + 70 * rand(i, 6, o.seed);
    const rise = 40 + 150 * rand(i, 7, o.seed);
    const x = x0 - 30 * k * k * rand(i, 8, o.seed), y = -2 - rise * Math.pow(k, 0.7);
    const r = (1.8 + 2.8 * rand(i, 9, o.seed)) * (0.7 + 0.6 * k);
    const a = Math.min(1, k * 8) * (1 - k);
    p.disc(x, y, r, k < 0.4 ? C[4] : C[3], 0.8 * a);
  }
  // 바닥에서 터지는 흙: 휘두르기 시작 순간 기둥 밑에 낮게 퍼짐
  const g = clamp(t / 0.12), gf = 1 - smooth(0.12, 0.4, t);
  if (gf > 0) {
    p.line(25, -1, 25 + 75 * g, -1, C[5], 0.8 * gf);
    p.glow(62, -6, 10, C[6], 0.35 * gf);
  }
}
