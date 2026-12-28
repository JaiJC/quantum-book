"""Independent checks of the long problems for chapters 118 to 127 (mostly by simulating the circuits, states and random processes themselves)."""
import itertools
from math import *
import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.linalg import expm
from scipy.special import jv

bad = 0
def ck(name, a, b, tol=1e-9):
    global bad
    ok = abs(a * 1. - b * 1.) <= tol; bad += not ok
    print("ok  " if ok else "FAIL", name, a, b)

rng = np.random.default_rng(118)
I = np.eye(2, dtype=complex); X = np.array([[0, 1], [1, 0]], complex); Y = np.array([[0, -1j], [1j, 0]]); Z = np.diag([1, -1]).astype(complex)
Had = (X + Z) / sqrt(2)
def kr(*a):
    r = np.eye(1)
    for m in a: r = np.kron(r, m)
    return r
nm = lambda a: np.linalg.norm(a, 2)
mp = np.linalg.matrix_power
fid = lambda a, b: abs(np.vdot(a, b))**2
def rs(d): v = rng.standard_normal(d) + 1j * rng.standard_normal(d); return v / np.linalg.norm(v)

# 118
s = 1 / (4 - 4**(1 / 3)); U = expm(-1j * (X + Z)); S2 = lambda t: expm(-1j * X * t / 2) @ expm(-1j * Z * t) @ expm(-1j * X * t / 2); S4 = lambda t: mp(S2(s * t), 2) @ S2((1 - 4 * s) * t) @ mp(S2(s * t), 2)
ck("118 s", s, .4145, 1e-4); e4 = nm(mp(S4(1 / 4), 4) - U); e2 = nm(mp(S2(1 / 20), 20) - U); ck("118 fourth order", e4, 4.2e-5, 1e-6); ck("118 ratio", e2 / e4, 16.3, .1); ck("118 falls like r^4", nm(mp(S4(1 / 16), 16) - U) / nm(mp(S4(1 / 32), 32) - U), 16, .1)
b = lambda i, n: sum(kr(*[p if k in (i, i + 1) else I for k in range(n)]) for p in (X, Y, Z)); ck("118 letters commute", nm(kr(X, X) @ kr(Y, Y) - kr(Y, Y) @ kr(X, X)), 0); ck("118 place", nm(b(0, 3) @ b(1, 3) - b(1, 3) @ b(0, 3)), 4 * sqrt(3)); ck("118 steps", 48 * 4 * sqrt(3) / .02, 16600, 50)
r = np.linspace(1, 40, 400001); y = 2 / r**2 + .002 * r; ck("118 best r", r[y.argmin()], 12.6, .01); ck("118 least error", y.min(), .0378, 1e-4); ck("118 noise", np.std((4 * rng.standard_normal(10**6) - rng.standard_normal(10**6)) / 3), 1.374, .005)
bits = rng.integers(0, 2, 100); J = np.array([.5 * sqrt(k * (101 - k)) for k in range(1, 101)]); A = np.zeros((202, 202))
for k in range(100):
    for row in (0, 1): u, v = 2 * k + row, 2 * (k + 1) + (row ^ bits[k]); A[u, v] = A[v, u] = J[k]
ck("118 largest hop", J.max(), 25.2, .1); w, V = np.linalg.eigh(A); amp = V @ (np.exp(-1j * pi * w) * V[0]); ck("118 arrives in the right row", abs(amp[200 + bits.sum() % 2])**2, 1, 1e-8); ck("118 time", pi * J.max(), 79.3, .05)

# 119
w = np.exp(1j * pi / 3); ck("119 angle", abs((w - 1)**2 + w), 0)
q, _ = np.linalg.qr(rng.standard_normal((6, 6)) + 1j * rng.standard_normal((6, 6))); D = lambda k: np.diag([w if i == k else 1 for i in range(6)]); nxt = lambda u: u @ D(0) @ u.conj().T @ D(3) @ u
miss = lambda u: 1 - abs(u[3, 0])**2
ck("119 cube", miss(nxt(q)), miss(q)**3); ck("119 cube twice", miss(nxt(nxt(q))), miss(q)**9)
H = kr(Z, Z) + .5 * kr(X, I) + .5 * kr(I, X); ev, vec = np.linalg.eigh(H); ck("119 energies", abs(ev - [-sqrt(2), -1, 1, sqrt(2)]).max(), 0); p = np.sqrt([.5, .25, .25]); st = np.array([p[k] * g @ vec[:, 3] for k, g in enumerate((kr(Z, Z), kr(X, I), kr(I, X)))]); o = p @ st; ck("119 helper", np.vdot(o, o).real, .5)
x = np.cos(np.linspace(0, pi, 2001))
def cut(t, K): return abs(sum((1 if k == 0 else 2) * (-1j)**k * jv(k, t) * np.cos(k * np.arccos(x)) for k in range(K + 1)) - np.exp(-1j * t * x)).max()
rest = lambda t, K: sum(2 * abs(jv(k, t)) for k in range(K + 1, K + 60)); ck("119 stop at 17", rest(10, 17) < 1e-3 < rest(10, 16), True); ck("119 true mistake", cut(10, 17) < 1e-3, True)
for t, K in ((10, 22), (20, 35), (100, 125)): ck(f"119 digits {t}", rest(t, K) < 1e-6 < rest(t, K - 1), True)

# 120
ck("120 rod", abs(np.linalg.solve([[2, -1, 0], [-1, 2, -1], [0, -1, 2]], [1, 1, 1]) - [1.5, 2, 1.5]).max(), 0); ck("120 rod kappa", np.linalg.cond([[2, -1, 0], [-1, 2, -1], [0, -1, 2]]), 5.83, .01)
T = 20; G = [np.linalg.qr(rng.standard_normal((2, 2)) + 1j * rng.standard_normal((2, 2)))[0] for _ in range(T)]; M = np.eye(4 * T + 4, dtype=complex).astype(complex)[:2 * (2 * T + 2), :2 * (2 * T + 2)]
for t in range(1, 2 * T + 2): M[2 * t:2 * t + 2, 2 * t - 2:2 * t] = -(G[t - 1] if t <= T else I)
rhs = np.zeros(len(M), complex); rhs[0] = 1; sol = np.linalg.solve(M, rhs).reshape(-1, 2); end = np.array([1, 0j])
for g in G: end = g @ end
ck("120 film ends right", abs(sol[-1] - end).max(), 0); ck("120 half the time", (abs(sol[T + 1:])**2).sum() / (abs(sol)**2).sum(), .5); ck("120 film kappa", np.linalg.cond(M) / len(sol), 1.3, .05)
ck("120 line", abs(np.polyfit([0, 1, 2, 3], [1, 3, 4, 6], 1) - [1.6, 1.1]).max(), 0); ck("120 line kappa", np.linalg.cond([[4, 6], [6, 14]]), 14.1, .05)

# 121
A = np.array([[3., 0], [4, 5]]); u, sv, vt = np.linalg.svd(A); ck("121 main taste", sv[0]**2 / 50, .9); ck("121 rank one", abs(sv[0] * np.outer(u[:, 0], vt[0]) - [[1.5, 1.5], [4.5, 4.5]]).max(), 0)
v1 = rs(50).real; v1 /= np.linalg.norm(v1); v2 = rng.standard_normal(50); v2 -= (v1 @ v2) * v1; v2 /= np.linalg.norm(v2); v2 = .98 * v1 + sqrt(1 - .98**2) * v2; n = 400000
pick = np.where(rng.random(n) < .5, rng.choice(50, n, p=v1**2), rng.choice(50, n, p=v2**2)); z = v1 - v2; r = z**2 / (2 * (v1**2 + v2**2)); yes = rng.random(n) < r[pick]; ck("121 at most one", r.max() <= 1, True); ck("121 throws", 1 / yes.mean(), 100, 6); ck("121 right shares", abs(np.bincount(pick[yes], minlength=50) / yes.sum() - z**2 / (z @ z)).max(), 0, .035)
N = 10**6; x2 = np.full(N, .5 / (N - 1)); x2[0] = .5; ck("121 fair dice", (N * (x2**2).sum() - 1) / .0025 / 1e6, 100, .1)

# 122
c0, cz, czz, cx = -1.0524, .3979, -.0113, .1809; H = c0 * np.eye(4) + cz * (kr(Z, I) - kr(I, Z)) + czz * kr(Z, Z) + cx * kr(X, X)
E0, E1 = np.linalg.eigvalsh(H[1:3, 1:3]); ck("122 ground", E0, -1.8572, 1e-4); ck("122 second", E1, -.225, 1e-4); g = np.linalg.eigh(H[1:3, 1:3])[1][:, 0]; psi = np.array([0, g[0], g[1], 0])
sd = lambda O: sqrt(max(0, (psi @ O @ O @ psi - (psi @ O @ psi)**2).real)); a = sd(cz * (kr(Z, I) - kr(I, Z)) + czz * kr(Z, Z)); d = sd(cx * kr(X, X)); ck("122 equal scatters", a, d); ck("122 shots", ((a + d) / .0016)**2 / 1e3, 48.6, .1)
W = H + 1.7 * np.outer(psi, psi); ck("122 fine", np.linalg.eigvalsh(W[1:3, 1:3])[0], E1); ck("122 Temple", .1809**2 / (E1 + 1.8369), -1.8369 - E0, 1e-6)
def qaoa(E, n, g, b):
    c = np.array([sum((k >> i & 1) != (k >> j & 1) for i, j in E) for k in range(2**n)]); v = np.exp(-1j * g * c) / sqrt(2**n)
    v = kr(*[expm(-1j * b * X)] * n) @ v; e = E[0]; return sum(abs(v[k])**2 for k in range(2**n) if (k >> e[0] & 1) != (k >> e[1] & 1))
ck("122 one edge", qaoa([(0, 1)], 2, pi / 2, pi / 8), 1); tree = [(0, 1), (0, 2), (0, 3), (1, 4), (1, 5)]; ck("122 neighbours", max(qaoa(tree, 6, gg, pi / 8) for gg in np.linspace(.5, .75, 26)), .6925, 1e-4); ck("122 ring", qaoa([(0, 1), (1, 2), (2, 3), (3, 0)], 4, pi / 4, pi / 8) >= .5, True)

# 123
z = np.array([(lambda v: (abs(v[:128])**2).sum() - (abs(v[128:])**2).sum())(rs(256)) for _ in range(20000)]); ck("123 Z squared", (z**2).mean() * 257, 1, .04)
f = lambda s2, n: (1 - exp(-2 * s2)) / 8 * (3 / 8 + exp(-s2 / 2) / 2 + exp(-2 * s2) / 8)**(n - 1); g = np.linspace(.002, .08, 7801); ck("123 best size", g[np.argmax([f(a, 100) for a in g])], .0202, .0005); ck("123 slope (small angles)", f(.0202, 100) * 1e3, 1.86, .03)
def cone(L):
    S = {500, 501}; c = 0
    for l in range(L):
        o = l % 2; gates = {(q - o) // 2 for q in S}; c += len(gates); S = {q for k in gates for q in (2 * k + o, 2 * k + o + 1)}
    return len(S), c
ck("123 cone", cone(10)[0], 20); ck("123 gates", cone(10)[1], 55); th = np.linspace(-pi, pi, 100001); ck("123 lowest", (-.5 + 1.4 * np.cos(th) + .7 * np.sin(th)).min(), -2.065, .001); c = np.cos(th); ck("123 hill", (-c**2 + .4 * c).max() + .6, .64, 1e-6)

# 124
d = rng.uniform(-pi, pi, (20000, 2, 40)); ck("124 coarse", np.median(np.prod(np.cos(.103 * (d[:, 0] - d[:, 1]) / 2)**2, 1)), .5, .01)
Ps = [kr(*p) for p in itertools.product((I, X, Y, Z), repeat=2)]; ck("124 all commute", max(nm(np.kron(p, p) @ np.kron(q, q) - np.kron(q, q) @ np.kron(p, p)) for p in Ps for q in Ps), 0); bell = np.array([1, 0, 0, 1]) / sqrt(2); ck("124 YY", (bell @ kr(Y, Y) @ bell).real, -1)
bas = [np.array(v) for v in ([1, 0], [0, 1], [1 / sqrt(2), 1 / sqrt(2)], [1 / sqrt(2), -1 / sqrt(2)], [1 / sqrt(2), 1j / sqrt(2)], [1 / sqrt(2), -1j / sqrt(2)])]
for st, m, va in (([1, 0], 1, .5), ([0, 1], 0, None)):
    p = np.array([fid(v, st) / 3 for v in bas]); o = np.array([3 * abs(v[0])**2 - 1 for v in bas]); ck("124 fair", p @ o, m); va and ck("124 variance", p @ o**2 - m, va)
F = .3; a = np.array([1, 0]); b2 = np.array([sqrt(F), sqrt(1 - F)]); m = 3; st = kr(a[:, None], a[:, None], a[:, None], b2[:, None]).ravel().reshape([2] * 4); sym = sum(np.transpose(st, p) for p in itertools.permutations(range(4))) / 24; ck("124 all alike", np.vdot(sym, sym).real, (1 + m * F) / (m + 1))

# 125
def sweep(help, v=4., T=60):
    f = lambda t, y: -1j * (.5 * (v * t * Z + X) + help * .5 * (v / (v * v * t * t + 1)) * Y) @ y
    w0 = np.linalg.eigh(.5 * (-v * T * Z + X))[1][:, 0].astype(complex); r = solve_ivp(f, (-T, T), w0, rtol=1e-8, atol=1e-10); return fid(np.linalg.eigh(.5 * (v * T * Z + X))[1][:, 1], r.y[:, -1])
j = [sweep(k) for k in (1, -1)]; ck("125 help", min(j), 0, 1e-4); ck("125 no help", sweep(0), .675, .012)
P = exp(-pi / 2); ck("125 twice", 4 * P * (1 - P), .659, .001); N = 64; u = np.ones(N) / 8; m = np.eye(N)[0]
for s_ in (.2, .5, .7): e = np.linalg.eigvalsh(np.eye(N) - (1 - s_) * np.outer(u, u) - s_ * np.outer(m, m)); ck("125 gap", e[1] - e[0], sqrt(1 - 4 * s_ * (1 - s_) * (1 - 1 / N)))
ck("125 journey", quad(lambda s_: 1 / (1 - 4 * s_ * (1 - s_) * (1 - 1e-6)), 0, 1, points=[.499, .5, .501], limit=500)[0], 1569.8, .1)
E = sorted(sum(a * z for a, z in zip((4, 5, 6, 7, 8), zz))**2 for zz in itertools.product((1, -1), repeat=5)); ck("125 gifts", E.count(0), 2); ck("125 next", E[2], 4)

# 126
def fock(modes, hop, U):   # small Fermi system by Jordan-Wigner
    a = [kr(*([Z] * i + [np.array([[0, 1], [0, 0]])] + [I] * (modes - i - 1))) for i in range(modes)]; n = [x.conj().T @ x for x in a]
    return -sum(a[i].conj().T @ a[j] + a[j].conj().T @ a[i] for i, j in hop) + U * sum(n[i] @ n[j] for i, j in ([(0, 1), (2, 3)] if U else [])), sum(n)
H, Nn = fock(4, [(0, 2), (1, 3)], 8.); k = np.where(abs(np.diag(Nn) - 2) < .1)[0]; e = np.linalg.eigvalsh(H[np.ix_(k, k)]); ck("126 opposite", e[0], -.472, .001); ck("126 three equal at zero", abs(e[1:4]).max(), 0)
A0, A1 = np.diag([1, 0]), np.diag([0, 1]); amp = {b: np.trace(np.linalg.multi_dot([(A0, A1)[i] for i in b])) for b in itertools.product((0, 1), repeat=5)}; ck("126 tables", sorted(b for b in amp if amp[b]) == [(0,) * 5, (1,) * 5], True)
H, Nn = fock(3, [(0, 1), (1, 2), (2, 0)], 0); k = np.where(abs(np.diag(Nn) - 2) < .1)[0]; e = np.linalg.eigvalsh(H[np.ix_(k, k)]); eb = np.linalg.eigvalsh(-abs(H[np.ix_(k, k)])); ck("126 electrons", e[0], -1); ck("126 no sign", eb[0], -2); sg = np.exp(-10 * e).sum() / np.exp(-10 * eb).sum(); ck("126 samples", 1 / sg**2 / 1e8, 1.21, .01)
n = 60
def home(n, t): h_ = -np.eye(n, k=1) - np.eye(n, k=-1); return expm(-1j * t * h_)[n // 2, n // 2]
ck("126 ends not felt before", abs(home(60, 24) - home(200, 24)), 0, 1e-3); ck("126 ends felt after", abs(home(60, 33) - home(200, 33)) > .05, True)

# 127
def first(p, runs=3000):
    c = np.cumsum(p); r = []
    for _ in range(runs):
        s_ = np.searchsorted(c, rng.random(400) * c[-1]); seen = set()
        for i, a in enumerate(s_):
            if a in seen: break
            seen.add(a)
        r.append(i + 1)
    return np.mean(r)
N = 4096; pt = rng.exponential(size=N); pt /= pt.sum(); ck("127 same grain", (pt**2).sum() * N, 2, .15); ck("127 repeat", first(pt), sqrt(pi * N / 4), 3.5); ck("127 repeat at random", first(np.ones(N) / N), sqrt(pi * N / 2), 4)
ck("127 cheat", rng.exponential(size=(200000, 10)).max(1).mean() - 1, 1.93, .02); q_ = (.46 / .72)**.05; ck("127 echo", .72 / q_**10, .9008, .001); ck("127 gate", 100 * (1 - q_**(1 / 26)), .086, .001)
al = list(itertools.combinations_with_replacement(range(6), 3)); ck("127 doors", sum(len(set(a)) == 3 for a in al) / len(al), prod((6 - i) / (6 + i) for i in range(3)))
# added at the fact-check
def row(n, r):
    ex = lambda H, t: (lambda w, V: (V * np.exp(-1j * w * t)) @ V.conj().T)(*np.linalg.eigh(H)); A = sum(b(i, n) for i in range(0, n - 1, 2)); B = sum(b(i, n) for i in range(1, n - 1, 2)); U = ex(A + B, 1.)
    return nm(mp(ex(A, 1 / r) @ ex(B, 1 / r), r) - U) * r, nm(mp(ex(A, .5 / r) @ ex(B, 1 / r) @ ex(A, .5 / r), r) - U) * r * r
b = lambda i, n: sum(kr(*[p if k in (i, i + 1) else I for k in range(n)]) for p in (X, Y, Z))
(a6, s6), (a8, s8) = row(6, 100), row(8, 100); ck("118 simple steps, extended", (a8 + 21 * (a8 - a6)) / .01, 3600, 500); ck("118 symmetric steps below 100", sqrt((s8 + 21 * (s8 - s6)) / .01) < 100, True)
ck("119 usual series", min(K for K in range(5, 80) if sum(10.**k / factorial(k) for k in range(K + 1, K + 80)) < 1e-3), 31)
print(bad, "failed")
