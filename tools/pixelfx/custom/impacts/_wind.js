// 이 게임 바람 효과 공통 (boss-gust, boss-gust-wall): 끝이 둥글게 말리는 바람 줄기.
// 파일 이름이 _로 시작하면 효과가 아니라 도우미.

/**
 * (x, y)에서 방향 a0(화면 라디안, 0 = 오른쪽, -PI/2 = 위)로 가다가 turn 쪽(+1 시계, -1 반시계)으로
 * 반지름 r에서 점점 작아지며(끝 r * 0.35) 감기는 나선을 그림. spin = 감는 각도(라디안), 0이면 안 그림.
 * 앞쪽은 밝은 색(c1), 끝으로 갈수록 c0, alpha는 끝으로 갈수록 옅어짐.
 */
export function curl(p, x, y, a0, turn, r, spin, c0, c1, alpha) {
  if (spin <= 0 || alpha <= 0) return;
  let a = a0, px = x, py = y, done = 0;
  const step = 0.7;
  while (done < spin) {
    const k = done / spin, rr = r * (1 - 0.65 * k);
    const da = step / Math.max(rr, 0.8);
    a += turn * da;
    done += da;
    const nx = px + Math.cos(a) * step, ny = py + Math.sin(a) * step;
    p.line(px, py, nx, ny, k < 0.5 ? c1 : c0, alpha * (1 - 0.6 * k));
    px = nx;
    py = ny;
  }
}
