"""Independent checks of the long problems for chapters 88 to 97 (numbers recomputed by other routes than in the pages)."""
import itertools
from functools import lru_cache
import numpy as np
from math import *
from builtins import pow   # the three-argument pow
from scipy.integrate import quad, solve_ivp
from scipy.linalg import expm
from scipy.optimize import brentq, minimize
from scipy.stats import poisson, norm

bad = 0
def ck(name, a, b, tol):
    global bad
    ok = abs(a - b) <= tol; bad += not ok
    print("ok  " if ok else "FAIL", name, a, b)

rng = np.random.default_rng(88)
G, c, hb, k, Ms, q = 6.6743e-11, 299792458., 1.054571817e-34, 1.380649e-23, 1.98841e30, 1.602176634e-19
Mpc = 3.0856776e22; gs = G * Ms / c**3
X = np.array([[0, 1], [1, 0]], complex); Y = np.array([[0, -1j], [1j, 0]]); Z = np.diag([1, -1]).astype(complex); I = np.eye(2)
R = lambda n, a: expm(-0.5j * a * (n[0] * X + n[1] * Y + n[2] * Z))
rx, ry, rz = (lambda a: R((1, 0, 0), a)), (lambda a: R((0, 1, 0), a)), (lambda a: R((0, 0, 1), a))
same = lambda A, B: abs(abs(np.trace(A.conj().T @ B)) - 2)   # equal up to a phase

# 88
r = minimize(lambda m: ((m[0] - 80433.5) / 9.4)**2 + ((m[0] - 80369.2) / 13.3)**2, [80400], tol=1e-12)
ck("88 W average", r.x[0], 80412.1, .1); ck("88 W distance", sqrt(r.fun), 3.95, .01); ck("88 W chance < 1e-4", 2 * norm.sf(sqrt(r.fun)), 0.8e-4, .1e-4)
cls = lambda s, n, b: poisson.cdf(n, s + b) / poisson.cdf(n, b)
ck("88 CLs n=0", brentq(lambda s: cls(s, 0, 3.) - .05, 0, 9), 3.00, .005); ck("88 CLs n=1 b=1", brentq(lambda s: cls(s, 1, 1.) - .05, 0, 9), 4.11, .01)
z = rng.standard_normal((1500000, 10)).cumsum(1) / np.sqrt(np.arange(1, 11))
for n, p in ((1, .05), (2, .083), (5, .14), (10, .19)): ck(f"88 {n} looks", (abs(z[:, :n]).max(1) > 1.96).mean(), p, .004)
ck("88 two looks, higher mark", (abs(z[:, :2]).max(1) > 2.18).mean(), .05, .001); ck("88 link", np.corrcoef(z[:, 0], z[:, 1])[0, 1], .707, .003)
t = np.array([.4, 1.1, 1.9, 2.6, 5.]); L = lambda T: -5 * log(T) - t.sum() / T
top = minimize(lambda T: -L(T[0]), [2.], tol=1e-12).x[0]
ck("88 life", top, 2.2, .001); ck("88 upper", brentq(lambda T: L(top) - L(T) - .5, top, 9), 3.57, .01); ck("88 lower", brentq(lambda T: L(top) - L(T) - .5, .5, top), 1.45, .01)

# 89
n = 400000; E1, E2 = (62.6 * (1 + rng.standard_normal(n) * hypot(.1 / sqrt(62.6), .007)) for _ in "ab")
ck("89 peak width", np.sqrt(2 * E1 * E2 * 2).std(), 1.28, .01); ck("89 centre MeV", 1280 / sqrt(7000), 15.3, .1)
v3 = lambda: (lambda v: v / np.linalg.norm(v))(rng.standard_normal(3))
for _ in range(3):
    kv = v3(); a, b = (np.cross(kv, v3()) for _ in "ab")
    V1 = lambda a, b, kv: a.dot(b) * kv; V2 = lambda a, b, kv: np.cross(a, b)
    ck("89 swap 1 odd", abs(V1(a, b, kv) + V1(b, a, -kv)).max(), 0, 1e-12); ck("89 swap 2 odd", abs(V2(a, b, kv) + V2(b, a, -kv)).max(), 0, 1e-12)
    ck("89 spin 0 even", kv.dot(np.cross(a, b)) - (-kv).dot(np.cross(b, a)), 0, 1e-12)
p = brentq(lambda p: hypot(p, 91.188) + hypot(p, 125.2) - 240, 1, 100); ck("89 recoil energy", hypot(p, 91.188), 104.7, .05); ck("89 recoil momentum", p, 51.4, .1)
lam = 125.2**2 / 2 / 246.22**2; V = lambda h: lam / 4 * ((246.22 + h)**2 - 246.22**2)**2
ck("89 hat curvature", sqrt((V(.01) + V(-.01) - 2 * V(0)) / 1e-4), 125.2, .01); ck("89 lambda", lam, .129, .0005)
f = lambda x: 70 - 50 * x + 11 * x * x; m = minimize(lambda x: f(x[0]), [1.]).x[0]; ck("89 rarest", m, 2.27, .005); ck("89 rarest fb", f(m), 13, .3); ck("89 kappa 1", f(1), 31, .1)

# 90
ck("90 pion", 3 / (4 * pi * 137.036) * 851**2, 139.57039**2 - 134.9768**2, 3); ck("90 kaon", (1.1663788e-5 * .114 * .225 * 2.15)**2 / (6 * pi**2) * 1e15, 7.0, .05)
ck("90 kaon data", 3.484e-12 / 497.611 * 1e15, 7.0, .01); ck("90 Higgs", sqrt(3 * .94**2 / 8 / pi**2) * 683, 125.2, .2)
fam = 2 / 3 * 4 * .5; bs = lambda n: (4 / 3 * n + .1, -22 / 3 + 4 / 3 * n + 1 / 6, -11 + 4 / 3 * n)
ck("90 family", fam, 4 / 3, 1e-12); ck("90 b1", bs(3)[0], 4.1, 1e-9); ck("90 b2", bs(3)[1], -19 / 6, 1e-9); ck("90 b3", bs(3)[2], -7, 1e-9)
for nf in (1, 3, 5): b = bs(nf); ck(f"90 ratio {nf} families", (b[1] - b[2]) / (b[0] - b[1]), .528, .001)
ck("90 measured ratio", (29.6 - 8.47) / (59 - 29.6), .719, .001)
RR = 300; g = np.arange(-RR, RR + 1); ck("90 lattice points", (g[:, None]**2 + g**2 <= RR**2).sum() / (pi * RR**2), 1, .002)
ck("90 ER", 1e12 * 50e-6 / (hb * c / q) / 1e14, 2.53, .01); E = 5212e9 * q; ck("90 choir", pi * (E * 50e-6 / hb / c)**2 * (E / (sqrt(hb * c / G) * c * c))**2, 1, .01)
w = 1.; s = solve_ivp(lambda t, y: [y[1], -1.5 / t * y[1] - y[0]], (1e-3, 400), [1, 0], rtol=1e-9, atol=1e-12, dense_output=True)   # radiation era: H = 1/2t, a ~ t^1/2
en = lambda a, b: np.mean([.5 * s.sol(t)[0]**2 + .5 * s.sol(t)[1]**2 for t in np.linspace(a, b, 2000)])
T = 2 * pi; ck("90 axion thins as 1/a^3", en(360, 360 + 4 * T) * (372.5)**1.5 / (en(60, 60 + 4 * T) * (72.5)**1.5), 1, .02)
lamax = 2 * pi * hb / (5.7e-6 * q / c**2 * 230e3); ck("90 axion wavelength", lamax, 284, 1); ck("90 axions in a wave", .3e9 / 5.7e-6 * 1e6 * lamax**3 / 1e27, 1.2, .01)

# 91
ck("91 Sun", 4 * gs * c / 6.957e8 * 648000 / pi, 1.75, .003)
M = 2.05e11 * Ms; DL, DS, DLS = 1000 * Mpc, 2000 * Mpc, 1200 * Mpc
ck("91 ring", brentq(lambda th: th * DS - 4 * G * M / c**2 / (th * DL) * DLS, 1e-9, 1e-3) * 648000 / pi, 1, .003)
pot = quad(lambda r: 4 * pi * r * r * (3 / 4 / pi) * r**2, 0, 1)[0] ; ck("91 ball 3/5", pot, .6, 1e-9)
ck("91 Coma", 5e12 * 2 * Mpc / G / Ms / 1e15, 2.33, .01); ck("91 Coma keV", .6 * 1.67262e-27 * 1e12 / q / 1e3, 6.3, .05)
ck("91 baryon load", 31500 * .0224 / (2.7255 / 2.7)**4 / 1090, .62, .01); ck("91 sound angle", degrees(1.0411e-2), .597, .001)
s0 = 2 * pi**2 / 45 * 3.91 * (2.7255 * k / (hb * c))**3 / 1e6; ck("91 entropy today", s0, 2891, 10); ck("91 0.439", 2 * pi**2 / 45, .439, .0005)
ck("91 sigma v unit", 2.2e-26 / ((hb * c / q / 1e9 * 100)**2 * c * 100) * 1e9, 1.88, .01)
h100 = 100e3 / Mpc; ck("91 measured dark", .12 * 3 * h100**2 / 8 / pi / G * c**2 / q / 1e9 / 1e6 * 1e6, 1.26, .01)

# 92
for M, v, tol in ((10, 2.06e8, .01e8), (4.3e6, 1.11e-3, .01e-3)):
    rs = 2 * G * M * Ms / c**2; ck(f"92 tide {M}", G * M * Ms * (1 / (rs - 1)**2 - 1 / (rs + 1)**2), v, tol)
rs = 2 * gs * 4.3e6; ck("92 fall", rs * quad(lambda x: 1 / sqrt(1 / x - 1), 0, 1)[0], 66.5, .1)
m1 = m2 = 34.46 * Ms; mu = m1 * m2 / (m1 + m2); MM = m1 + m2; om = pi * 35; rr = (G * MM / om**2)**(1 / 3)
rd = -32 / 5 * G**4 * m1**2 * m2**2 * MM / c**5 / rr**5 / (G * m1 * m2 / 2 / rr**2); ck("92 chirp", -1.5 * rd / rr * 35, 77, .4)
ck("92 chirp mass", (m1 * m2)**.6 / MM**.2 / Ms, 30, .05); ck("92 distance km", (G * MM / (pi * 150)**2)**(1 / 3) / 1e3, 345, 1)
ck("92 true sum", (36.2 + 29.1) * 1.09 / 69, 1, .04)
ck("92 box bits", 2 * pi * k * 1. * c * c * .1 / hb / c / (k * log(2)) / 1e42, 2.58, .01); ck("92 wall bits", 4 * pi * .01 / 4 / (G * hb / c**3) / log(2) / 1e68, 1.74, .01)
s = solve_ivp(lambda t, m: -1 / (3 * m**2), (0, .99), [1.], rtol=1e-10, dense_output=True); ck("92 half entropy", brentq(lambda t: s.sol(t)[0]**2 - .5, 0, .99), .646, .001)
ck("92 one g edge", c * c / 9.80665 / 9.4607e15, .969, .001); a = 2 * pi * c * k / hb; ck("92 Unruh", a / 1e20, 2.47, .005); ck("92 field", 9.109e-31 * a / q / 1e9, 1.4, .01)

# 93
pts = rng.random((9, 2)); d = np.linalg.norm(pts[:, None] - pts[None], axis=2)
brute = min(d[0, p[0]] + sum(d[p[i], p[i + 1]] for i in range(7)) + d[p[-1], 0] for p in itertools.permutations(range(1, 9)))
@lru_cache(None)
def B(S, j): return d[0, j] if S == 1 << j else min(B(S ^ 1 << j, i) + d[i, j] for i in range(1, 9) if S >> i & 1 and i != j)
ck("93 table = brute force", min(B(510, j) + d[j, 0] for j in range(1, 9)), brute, 1e-9)
for a, b in itertools.product("TF", repeat=2):
    zs = {z for x, y, z in itertools.permutations("TFN") if x != a and y != b}; ck(f"93 gate {a}{b}", float("T" in zs), float("T" in (a, b)), 0)
    if a == b == "F": ck("93 gate FF forced", float(zs == {"F"}), 1, 0)
ck("93 3-colouring", 100 * log10(1.3289), log10(2.23e12), .003); ck("93 2^340 mod 341", pow(2, 340, 341), 1, 0); ck("93 2^85", pow(2, 85, 341), 32, 0); ck("93 561", sum(pow(a, 560, 561) == 1 for a in range(561) if gcd(a, 561) == 1), sum(gcd(a, 561) == 1 for a in range(561)), 0)
def strong(a, N):
    d, s = N - 1, 0
    while d % 2 == 0: d //= 2; s += 1
    x = pow(a, d, N); return x in (1, N - 1) or any((x := x * x % N) == N - 1 for _ in range(s - 1))
ck("93 worst liars", max(sum(strong(a, N) for a in range(1, N)) / (N - 1) for N in range(9, 1200, 2) if any(N % p == 0 for p in range(3, int(sqrt(N)) + 1, 2)) and N > 9), .25, .03)
bb = {('A', 0): (1, 1, 'B'), ('A', 1): (1, -1, 'B'), ('B', 0): (1, -1, 'A'), ('B', 1): (1, 1, 'H')}; tape = {}; pos = n = 0; st = 'A'
while st != 'H': w, m, st = bb[st, tape.get(pos, 0)]; tape[pos] = w; pos += m; n += 1
ck("93 S(2)", n, 6, 0)

# 94
eps = .1; o = minimize(lambda v: -(log(2) + .9 * log(v[0]) + .1 * log(1 - v[0])), [.7], bounds=[(.51, .999)]); ck("94 best share", o.x[0], .9, .001); ck("94 demon zJ", -o.fun * k * 300 * 1e21, 1.52, .005)
gam = 6 * pi * 1e-9; ck("94 drag", gam * 1e-12 / k / 300, 4.55, .01); ck("94 patience", gam * 1e-12 / (.1 * k * 300 * log(2)), 65.7, .1)
fr = lambda a, b, d: (a, d, b) if a else (a, b, d)
for a, b in itertools.product((0, 1), repeat=2): ck("94 Fredkin AND", fr(a, b, 0)[2], a & b, 0); ck("94 Fredkin NOT", fr(a, 0, 1)[2], 1 - a, 0)
lin = 0
for p in itertools.permutations(range(4)):
    lin += all(p[a ^ b] ^ p[a] ^ p[b] ^ p[0] == 0 for a in range(4) for b in range(4))
ck("94 all 24 are sums", lin, 24, 0)
def pebble(n):
    on, peak, mv = set(), 0, 0
    def go(a, L):
        nonlocal peak, mv
        if L == 1:
            assert a == 0 or a in on; on.symmetric_difference_update({a + 1}); mv += 1; peak = max(peak, len(on)); return
        go(a, L // 2); go(a + L // 2, L // 2); go(a, L // 2)
    go(0, n); assert on == {n}; return mv, peak
ck("94 pebble moves", pebble(1024)[0], 59049, 0); ck("94 pebbles", pebble(1024)[1], 11, 0)

# 95
ck("95 key", lgamma(27) / log(2), 88.4, .05); ck("95 letters", lgamma(27) / log(2) / (log2(26) - 1.5), 27.6, .05)
def rank(M):
    M = M.copy(); r = 0
    for j in range(M.shape[1]):
        i = next((i for i in range(r, len(M)) if M[i, j]), None)
        if i is None: continue
        M[[r, i]] = M[[i, r]]; M[[i for i in range(len(M)) if i != r and M[i, j]]] ^= M[r]; r += 1
    return r
fail = np.mean([rank(rng.integers(0, 2, (12 + 3, 12))) < 12 for _ in range(3000)]); ck("95 random sums below 2^-3", float(fail < .125 + .01), 1, 0); print("     measured", fail)
o = minimize(lambda p: sum(p * np.log(p)), np.ones(6) / 6, bounds=[(1e-6, 1)] * 6, constraints=[{"type": "eq", "fun": lambda p: sum(p) - 1}, {"type": "eq", "fun": lambda p: p @ np.arange(1, 7) - 4.5}], tol=1e-12)
ck("95 dice six", o.x[5], .347, .001); ck("95 dice learned", log2(6) + o.fun / log(2), .257, .001)
ck("95 phone", 3.1 * log2(1001), 30.9, .05); ck("95 wide band", 1e9 * log2(1 + 1e-18 / (k * 20 * 1e9)) / 1e3, 5.22, .01)

# 96
rho = .5 * (I + .6 * X + .04 * Y + .76 * Z); ev = np.linalg.eigvalsh(rho); ck("96 eigenvalues", ev[1], .985, .001); ck("96 length", ev[1] - ev[0], .969, .001)
ck("96 error", np.std(rng.binomial(1000, .8, 200000) * 2 / 1000), .0253, .0002)
N = np.array([[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]]) / sqrt(3); E = [.25 * (I + n[0] * X + n[1] * Y + n[2] * Z) for n in N]
ck("96 complete", abs(sum(E) - I).max(), 0, 1e-12); p = np.array([np.trace(e @ rho).real for e in E]); ck("96 read back", abs(3 * p @ N - [.6, .04, .76]).max(), 0, 1e-12)
ck("96 same direction", np.trace(E[0] @ (2 * E[0])).real, .5, 1e-12); ck("96 overlap", np.trace(4 * E[0] @ E[1]).real, 1 / 3, 1e-12)
best = max(np.mean([(g0[f1[2 * a + b]] == a) / 2 + (gg[f1[2 * a + b]] == b) / 2 for a in (0, 1) for b in (0, 1)])
           for f1 in itertools.product((0, 1), repeat=4) for g0 in itertools.product((0, 1), repeat=2) for gg in itertools.product((0, 1), repeat=2))
ck("96 best classical plan", best, .75, 0); ck("96 two bits", cos(pi / 8)**2, .854, .001); ck("96 three bits", cos(acos(1 / sqrt(3)) / 2)**2, .789, .001)
pl = rng.standard_normal((4, 3)); ck("96 pieces", len({tuple(x) for x in (rng.standard_normal((400000, 3)) @ pl.T > 0)}), 14, 0)
a, b, cc = np.array([1, 0]), np.array([1, 1j]) / sqrt(2), np.array([1, 1]) / sqrt(2)
w = np.vdot(a, cc) * np.vdot(cc, b) * np.vdot(b, a); ck("96 phase", degrees(np.angle(w)), 45, 1e-9); ck("96 light through", abs(w)**2, .125, 1e-12)
ph = 1; n = 4000; st = [np.array([cos(pi / 6), sin(pi / 6) * np.exp(2j * pi * i / n)]) for i in range(n + 1)]
for i in range(n): ph *= np.vdot(st[i + 1], st[i])
ck("96 round trip", abs(degrees(np.angle(ph))), 90, .05)

# 97
U = R((1 / sqrt(2), 0, 1 / sqrt(2)), pi / 3); ck("97 b", degrees(2 * acos(abs(U[0, 0]))), 41.4, .05); H = (X + Z) / sqrt(2); ck("97 Hadamard", same(ry(pi / 2) @ rz(pi), H), 0, 1e-12)
ck("97 two pulses", abs(rx(-pi / 2) @ rz(.7) @ rx(pi / 2) - ry(.7)).max(), 0, 1e-12)
dl = radians(9); one = rx(pi + 2 * dl); com = rx(pi / 2 + dl) @ ry(pi + 2 * dl) @ rx(pi / 2 + dl)
ck("97 one pulse", 100 * abs(one[0, 0])**2, 2.45, .01); ck("97 composite", 1e4 * abs(com[0, 0])**2, 5.99, .01); ck("97 quarter errors cancel", abs(rx(1.8) @ ry(pi) @ rx(1.8) - ry(pi)).max(), 0, 1e-12)
W = rx(.1) @ ry(.1) @ rx(-.1) @ ry(-.1); g = 2 * acos(W.trace().real / 2); ck("97 parking", degrees(g), .573, .002); ck("97 exact", cos(g / 2), 1 - 2 * sin(.05)**4, 1e-12); ck("97 about z", abs(W - rz(.01)).max(), 0, 1e-3)
Sg = np.diag([1, 1j]); grp = [I + 0j]; i = 0
while i < len(grp):
    for A in (H, Sg):
        B2 = A @ grp[i]
        if all(same(B2, g) > 1e-9 for g in grp): grp.append(B2)
    i += 1
ck("97 24 turns", len(grp), 24, 0); ck("97 six states", len({tuple(np.round([np.vdot(g[:, 0], P @ g[:, 0]).real for P in (X, Y, Z)], 6) + 0.) for g in grp}), 6, 0)
ck("97 HS cubed", same(np.linalg.matrix_power(H @ Sg, 3), I), 0, 1e-12)
print(bad, "failed")
