"""선형대수 기말 정리용 기하 그림(SVG) 생성기. 출력: 선형대수/figs/*.svg"""
import math, os, html

OUT = "/home/jairlab/Desktop/_tmp/선형대수/figs"
os.makedirs(OUT, exist_ok=True)

C = {"ink": ("#1c1917", "#e7e5e4"), "muted": ("#78716c", "#a8a29e"), "grid": ("#e7e5e4", "#3f3a36"),
     "blue": ("#2563eb", "#60a5fa"), "orange": ("#ea580c", "#fb923c"), "green": ("#16a34a", "#4ade80"),
     "purple": ("#7c3aed", "#a78bfa"), "red": ("#dc2626", "#f87171"), "bg": ("#ffffff", "#262321")}


def css():
    l = "".join(f".s-{k}{{stroke:{v[0]}}}.f-{k}{{fill:{v[0]}}}" for k, v in C.items())
    d = "".join(f".s-{k}{{stroke:{v[1]}}}.f-{k}{{fill:{v[1]}}}" for k, v in C.items())
    return ("<style>" + l + "text{font-family:'Pretendard','Noto Sans KR',system-ui,sans-serif}"
            "@media (prefers-color-scheme:dark){" + d + "}</style>")


def f1(v): return f"{v:.1f}"
def mv(A, v): return (A[0][0] * v[0] + A[0][1] * v[1], A[1][0] * v[0] + A[1][1] * v[1])
def add(a, b): return (a[0] + b[0], a[1] + b[1])
def sc(k, a): return (k * a[0], k * a[1])
def unit(a):
    n = math.hypot(*a); return (a[0] / n, a[1] / n)
def circle(r=1, n=120): return [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]
S2 = 1 / math.sqrt(2)


class SVG:
    def __init__(s, w, h):
        s.w, s.h, s.el, s.n = w, h, [], 0

    def text(s, x, y, t, c="ink", size=13, anchor="middle", weight=None):
        wt = f' font-weight="{weight}"' if weight else ""
        s.el.append(f'<text x="{f1(x)}" y="{f1(y)}" font-size="{size}" text-anchor="{anchor}" class="f-{c}"{wt}>{html.escape(t)}</text>')

    def save(s, name):
        mk = "".join(f'<marker id="m-{c}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" '
                     f'orient="auto-start-reverse"><path d="M0,1 L10,5 L0,9 z" class="f-{c}"/></marker>'
                     for c in C if c not in ("bg", "grid"))
        out = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s.w} {s.h}" width="{s.w}" height="{s.h}">'
               f'{css()}<defs>{mk}</defs><rect width="100%" height="100%" rx="10" class="f-bg"/>' + "".join(s.el) + "</svg>")
        with open(os.path.join(OUT, name), "w") as fp:
            fp.write(out)


class Panel:
    def __init__(p, s, x, y, w, h, xr, yr, title=None):
        p.s, p.x, p.y, p.w, p.h, p.xr, p.yr = s, x, y, w, h, xr, yr
        p.k = min(w / (xr[1] - xr[0]), h / (yr[1] - yr[0]))
        p.cx, p.cy = (xr[0] + xr[1]) / 2, (yr[0] + yr[1]) / 2
        s.n += 1
        p.cid = f"c{s.n}"
        s.el.append(f'<clipPath id="{p.cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath>')
        s.el.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="none" class="s-grid"/>')
        if title:
            s.text(x + w / 2, y - 9, title, size=13.5, weight="600")

    def P(p, X, Y): return (p.x + p.w / 2 + (X - p.cx) * p.k, p.y + p.h / 2 - (Y - p.cy) * p.k)

    def path(p, pts, c="ink", w=1.6, dash=None, fill=None, fo=0.15, closed=False, arrow=False, clip=True):
        d = "M" + " L".join(f"{f1(a)},{f1(b)}" for a, b in (p.P(*q) for q in pts)) + (" Z" if closed else "")
        a = f'd="{d}" class="s-{c}' + (f' f-{fill}"' if fill else '"') + f' stroke-width="{w}"'
        a += f' fill-opacity="{fo}"' if fill else ' fill="none"'
        if dash: a += f' stroke-dasharray="{dash}"'
        if arrow: a += f' marker-end="url(#m-{c})"'
        a += ' stroke-linecap="round" stroke-linejoin="round"'
        el = f"<path {a}/>"
        p.s.el.append(f'<g clip-path="url(#{p.cid})">{el}</g>' if clip else el)

    def arrow(p, a, b, c="ink", w=2.2, label=None, off=(0, 0), size=13, anchor="middle", dash=None):
        p.path([a, b], c, w, dash=dash, arrow=True, clip=False)
        if label: p.label(b, label, c, off, size, anchor)

    def label(p, pt, t, c="ink", off=(0, 0), size=13, anchor="middle", weight=None):
        x, y = p.P(*pt); p.s.text(x + off[0], y + off[1], t, c, size, anchor, weight)

    def dot(p, pt, c="ink", r=3.6):
        x, y = p.P(*pt); p.s.el.append(f'<circle cx="{f1(x)}" cy="{f1(y)}" r="{r}" class="f-{c}"/>')

    def axes(p, c="muted"):
        p.path([(p.xr[0] - 9, 0), (p.xr[1] + 9, 0)], c, 1)
        p.path([(0, p.yr[0] - 9), (0, p.yr[1] + 9)], c, 1)

    def grid(p, M=((1, 0), (0, 1)), rng=range(-8, 9), c="grid", w=1):
        for k in rng:
            p.path([mv(M, (k, -30)), mv(M, (k, 30))], c, w)
            p.path([mv(M, (-30, k)), mv(M, (30, k))], c, w)

    def line_dir(p, d, c="muted", w=1.5, dash=None, through=(0, 0)):
        p.path([add(through, sc(-40, d)), add(through, sc(40, d))], c, w, dash)

    def right_angle(p, at, d1, d2, size=0.18, c="ink"):
        u1, u2 = sc(size, unit(d1)), sc(size, unit(d2))
        p.path([add(at, u1), add(add(at, u1), u2), add(at, u2)], c, 1.2)


def caption(s, t, y=None, size=13):
    s.text(s.w / 2, y if y else s.h - 14, t, "muted", size)


# ---------------------------------------------------------------- f00 행렬 = 공간 변환
s = SVG(780, 350)
A = ((2, 1), (0.5, 1.5))
L = Panel(s, 20, 40, 340, 260, (-1, 4.2), (-1, 3), "변환 전: 표준 격자")
R = Panel(s, 420, 40, 340, 260, (-1, 4.2), (-1, 3), "변환 후: A를 곱한 격자")
L.grid(); L.axes()
L.path([(0, 0), (1, 0), (1, 1), (0, 1)], "blue", 1, fill="blue", closed=True)
L.arrow((0, 0), (1, 0), "orange", 2.6, "e₁", (8, 18))
L.arrow((0, 0), (0, 1), "green", 2.6, "e₂", (-14, 4))
L.arrow((0, 0), (1, 1), "purple", 2.2, "x = (1, 1)", (38, -6))
L.label((0.5, 0.5), "넓이 1", "blue", (0, 22), 12)
R.grid(A); R.axes()
a1, a2 = mv(A, (1, 0)), mv(A, (0, 1))
R.path([(0, 0), a1, add(a1, a2), a2], "blue", 1, fill="blue", closed=True)
R.arrow((0, 0), a1, "orange", 2.6, "Ae₁ = (2, 0.5) = 1열", (20, 22))
R.arrow((0, 0), a2, "green", 2.6, "Ae₂ = (1, 1.5) = 2열", (-20, -10))
R.arrow((0, 0), add(a1, a2), "purple", 2.2, "Ax = 1열 + 2열", (10, -10))
R.label((1.5, 1), "넓이 2.5 = det A", "blue", (0, 4), 12)
s.text(390, 175, "A", "ink", 18, weight="700"); s.text(390, 192, "→", "ink", 18)
caption(s, "A = [2 1; 0.5 1.5]  ·  1열 = Ae₁, 2열 = Ae₂  ·  선형변환은 원점을 고정하고 격자의 평행·등간격을 유지한다")
s.save("f00-matrix-map.svg")

# ---------------------------------------------------------------- f01 Ker / Im, rank-nullity
s = SVG(780, 350)
L = Panel(s, 20, 40, 340, 260, (-3, 3), (-2.2, 2.2), "입력 ℝ²: x + 2y = c 인 직선들")
R = Panel(s, 420, 40, 340, 260, (-3, 3), (-2.2, 2.2), "출력: 모든 Ax가 직선 Im A 위에 있음")
L.axes(); R.axes()
cols = {-2: "blue", -1: "green", 0: "red", 1: "orange", 2: "purple"}
R.line_dir(unit((1, 0.5)), "muted", 2.5)
for c, col in cols.items():
    L.path([(c - 2 * t, t) for t in (-5, 5)], col, 3 if c == 0 else 1.8)
    R.dot(sc(c, (1, 0.5)), col, 6 if c == 0 else 5)
    R.label(sc(c, (1, 0.5)), f"c={c}", col, (0, -12), 11.5)
L.label((-1.6, 0.8), "Ker A", "red", (0, 0), 14, weight="700")
L.label((-1.6, 0.8), "(Ax = 0)", "red", (0, 16), 12)
R.label((2.2, 1.1), "Im A = C(A)", "muted", (0, -16), 13, weight="700")
s.text(390, 175, "A", "ink", 18, weight="700"); s.text(390, 192, "→", "ink", 18)
caption(s, "A = [1 2; 0.5 1]: 같은 색 직선 위의 점은 모두 같은 점으로 간다  ·  nullity 1 + rank 1 = 2 = dim ℝ²")
s.save("f01-kernel.svg")

# ---------------------------------------------------------------- f02 dual basis
s = SVG(600, 400)
P_ = Panel(s, 20, 40, 560, 310, (-1, 4.6), (-0.9, 2.9), "dual basis: fᵢ(α) = α의 αᵢ 좌표")
for c in range(-1, 6):
    P_.path([(c + t, t) for t in (-5, 5)], "blue", 1.2, dash="5 4")
    P_.label((c + 2.6, 2.6), f"f₁={c}", "blue", (14, 0), 11)
for c in range(-1, 4):
    P_.path([(-5, c), (8, c)], "orange", 1.2, dash="5 4")
    if 0 <= c <= 2: P_.label((-0.85, c), f"f₂={c}", "orange", (0, -5), 11)
P_.arrow((0, 0), (1, 0), "ink", 2.6, "α₁", (0, 18))
P_.arrow((0, 0), (1, 1), "ink", 2.6, "α₂", (-12, -4))
P_.arrow((0, 0), (2, 0), "purple", 1.6, dash="4 3")
P_.arrow((2, 0), (3, 1), "purple", 1.6, dash="4 3")
P_.dot((3, 1), "purple", 5)
P_.label((3, 1), "α = 2α₁ + 1α₂", "purple", (60, 4), 13, weight="700")
P_.label((3, 1), "→ f₁(α)=2, f₂(α)=1", "purple", (64, 22), 12)
caption(s, "f₁의 등위선(파랑)은 α₂와 평행: α₂ 방향으로 이동해도 f₁ 값이 같다 (f₁(α₂)=0) · f₁(x,y)=x−y, f₂(x,y)=y")
s.save("f02-dual-basis.svg")

# ---------------------------------------------------------------- f03 norm / inner product
s = SVG(780, 370)
L = Panel(s, 20, 40, 330, 280, (-1.6, 1.6), (-1.5, 1.5), "‖v‖ = 1 인 점들 (단위원)")
L.axes()
L.path([(1, 0), (0, 1), (-1, 0), (0, -1)], "blue", 2.2, closed=True)
L.path(circle(), "green", 2.2)
L.path([(1, 1), (-1, 1), (-1, -1), (1, -1)], "orange", 2.2, closed=True)
L.label((0.5, 0.5), "L₁", "blue", (-6, 14), 13, weight="700")
L.label((S2, S2), "L₂ (유클리드)", "green", (8, -8), 13, "start", "700")
L.label((1, 1), "L∞ = max", "orange", (-4, -8), 13, "end", "700")
R = Panel(s, 420, 40, 340, 280, (-0.4, 3.6), (-0.6, 2.4), "⟨v,w⟩ = ‖v‖ × (w의 v 방향 사영 길이)")
R.axes()
v, w = (3, 0.6), (1.4, 1.9)
c = (v[0] * w[0] + v[1] * w[1]) / (v[0] ** 2 + v[1] ** 2)
pw = sc(c, v)
R.arrow((0, 0), v, "blue", 2.6, "v", (10, 4))
R.arrow((0, 0), w, "ink", 2.6, "w", (-6, -8))
R.path([w, pw], "muted", 1.4, dash="4 3")
R.right_angle(pw, sc(-1, v), (w[0] - pw[0], w[1] - pw[1]), 0.15, "muted")
R.path([(0, 0), pw], "orange", 5)
R.label(sc(0.5, pw), "‖w‖cos θ", "orange", (0, 20), 12.5, weight="700")
th0, th1 = math.atan2(v[1], v[0]), math.atan2(w[1], w[0])
R.path([(0.5 * math.cos(t), 0.5 * math.sin(t)) for t in [th0 + (th1 - th0) * i / 20 for i in range(21)]], "purple", 1.6)
R.label((0.55, 0.42), "θ", "purple", (6, 0), 13)
caption(s, "⟨v,w⟩ = ‖v‖‖w‖cos θ  ·  Schwarz: |cos θ| ≤ 1 이라서 |⟨v,w⟩| ≤ ‖v‖‖w‖  ·  직교 = cos θ = 0")
s.save("f03-norm-inner.svg")

# ---------------------------------------------------------------- f04 projection
s = SVG(780, 360)
v, u = (3, 1), (1.5, 2.5)
p = sc((v[0] * u[0] + v[1] * u[1]) / 10, v)
L = Panel(s, 20, 40, 340, 270, (-0.4, 3.6), (-0.5, 2.9), "직선 위로의 사영 p = cv")
L.line_dir(unit(v), "muted", 1.5); L.axes()
L.arrow((0, 0), v, "blue", 2.4, "v", (8, 14))
L.arrow((0, 0), u, "ink", 2.4, "u", (-8, -6))
L.arrow((0, 0), p, "orange", 3.2, "p = cv", (8, 20))
L.path([u, p], "red", 1.8, dash="5 4")
L.right_angle(p, sc(-1, v), (u[0] - p[0], u[1] - p[1]), 0.2, "red")
L.label(((u[0] + p[0]) / 2, (u[1] + p[1]) / 2), "e = u − p ⊥ v", "red", (10, 0), 12.5, "start", "700")
R = Panel(s, 420, 40, 340, 270, (-0.4, 3.6), (-0.5, 2.9), "수직 사영 p가 가장 가까운 점")
R.line_dir(unit(v), "muted", 1.5); R.axes()
q = (3, 1)
R.arrow((0, 0), u, "ink", 2.4, "u", (-8, -6))
R.path([u, p], "red", 2.2, dash="5 4")
R.right_angle(p, sc(-1, v), (u[0] - p[0], u[1] - p[1]), 0.2, "red")
R.dot(p, "orange", 5); R.label(p, "p (수직)", "orange", (-2, 26), 12.5, "middle", "700")
R.path([u, q], "muted", 2, dash="2 4")
R.dot(q, "muted", 5); R.label(q, "다른 점 q", "muted", (4, 26), 12.5)
caption(s, "‖u − p‖ = 1.90 < ‖u − q‖ = 2.12  ·  p를 다시 사영해도 p (P² = P)  ·  수직 사영이므로 Pᵀ = P")
s.save("f04-projection.svg")

# ---------------------------------------------------------------- f05 least squares
s = SVG(780, 360)
L = Panel(s, 20, 40, 340, 270, (0, 6), (0, 4.2), "b가 평면 C(A) 밖에 있을 때")
L.path([(0.3, 0.5), (4.3, 0.5), (5.7, 2.2), (1.7, 2.2)], "blue", 1.2, fill="blue", fo=0.14, closed=True)
L.label((1.2, 0.75), "C(A) = A의 열들이 만드는 평면", "blue", (0, 0), 11.5, "start")
O, bh, b = (1.6, 1.2), (4.1, 1.6), (4.1, 3.7)
L.dot(O, "ink", 3)
L.arrow(O, b, "ink", 2.4, "b", (-10, -4))
L.arrow(O, bh, "blue", 2.8, "p = b의 사영", (2, 22))
L.path([b, bh], "red", 2, dash="5 4")
L.path([(4.1, 1.85), (4.32, 1.885), (4.32, 1.635)], "red", 1.2)
L.label((4.1, 2.7), "e = b − p ⊥ 평면", "red", (12, 0), 12.5, "start", "700")
R = Panel(s, 420, 40, 340, 270, (0, 4), (0, 4.2), "같은 문제를 데이터 맞추기로 보면")
R.axes()
for t in (1, 2, 3):
    R.path([(t, 0), (t, 0.08)], "muted", 1); R.label((t, 0), str(t), "muted", (0, 15), 11)
    R.path([(0, t), (0.08, t)], "muted", 1); R.label((0, t), str(t), "muted", (-10, 4), 11)
R.path([(0, 5 / 3), (4, 5 / 3 + 2)], "blue", 2.4)
for t, y in ((1, 2), (2, 3), (3, 3)):
    yh = 5 / 3 + t / 2
    R.path([(t, y), (t, yh)], "red", 2, dash="3 3")
    R.dot((t, y), "ink", 5)
R.label((3.2, 5 / 3 + 1.6), "ŷ = 5/3 + t/2", "blue", (0, -12), 13, "end", "700")
R.label((3.9, 0.9), "점 3개를 한 직선이 다 못 지남", "ink", (0, 0), 11.5, "end")
caption(s, "A = [1 1; 1 2; 1 3], b = (2,3,3): 오차(빨강)의 제곱합이 최소 ⇔ b를 C(A)로 수직 사영 ⇔ AᵀAx = Aᵀb")
s.save("f05-least-squares.svg")

# ---------------------------------------------------------------- f06 Gram-Schmidt / QR
s = SVG(780, 370)
v1, v2 = (3, 1), (1, 2)
sh = (1.5, 0.5); x2 = (-0.5, 1.5)
q1, q2 = unit(v1), unit(x2)
L = Panel(s, 20, 40, 340, 270, (-1, 3.4), (-0.5, 2.4), "Gram-Schmidt: v₂에서 q₁ 성분을 뺀다")
L.axes()
L.arrow((0, 0), v1, "blue", 2.4, "v₁ (→ q₁)", (0, 20), anchor="end")
L.arrow((0, 0), v2, "ink", 2.4, "v₂", (-4, -8))
L.path([(0, 0), sh], "orange", 4.5)
L.label(sh, "q₁ 성분 (q₁ᵀv₂)q₁", "orange", (26, 22), 12, weight="700")
L.path([sh, v2], "muted", 1.4, dash="4 3")
L.right_angle(sh, sc(-1, v1), x2, 0.17, "muted")
L.arrow((0, 0), x2, "green", 2.8, "x₂ ⊥ q₁", (-4, -8))
L.right_angle((0, 0), v1, x2, 0.17, "green")
R = Panel(s, 420, 40, 340, 270, (-1, 3.4), (-0.5, 2.4), "R의 열 = v를 q₁, q₂로 표현한 계수")
Mq = ((q1[0], q2[0]), (q1[1], q2[1]))
R.grid(Mq, c="grid")
R.line_dir(q1, "orange", 1.2); R.line_dir(q2, "green", 1.2)
R.arrow((0, 0), v1, "blue", 2.4, "v₁ = √10·q₁ + 0·q₂", (-4, 22), anchor="end")
R.path([(0, 0), sh], "orange", 4); R.path([sh, v2], "green", 4)
R.arrow((0, 0), v2, "ink", 2.4, "v₂ = 1.58q₁ + 1.58q₂", (-10, -10))
R.arrow((0, 0), q1, "orange", 2.6); R.arrow((0, 0), q2, "green", 2.6)
R.label(q1, "q₁", "orange", (2, 16), 12, weight="700"); R.label(q2, "q₂", "green", (-12, 0), 12, weight="700")
caption(s, "왼쪽: x₂ = v₂ − (q₁ᵀv₂)q₁ ⊥ q₁  ·  오른쪽: v₁ = √10 q₁, v₂ = 1.58q₁ + 1.58q₂ → R = [√10 1.58; 0 1.58] 상삼각")
s.save("f06-gram-schmidt.svg")

# ---------------------------------------------------------------- f07 four subspaces
s = SVG(800, 380)
L = Panel(s, 20, 40, 320, 270, (-2.3, 2.3), (-2.0, 2.0), "입력 공간 = R(A) ⊕ N(A)")
R = Panel(s, 460, 40, 320, 270, (-1.2, 5), (-2.6, 2.6), "출력 공간 = C(A) ⊕ N(Aᵀ)")
L.line_dir(unit((1, 1)), "blue", 2); L.line_dir(unit((1, -1)), "red", 2)
L.label((1.55, 1.55), "R(A) 행공간", "blue", (-4, -8), 12.5, "end", "700")
L.label((1.5, -1.5), "N(A) 영공간", "red", (-4, 16), 12.5, "end", "700")
x, xr, xn = (1.5, 0.5), (1, 1), (0.5, -0.5)
L.path([xr, x], "muted", 1.2, dash="3 3"); L.path([xn, x], "muted", 1.2, dash="3 3")
L.arrow((0, 0), xr, "blue", 2.8, "xᵣ", (-14, -2))
L.arrow((0, 0), xn, "red", 2.8, "xₙ", (4, 16))
L.arrow((0, 0), x, "ink", 2.4, "x", (10, 4))
L.right_angle((0, 0), (1, 1), (1, -1), 0.2, "muted")
R.line_dir(unit((2, 1)), "blue", 2); R.line_dir(unit((1, -2)), "purple", 2)
R.label((2.2, 1.1), "C(A) 열공간", "blue", (10, 22), 12.5, "start", "700")
R.label((1.1, -2.2), "N(Aᵀ)", "purple", (8, 2), 12.5, "start", "700")
R.label((1.1, -2.2), "(Ax로 나올 수 없음)", "purple", (8, 18), 11, "start")
R.arrow((0, 0), (4, 2), "blue", 2.8, "b = Ax = Axᵣ", (-14, -10), anchor="end")
R.dot((0, 0), "red", 6); R.label((0, 0), "Axₙ = 0", "red", (-8, 20), 12, "end", "700")
R.right_angle((0, 0), (2, 1), (1, -2), 0.25, "muted")
s.text(400, 140, "A", "ink", 17, weight="700")
s.text(400, 162, "xᵣ ↦ b  (1-1 대응)", "blue", 12)
s.text(400, 182, "xₙ ↦ 0", "red", 12)
s.text(400, 222, "A⁺ : b ↦ xᵣ", "purple", 12, weight="700")
s.text(400, 240, "(C(A) → R(A) 역대응)", "purple", 11)
caption(s, "A = [2 2; 1 1]: A는 R(A)를 C(A)로 1-1 대응시키고, N(A) 성분은 0으로 보낸다 (Ax = Axᵣ)")
s.save("f07-four-subspaces.svg")

# ---------------------------------------------------------------- f08 eigenvectors
s = SVG(820, 370)
W = 250
A = ((2, 1), (1, 2)); B = ((1.5, 0.5), (0, 1.5)); Rf = ((-0.6, 0.8), (0.8, 0.6))
p1 = Panel(s, 20, 40, W, W, (-3.2, 3.2), (-3.2, 3.2), "(a) 대칭 [2 1; 1 2]")
p2 = Panel(s, 285, 40, W, W, (-2.6, 2.6), (-2.6, 2.6), "(b) 전단 [1.5 0.5; 0 1.5]")
p3 = Panel(s, 550, 40, W, W, (-1.9, 1.9), (-1.9, 1.9), "(c) 반사 (1/5)[−3 4; 4 3]")
for pn, M in ((p1, A), (p2, B), (p3, Rf)):
    pn.axes(); pn.path(circle(), "muted", 1.3, dash="3 3"); pn.path([mv(M, q) for q in circle()], "blue", 1.8)
p1.arrow((0, 0), (S2, S2), "orange", 1.6); p1.arrow((0, 0), (3 * S2, 3 * S2), "orange", 3, "λ=3", (14, 4))
p1.arrow((0, 0), (S2, -S2), "green", 3, "λ=1", (14, 8))
p1.arrow((0, 0), (1, 0), "muted", 1.8); p1.arrow((0, 0), (2, 1), "purple", 2, "Ax", (12, -2), dash="4 3")
p1.label((1, 0), "x", "muted", (4, 14), 12)
p2.arrow((0, 0), (1.5, 0), "orange", 3, "λ=1.5", (4, 18))
p2.arrow((0, 0), (0, 1), "muted", 1.8); p2.label((0, 1), "x", "muted", (-10, 0), 12)
p2.arrow((0, 0), (0.5, 1.5), "purple", 2, "Ax", (10, -4), dash="4 3")
p2.label((0, -1.9), "고유벡터 방향이 하나뿐", "orange", (0, 0), 12, weight="700")
d = unit((1, 2)); n = unit((2, -1))
p3.line_dir(d, "muted", 1.2, dash="6 4"); p3.label(sc(1.75, d), "거울 l", "muted", (16, 10), 11.5)
p3.arrow((0, 0), d, "orange", 3, "λ=1", (14, 4))
p3.arrow((0, 0), n, "green", 1.6, "v", (10, 8)); p3.arrow((0, 0), sc(-1, n), "green", 3, "λ=−1", (-6, -8))
xx = (1.3, 0.3); p3.arrow((0, 0), xx, "muted", 1.8); p3.arrow((0, 0), mv(Rf, xx), "purple", 2, "Ax", (-14, -2), dash="4 3")
caption(s, "점선 원 → 파란 타원 = 단위원의 상  ·  굵은 화살표 = 고유벡터: Ax = λx 이므로 x와 같은 직선 위에 있다", 330)
caption(s, "회색 x와 보라 Ax처럼 일반 벡터는 방향이 바뀐다", 352)
s.save("f08-eigen.svg")

# ---------------------------------------------------------------- f09 diagonalization steps
s = SVG(900, 330)
Q = ((S2, S2), (S2, -S2)); Lm = ((3, 0), (0, 1))
stages = [((1, 0), (0, 1)), Q, ((3 * S2, 3 * S2), (S2, -S2)), A]  # 누적 변환
titles = ["① 원래 공간", "② S⁻¹: 고유벡터 좌표로", "③ Λ: 각 좌표 ×3, ×1", "④ S: 표준 좌표로 = A"]
tr = (math.cos(math.radians(110)), math.sin(math.radians(110)))
for i, (M, t) in enumerate(zip(stages, titles)):
    pn = Panel(s, 15 + i * 222, 40, 205, 205, (-3.3, 3.3), (-3.3, 3.3), t)
    pn.axes(); pn.path([mv(M, q) for q in circle()], "blue", 2)
    pn.arrow((0, 0), mv(M, (S2, S2)), "orange", 2.6); pn.arrow((0, 0), mv(M, (S2, -S2)), "green", 2.6)
    pn.dot(mv(M, tr), "purple", 5)
    if i < 3: s.text(15 + i * 222 + 213, 150, "→", "ink", 18)
caption(s, "주황·초록 = 고유벡터 (1,1), (1,−1) · 보라 점 = 추적용 점  ·  A = SΛS⁻¹ : 고유벡터 좌표로 변환 → 각 좌표를 λᵢ배 → 표준 좌표로 변환", 280)
caption(s, "Aᵏ = SΛᵏS⁻¹ : ③만 k번 반복한다 (고유벡터 방향으로 λᵏ배)", 304)
s.save("f09-diagonalization.svg")

# ---------------------------------------------------------------- f10 Markov
s = SVG(600, 400)
P_ = Panel(s, 40, 40, 520, 300, (-0.12, 1.15), (-0.08, 1.12), "마르코프: u(t)가 정상상태로 수렴")
P_.axes()
P_.label((1.12, 0), "p_α", "muted", (0, 16), 12); P_.label((0, 1.1), "p_β", "muted", (-16, 0), 12)
P_.path([(1, 0), (0, 1)], "muted", 1.4)
P_.path([(0, 0), (1 / 3 * 1.6, 2 / 3 * 1.6)], "orange", 1.4, dash="5 4")
P_.label((0.45, 0.9), "e₁ = (1,2) 방향, λ=1", "orange", (6, 0), 12, "start", "700")
st = (1 / 3, 2 / 3)
for start, col in ((1, "purple"), (0, "blue")):
    pts = [add(st, sc((start - 1 / 3) * 0.7 ** t, (1, -1))) for t in range(12)]
    for t, q in enumerate(pts):
        P_.dot(q, col, 4.5 if t < 4 else 3)
        if t < 3: P_.label(q, f"t={t}", col, (14, -6), 11, "start")
P_.dot(st, "orange", 7)
P_.label(st, "정상상태 (1/3, 2/3)", "orange", (-12, -10), 12.5, "end", "700")
P_.arrow((0.62, 0.04), (0.47, 0.19), "green", 2.4)
P_.label((0.62, 0.04), "e₂ 성분: 매 단계 ×0.7", "green", (-4, 18), 12, "end", "700")
caption(s, "회색 선 = p_α + p_β = 1  ·  u(t) = 정상상태 + (p_α(0) − 1/3)(0.7)ᵗ e₂  ·  λ=1 성분만 남음")
s.save("f10-markov.svg")

# ---------------------------------------------------------------- f11 ODE phase
s = SVG(780, 370)
L = Panel(s, 20, 40, 340, 270, (-2.7, 2.7), (-2.3, 2.3), "u′ = [−2 1; 1 −2]u  (λ = −1, −3)")
L.axes()
L.line_dir(unit((1, 1)), "orange", 1.6); L.line_dir(unit((1, -1)), "green", 1.6)
for k in range(12):
    a = 2 * math.pi * k / 12 + 0.2
    u0 = (2.4 * math.cos(a), 2.4 * math.sin(a))
    c1, c2 = (u0[0] + u0[1]) / 2, (u0[0] - u0[1]) / 2
    traj = [add(sc(c1 * math.exp(-t), (1, 1)), sc(c2 * math.exp(-3 * t), (1, -1))) for t in [i * 0.04 for i in range(120)]]
    L.path(traj, "blue", 1.4)
    L.path([traj[6], traj[8]], "blue", 1.6, arrow=True, clip=False)
    L.dot(u0, "blue", 2.5)
L.label((1.6, 1.6), "λ=−1 (느림)", "orange", (6, -6), 12, "start", "700")
L.label((1.55, -1.55), "λ=−3 (빠름)", "green", (6, 14), 12, "start", "700")
R = Panel(s, 420, 40, 340, 270, (-2.7, 2.7), (-2.3, 2.3), "u′ = [0 −1; 1 0]u  (λ = ±i)")
R.axes()
for r in (0.8, 1.5, 2.1):
    R.path(circle(r), "purple", 1.5)
    R.path([(r, 0), (r * math.cos(0.15), r * math.sin(0.15))], "purple", 1.6, arrow=True, clip=False)
caption(s, "u(t) = c₁e^(λ₁t)x₁ + c₂e^(λ₂t)x₂ : λ<0 성분은 0으로 감소(λ가 작을수록 빠름) · λ가 순허수면 크기는 그대로이고 회전한다")
s.save("f11-ode.svg")

# ---------------------------------------------------------------- f12 complex plane
s = SVG(600, 460)
P_ = Panel(s, 40, 40, 520, 370, (-1.75, 1.75), (-1.35, 1.35), "행렬 종류별 고유값의 위치 (복소평면)")
P_.path([(-9, 0), (9, 0)], "blue", 3.5)
P_.path([(0, 0), (9, 0)], "green", 3.5)
P_.path([(0, -9), (0, 9)], "purple", 2.5)
P_.path(circle(), "orange", 2)
for k in range(8):
    P_.dot((math.cos(2 * math.pi * k / 8), math.sin(2 * math.pi * k / 8)), "orange", 5.5)
P_.label((1, 0), "w⁰=1", "orange", (14, -8), 11, "start")
P_.label((S2, S2), "w = e^(i2π/8)", "orange", (10, -6), 11, "start")
th = math.radians(50)
for sg in (1, -1):
    P_.dot((math.cos(th), sg * math.sin(th)), "red", 5)
P_.label((math.cos(th), math.sin(th)), "e^(iθ)", "red", (-12, -8), 12, "end", "700")
P_.label((math.cos(th), -math.sin(th)), "e^(−iθ) (회전행렬)", "red", (-12, 16), 12, "end", "700")
P_.label((-1.7, 0), "대칭·Hermitian ⇒ 실수축", "blue", (2, -10), 12.5, "start", "700")
P_.label((1.7, 0), "양의 정부호 ⇒ 양의 실수", "green", (-2, 20), 12.5, "end", "700")
P_.label((0, 1.12), "반대칭(skew) ⇒ 허수축", "purple", (8, 4), 12.5, "start", "700")
P_.label((-S2, -S2), "직교·unitary ⇒", "orange", (-14, 12), 12.5, "end", "700")
P_.label((-S2, -S2), "단위원 |λ|=1", "orange", (-14, 28), 12.5, "end", "700")
caption(s, "주황 점 8개 = Fourier 행렬 F₈의 wᵏ (단위원을 8등분)  ·  길이 보존 변환 ⇒ |λ| = 1")
s.save("f12-complex-plane.svg")

# ---------------------------------------------------------------- f13 positive definite contours
s = SVG(820, 360)
q1, q2 = (S2, S2), (S2, -S2)
def to_x(y1, y2): return add(sc(y1, q1), sc(y2, q2))
pa = Panel(s, 20, 40, 250, 250, (-2, 2), (-2, 2), "(a) 양의 정부호: 최솟값 하나")
pb = Panel(s, 285, 40, 250, 250, (-2, 2), (-2, 2), "(b) 부정부호: 안장점")
pc = Panel(s, 550, 40, 250, 250, (-2, 2), (-2, 2), "(c) 준정부호: 최솟값이 직선")
for pn in (pa, pb, pc):
    pn.axes(); pn.line_dir(q1, "orange", 1.2, dash="5 4"); pn.line_dir(q2, "green", 1.2, dash="5 4")
for cval in (0.4, 1.2, 2.5, 4.5):
    pa.path([to_x(math.sqrt(cval / 3) * math.cos(t), math.sqrt(cval) * math.sin(t)) for t in [2 * math.pi * i / 120 for i in range(121)]], "blue", 1.6)
pa.label(sc(1.6, q1), "λ=3 (빠르게 증가)", "orange", (0, -10), 11.5, weight="700")
pa.label(sc(1.6, q2), "λ=1 (느리게 증가)", "green", (0, 18), 11.5, weight="700")
ss = [i * 0.05 - 2.5 for i in range(101)]
for cval in (1, 3):
    for sg in (1, -1):
        pb.path([to_x(sg * math.sqrt(cval / 3) * math.cosh(t), math.sqrt(cval) * math.sinh(t)) for t in ss], "blue", 1.6)
        pb.path([to_x(math.sqrt(cval / 3) * math.sinh(t), sg * math.sqrt(cval) * math.cosh(t)) for t in ss], "red", 1.6)
pb.label(sc(1.5, q1), "λ=3 증가", "orange", (0, -8), 11.5, weight="700")
pb.label(sc(1.6, q2), "λ=−1 감소", "green", (0, 18), 11.5, weight="700")
for cval in (0.3, 1.2, 2.7):
    for sg in (1, -1):
        y1 = sg * math.sqrt(cval / 2)
        pc.path([to_x(y1, -5), to_x(y1, 5)], "blue", 1.6)
pc.label(sc(1.5, q1), "λ=2", "orange", (0, -8), 11.5, weight="700")
pc.label(sc(1.6, q2), "λ=0: 일정", "green", (0, 18), 11.5, weight="700")
caption(s, "곡선 = xᵀAx 의 등위선 (파랑 +, 빨강 −)  ·  등위선의 축 = 고유벡터, 그 방향의 증가율 = 고유값", 318)
caption(s, "(a) [2 1; 1 2] 모든 x≠0에서 xᵀAx>0 ⇒ P.D.   (b) [1 2; 2 1] 양수·음수 모두 나옴   (c) [1 1; 1 1] xᵀAx=0인 방향 있음", 342)
s.save("f13-positive-definite.svg")

# ---------------------------------------------------------------- f14 SVD
s = SVG(900, 340)
s8, s2_ = math.sqrt(8), math.sqrt(2)
stages = [((1, 0), (0, 1)), ((S2, S2), (S2, -S2)), ((s8 * S2, s8 * S2), (s2_ * S2, -s2_ * S2)), ((2, 2), (-1, 1))]
titles = ["① 단위원", "② Vᵀ: v₁,v₂ → 축으로", "③ Σ: ×√8, ×√2", "④ U: 회전(반사) = A"]
for i, (M, t) in enumerate(zip(stages, titles)):
    pn = Panel(s, 15 + i * 222, 40, 205, 205, (-3.2, 3.2), (-3.2, 3.2), t)
    pn.axes(); pn.path([mv(M, q) for q in circle()], "blue", 2)
    pn.arrow((0, 0), mv(M, (S2, S2)), "orange", 2.6); pn.arrow((0, 0), mv(M, (S2, -S2)), "green", 2.6)
    pn.dot(mv(M, tr), "purple", 5)
    if i < 3: s.text(15 + i * 222 + 213, 150, "→", "ink", 18)
caption(s, "A = [2 2; −1 1] = UΣVᵀ : 모든 행렬은 직교변환 → 축 방향 배율 → 직교변환  ·  단위원 → 타원", 280)
caption(s, "σ₁=√8, σ₂=√2 = 타원 반지름  ·  v = 타원 축으로 가는 입력 방향, u = 타원 축 방향 (Av₁=σ₁u₁)", 304)
s.save("f14-svd.svg")

# ---------------------------------------------------------------- f15 similarity
s = SVG(780, 360)
L = Panel(s, 20, 40, 340, 260, (-0.8, 3.2), (-0.8, 2.2), "표준 좌표에서: A = [2 1; 1 2]")
R = Panel(s, 420, 40, 340, 260, (-0.8, 3.2), (-0.8, 2.2), "고유벡터 좌표에서: B = [3 0; 0 1]")
L.grid(); L.axes()
R.grid(((S2, S2), (S2, -S2))); R.line_dir(q1, "orange", 1.4); R.line_dir(q2, "green", 1.4)
for pn in (L, R):
    pn.arrow((0, 0), (1, 0), "muted", 2.2); pn.arrow((0, 0), (2, 1), "blue", 2.6, "Ax", (10, -6))
L.label((1, 0), "x = (1, 0)", "muted", (-4, 20), 11.5); L.label((2, 1), "(2, 1)", "blue", (30, 10), 11.5)
R.label((1, 0), "x = (0.71, 0.71)", "muted", (-4, 20), 11.5)
R.label((2, 1), "(2.12, 0.71) = (3·0.71, 1·0.71)", "blue", (-10, -24), 11.5, "end")
caption(s, "같은 벡터·같은 변환을 다른 기저로 표현 → B = S⁻¹AS  ·  고유값·det·trace는 기저와 무관하다")
s.save("f15-similarity.svg")

# ---------------------------------------------------------------- f16 spectral sum
s = SVG(600, 390)
P_ = Panel(s, 40, 40, 520, 290, (-0.8, 2.6), (-0.9, 1.9), "스펙트럼 분해: Ax = Σ λᵢ (qᵢ축으로의 사영)")
P_.line_dir(q1, "orange", 1.3, dash="5 4"); P_.line_dir(q2, "green", 1.3, dash="5 4")
xx = (1, 0); pr1, pr2 = (0.5, 0.5), (0.5, -0.5)
P_.arrow((0, 0), xx, "muted", 2.4, "x", (8, 14))
P_.path([xx, pr1], "muted", 1, dash="2 3"); P_.path([xx, pr2], "muted", 1, dash="2 3")
P_.arrow((0, 0), pr1, "orange", 1.6); P_.label(pr1, "q₁q₁ᵀx", "orange", (-26, -2), 11.5)
P_.arrow((0, 0), (1.5, 1.5), "orange", 3, "3·q₁q₁ᵀx", (-10, -8))
P_.arrow((0, 0), pr2, "green", 3, "1·q₂q₂ᵀx", (-6, 18))
P_.path([(1.5, 1.5), (2, 1)], "muted", 1.2, dash="4 3"); P_.path([pr2, (2, 1)], "muted", 1.2, dash="4 3")
P_.arrow((0, 0), (2, 1), "blue", 3, "Ax = (2, 1)", (36, 6))
caption(s, "A = [2 1; 1 2] = 3·q₁q₁ᵀ + 1·q₂q₂ᵀ  ·  qqᵀ = 그 축으로의 사영행렬 → 대칭행렬은 직교하는 고유벡터 축마다 λᵢ배 하는 변환")
s.save("f16-spectral.svg")

print("done", sorted(os.listdir(OUT)))
