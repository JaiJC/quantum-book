"""Independent checks of the long problems for chapters 108 to 117 (mostly by simulating the states and circuits themselves)."""
import itertools
from math import *
import numpy as np
from scipy.linalg import expm
from scipy.special import j0, jn_zeros
from scipy.stats import binom

bad = 0
def ck(name, a, b, tol=1e-9):
    global bad
    ok = abs(a * 1 - b * 1) <= tol if not isinstance(a, np.bool_) else bool(a) == b; bad += not ok
    print("ok  " if ok else "FAIL", name, a, b)

rng = np.random.default_rng(108)
I = np.eye(2, dtype=complex); X = np.array([[0, 1], [1, 0]], complex); Y = np.array([[0, -1j], [1j, 0]]); Z = np.diag([1, -1]).astype(complex)
H = (X + Z) / sqrt(2); S = np.diag([1, 1j]); CZ = np.diag([1, 1, 1, -1]).astype(complex)
Ph = lambda a: np.diag([1, np.exp(1j * a)])
kp = np.array([1, 1]) / sqrt(2) + 0j
def kr(*a):
    r = np.eye(1)
    for m in a: r = np.kron(r, m)
    return r
L = dict(I=I, X=X, Y=Y, Z=Z); pauli = lambda s: kr(*[L[c] for c in s])
fid = lambda a, b: abs(np.vdot(a, b))**2
rq = lambda d=2: (lambda a: a / np.linalg.norm(a))(rng.standard_normal(d) + 1j * rng.standard_normal(d))
def graph(n, E):
    v = np.ones(2**n, complex) / sqrt(2**n)
    for x in range(2**n):
        for a, b in E: v[x] *= -1 if (x >> (n - 1 - a)) & (x >> (n - 1 - b)) & 1 else 1
    return v
def entropy(v, n, A):
    t = v.reshape([2] * n); B = [i for i in range(n) if i not in A]
    p = np.linalg.svd(np.transpose(t, A + B).reshape(2**len(A), -1), compute_uv=False)**2
    return -sum(x * log2(x) for x in p if x > 1e-12)
def F(N): k = np.arange(N); return np.exp(2j * pi * np.outer(k, k) / N) / sqrt(N)
def ordr(a, N):
    y, r = a % N, 1
    while y != 1: y = y * a % N; r += 1
    return r

# 108
sq = graph(4, [(0, 1), (1, 2), (2, 3), (3, 0)]); ck("108 rules", min(np.vdot(sq, pauli(s) @ sq).real for s in ("XZIZ", "ZXZI", "IZXZ", "ZIZX")), 1)
ch = graph(3, [(0, 1), (1, 2)])
for s in (1, -1):
    w = np.einsum("a,iaj->ij", np.array([1, s]) / sqrt(2), ch.reshape(2, 2, 2)).ravel(); ck("108 chance", np.vdot(w, w).real, .5); w /= np.linalg.norm(w)
    ck("108 ends XX", np.vdot(w, pauli("XX") @ w).real, 1); ck("108 ends ZZ", np.vdot(w, pauli("ZZ") @ w).real, s)
w = sq.reshape([2] * 4)[1].ravel() * sqrt(2); rest = graph(3, [(0, 1), (1, 2)]); ck("108 rub out", fid(w, pauli("ZIZ") @ rest), 1)
ck("108 corners", entropy(sq, 4, [0, 2]), 1); ck("108 neighbours", entropy(sq, 4, [0, 1]), 2)
def cliff(n):   # count pairs of images directly
    P = [p for p in itertools.product(range(4), repeat=n) if any(p)]; ac = lambda p, q: sum(a and b and a != b for a, b in zip(p, q)) % 2
    return P, ac
P, ac = cliff(2); ck("108 half anticommute", max(sum(ac(p, q) for q in P) for p in P), 8); ck("108 same for all", min(sum(ac(p, q) for q in P) for p in P), 8)
p, q = next((p, q) for p in P for q in P if ac(p, q)); R = [r for r in P if not ac(p, r) and not ac(q, r)]; ck("108 one qubit left", sum(ac(a, b) for a in R for b in R) * 4, 24)
ck("108 two-qubit gates", 30 * 16 * 24, prod(2 * (4**j - 1) * 4**j for j in (1, 2))); ck("108 three", prod(2 * (4**j - 1) * 4**j for j in (1, 2, 3)), 92897280); ck("108 classes", 576 + 5184 * 2 + 576, 11520); ck("108 CNOTs", (5184 * 3 + 3 * 576) / 11520, 1.5)
pp, qq = (1 / sqrt(2) + .5) / 2, (1 / sqrt(2) - .5) / 2; ck("108 p", pp, .604, .001); ck("108 q", qq, .104, .001); mag = pp * (I + X) / 2 + pp * (I + Y) / 2 - qq * (I - X) / 2 - qq * (I - Y) / 2; v = Ph(pi / 4) @ kp; ck("108 weights give magic", abs(mag - np.outer(v, v.conj())).max(), 0)

# 109
def gl(n): return sum(round(np.linalg.det(np.array(m).reshape(n, n))) % 2 for m in itertools.product((0, 1), repeat=n * n))
ck("109 tables 2", gl(2), 6); ck("109 tables 3", gl(3), 168); ck("109 share", prod(1 - 2.**-k for k in range(1, 60)), .2888, 1e-4); ck("109 bound", ceil((1e4 + log2(.2888)) / log2(9900)), 754)
for a, b in itertools.product((0, 1), repeat=2):
    x, y = a, b; y ^= x; x ^= y; y ^= x; ck("109 swap", (x, y) == (b, a), True)
psi = rq(); al, be = .7, 1.9; pair = CZ @ np.kron(psi, kp)
def look(st, ang, s, n): return np.tensordot(np.array([1, s * np.exp(1j * ang)]) / sqrt(2), st.reshape(2, -1), 1)
for s in (1, -1):
    o = look(pair, al, s, 2); ck("109 look half", np.vdot(o, o).real, .5); ck("109 look", fid(o * sqrt(2), (I if s == 1 else X) @ H @ Ph(al) @ psi), 1)
    o = o * sqrt(2); t = look(CZ @ np.kron(o, kp), s * be, 1, 2) * sqrt(2); ck("109 adapt", fid(t, (I if s == 1 else Z) @ H @ Ph(be) @ H @ Ph(al) @ psi), 1)
CN = lambda c, t, n: np.eye(2**n)[[x ^ (((x >> (n - 1 - c)) & 1) << (n - 1 - t)) for x in range(2**n)]]
th = .83; Rz = np.diag([np.exp(-.5j * th), np.exp(.5j * th)]); lad = CN(2, 3, 4) @ CN(1, 2, 4) @ CN(0, 1, 4); ck("109 flag", abs(lad.T @ kr(I, I, I, Rz) @ lad - expm(-.5j * th * pauli("ZZZZ"))).max(), 0)
V = S @ H; ck("109 V", abs(V @ Z @ V.conj().T - Y).max(), 0); W = kr(H, I, V, I); ck("109 letters", abs(W @ expm(-.5j * th * pauli("ZZZZ")) @ W.conj().T - expm(-.5j * th * pauli("XZYZ"))).max(), 0)
A2 = CN(3, 4, 5) @ CN(2, 4, 5); ck("109 sign error spreads", abs(A2 @ pauli("IIIIZ") @ A2.T - pauli("IIZZZ")).max(), 0)

# 110
ck("110 read all", binom.cdf(60, 100, .5), .9824, 1e-4); N = 6; x = 0b101101; amp = np.array([(-1)**bin(x & y).count("1") if bin(y).count("1") <= 4 else 0 for y in range(64)]); full = np.array([(-1)**bin(x & y).count("1") for y in range(64)]) / 8
D = sum(comb(6, k) for k in range(5)); ck("110 small case", (amp @ full)**2 / D, D / 64)
ck("110 one try", .5 * (1 + sin(radians(25))), .711, .001); from scipy.optimize import linprog
A = np.array([[cos(radians(50 * k)) for k in range(5)], [sin(radians(50 * k)) for k in range(5)], [1] * 5]); ck("110 exact with 4", linprog(np.zeros(5), A_eq=A, b_eq=[0, 0, 1]).status, 0); ck("110 not with 3", linprog(np.zeros(4), A_eq=A[:, :4], b_eq=[0, 0, 1]).status, 2)
f = lambda x: ((x >> 3) & (x >> 2) & 1) ^ ((x >> 1) & x & 1); H4 = kr(H, H, H, H); G = np.diag([(-1.)**f(x) for x in range(16)]); u = np.ones(16) / 4
ck("110 bent", max(abs(abs(H4 @ G @ u) - .25)), 0)
for s in range(16): ck("110 shift", abs((H4 @ G @ H4 @ np.diag([(-1.)**f(x ^ s) for x in range(16)]) @ u)[s])**2, 1)
n = 10; s = 0b1011001110; sg = np.array([(-1)**bin(s & x).count("1") for x in range(2**n)]); lie = np.ones(2**n); lie[rng.choice(2**n, 2**n // 4, replace=False)] = -1; ck("110 liar", (sg * lie * sg).mean()**2, .25)

# 111
P = rng.permutation(256); k1, k2 = 0b10110101, 77; E = lambda x: P[x ^ k1] ^ k2; ck("111 cipher", all((E(x) ^ P[x]) == (E(x ^ k1) ^ P[x ^ k1]) for x in range(256)), True); ck("111 second key", E(0) ^ P[k1], k2)
dot = lambda a, b: bin(a & b).count("1") % 2; ck("111 by hand", [s for s in range(1, 16) if not any(dot(s, y) for y in (8, 5, 3))][0], 7); ck("111 years", 2**65 / 1e9 / 3.156e7, 1169, 1)
Kf = [0, 12, 3, 15]; v = np.zeros(16); v[[5 ^ s for s in Kf]] = .5; pr = abs(H4 @ v)**2; ck("111 family", sum(pr > 1e-12), 4); ck("111 family clues", all((pr[y] > 1e-12) == (not any(dot(y, s) for s in Kf)) for y in range(16)), True)
N, s, x0 = 16, 11, 9
for k in range(N):
    a = np.exp(2j * pi * ((x0 + s) % N) * k / N), np.exp(2j * pi * x0 * k / N); ck("111 tilted qubit", abs(a[1] / a[0] - np.exp(-2j * pi * k * s / N)), 0)
ck("111 angle", 360 * 55 / 16 % 360, 157.5); w = lambda k: np.array([1, np.exp(-2j * pi * k * s / N)]) / sqrt(2); t = (CN(0, 1, 2) @ np.kron(w(13), w(5))).reshape(2, 2); ck("111 sum", fid(t[:, 0] * sqrt(2), w(2)), 1); ck("111 difference", fid(t[:, 1] * sqrt(2), w(8)), 1)
h2 = lambda p: -p * log2(p) - (1 - p) * log2(1 - p); ck("111 clues", ceil(20 / (1 - h2(.1))), 38); ck("111 clean", .9**19, .135, .001); ck("111 thousand", -999 * log10(.9), 46, .5)

# 112
b, a = 5, 6; hands = lambda b, n=4: [b / 2**j % 1 for j in range(1, n + 1)]; ck("112 hands", max(abs(np.array(hands(5)) - [.5, .25, .625, .3125])), 0)
for a, b in ((6, 5), (13, 6)):
    v = F(16)[:, b] * np.exp(2j * pi * a * np.arange(16) / 16); ck("112 add", abs((F(16).conj().T @ v)[(a + b) % 16])**2, 1)
ck("112 mirror", abs(F(16) @ F(16) - np.eye(16)[[-j % 16 for j in range(16)]]).max(), 0); ck("112 stays", np.sum(np.linalg.eigvalsh((F(64) @ F(64)).real) > 0), 33)
ev = np.linalg.eigvals(F(4)); ck("112 tones", [round(sum(abs(ev - z) < 1e-6)) for z in (1, -1, 1j, -1j)] == [2, 1, 1, 0], True)
N = 12; ck("112 not narrow twice", min(m * sum(abs(np.fft.fft(np.where(np.isin(np.arange(N), c), 1., 0))) > 1e-9) for m in range(1, 5) for c in itertools.combinations(range(N), m)) >= N, True)
v = np.zeros(64); v[::8] = 1; ck("112 comb", sum(abs(np.fft.fft(v)) > 1e-9), 8)
def drum(t, w):   # chance of: k = 0, one other peak, one ordinary place
    r = []; c = np.arange(3, 1024, 16)
    for _ in range(2000):
        a = rng.choice(c, t, replace=False); v = np.zeros(1024); v[a] = 1; v[rng.choice(np.setdiff1d(np.arange(1024), a), w, replace=False)] = 1
        p = abs(np.fft.fft(v))**2 / 1024 / (t + w); r.append((p[0], p[64::64].mean(), (1 - p[::64].sum()) / 1008))
    return np.mean(r, axis=0)
o = drum(45, 0); ck("112 lost beats", o[0] + 15 * o[1], 45 / 64, .001); o = drum(45, 45); ck("112 zero", o[0], .088, .001); ck("112 false beats", o[1], .022, .002); ck("112 stands out", o[1] / o[2], 34, 1.5)

# 113
h = 4.135667696; ck("113 folded", 10 % h, 1.729, .001); ck("113 second", 10 % (h / 1.1), 2.481, .001); ck("113 together", 10 * h, 11 * h / 1.1)
def spread(a):   # average of 2-2cos over random phases, by the full Fourier read-out
    T = len(a); r = 0
    for f0 in rng.random(200):
        q = abs(np.fft.fft(a * np.exp(2j * pi * f0 * np.arange(T))) / sqrt(T))**2; r += (q * (2 - 2 * np.cos(2 * pi * (np.arange(T) / T - f0)))).sum() / 200
    return sqrt(r)
T = 1024; a = np.ones(T) / sqrt(T); ck("113 flat", spread(a), .0442, .0015); a = np.sin(pi * np.arange(1, T + 1) / (T + 1)); a /= np.linalg.norm(a); ck("113 soft", spread(a), .003065, 5e-6)
def rough(ph, t, m):
    est = None
    for j in range(t):
        z = 2 * pi * 2**j * ph; c = 2 * rng.binomial(m, (1 + cos(z)) / 2) / m - 1; s_ = 2 * rng.binomial(m, (1 + sin(z)) / 2) / m - 1; g = atan2(s_, c) / 2 / pi
        est = g % 1 if est is None else (g + round(2**j * est - g)) / 2**j
    return est
d = [(lambda p: (rough(p, 10, 100) - p + .5) % 1 - .5)(rng.random()) for _ in range(3000)]; ck("113 votes", max(abs(np.array(d))) < 2e-4, True); ck("113 votes scatter below", np.std(d) <= 3.1e-5, True)
ck("113 fading", h / 2e-5 * 1e-6, .207, .001); ck("113 runs", 1 / (.5 * (1 - cos(radians(9)))), 162, .6)

# 114
ck("114 lock", 2**7 % 55, 18); ck("114 d", [d for d in range(40) if 7 * d % 40 == 1][0], 23); ck("114 rhythm", ordr(18, 55), 20); ck("114 same", ordr(2, 55), 20); ck("114 unlock", 18**3 % 55, 2); ck("114 owner", 18**23 % 55, 2)
ck("114 rhythm always unlocks", all((lambda c: c**[d for d in range(1, 41) if 7 * d % ordr(c, 55) == 1 % ordr(c, 55)][0] % 55 == m)(m**7 % 55) for m in range(2, 55) if gcd(m, 55) == 1), True)
ck("114 log", 2**7 % 23, 13); st = np.zeros((11, 11)); [st.__setitem__((a, b), 1) for a in range(11) for b in range(11) if (a + 7 * b) % 11 == 4]; p = abs(np.fft.fft2(st))**2 > 1e-9; ck("114 two clocks", all(p[k, l] == (l == 7 * k % 11) for k in range(11) for l in range(11)), True)
def works(N):
    g = [a for a in range(1, N) if gcd(a, N) == 1]; return sum((r := ordr(a, N) if a > 1 else 1) % 2 == 0 and a**(r // 2) % N != N - 1 for a in g) / len(g)
ck("114 works 35", works(35), .75); ck("114 works 27", works(27), 0); ck("114 at least half", min(works(N) for N in (15, 21, 33, 35, 39, 51, 55, 57, 65, 69, 77, 85, 91)) >= .5, True)
ck("114 two readings", np.mean([lcm(6 // gcd(a, 6), 6 // gcd(b, 6)) == 6 for a in range(6) for b in range(6)]), 2 / 3); ck("114 worst", 6 / pi**2, .608, .001)

# 115
def grov(a, good, k):
    v = a.copy()
    for _ in range(k): v = np.where(good, -v, v); v = 2 * a * (a @ v) - v
    return (v[good]**2).sum()
s2 = 8 * sin(pi / 10)**2; ck("115 harder", s2, .764, .001); a = np.kron(np.ones(8) / sqrt(8), [sqrt(1 - s2), sqrt(s2)]); g = np.zeros(16, bool); g[7] = True; ck("115 certain", grov(a, g, 2), 1)
a = np.ones(10000) / 100; g = np.zeros(10000, bool); g[:4] = True; ck("115 random stop", np.mean([grov(a, g, k) for k in range(50)]), .595, .001)
t = asin(1e-3); ck("115 rounds", ceil((pi / 2 / t - 1) / 2), 785); ck("115 machines", (pi / 4 * 2**64 / 3.156e13)**2 / 1e11, 2.11, .01)
seen = np.zeros(9); n = 60000
for _ in range(n):
    r = rng.integers(1, 201)
    while r:
        if r < 9: seen[r] += 1
        r = rng.integers(1, r) if r > 1 else 0
for j in (2, 5): ck(f"115 record {j}", seen[j] / n, 1 / j, .008)
ck("115 bill", pi / 4 * 1000 * sum(1 / j / sqrt(j - 1) for j in range(2, 10**6 + 1)), 1460, 2); ck("115 records", sum(1 / j for j in range(1, 10**6 + 1)), 14.4, .01)

# 116
x = np.arange(4) / 4; f = x**2; ck("116 share", f.mean(), .21875); ck("116 variance", f.var(), .0479, 1e-4); ck("116 coin", f.mean() * (1 - f.mean()) / f.var(), 3.6, .05)
q = 1 - 8 / pi**2; ck("116 middle", 100 * binom.sf(4, 9, q), 1.56, .01); ck("116 middle 25", 100 * binom.sf(12, 25, q), .021, .001); T = 4096; ck("116 two marks", min(sum((sin(pi * (d - m)) / (T * sin(pi * (d - m) / T)))**2 for m in (0, 1)) for d in np.linspace(.01, .99, 99)), 8 / pi**2, 1e-5)
ck("116 rounds", 2 * pi * 1e-3 / 1e-7 / 1e3, 62.8, .1); k = np.array([0, 1, 2, 4, 8, 16, 32, 64]); n = 2 * k + 1; ck("116 squares", (n**2).sum(), 22360); ck("116 uses", n.sum(), 262)
t0, res = .3, []; grid = np.linspace(t0 - .01, t0 + .01, 4001)
for _ in range(1500):
    y = rng.binomial(100, np.sin(n * t0)**2); L_ = sum(a * np.log(np.sin(m * grid)**2 + 1e-300) + (100 - a) * np.log(np.cos(m * grid)**2 + 1e-300) for a, m in zip(y, n)); res.append(grid[L_.argmax()])
ck("116 vernier by trial", np.std(res) * 1e4, 3.34, .25)

# 117
n = 201; A = np.diag(np.ones(n - 1), 1) + np.diag(np.ones(n - 1), -1); v = expm(-1j * .5 * 10 * A)[:, 100]; p = abs(v)**2; ck("117 spread", sqrt((p * (np.arange(n) - 100)**2).sum()), sqrt(50), 1e-6)
ck("117 home", p[100], j0(10)**2, 1e-9); ck("117 zero", jn_zeros(0, 1)[0], 2.405, .001)
HC = sum(kr(*[X if i == j else I for i in range(6)]) for j in range(6)); ck("117 cube", abs(expm(-.5j * pi * HC)[63, 0])**2, 1); ck("117 cube early", sin(.45 * pi)**20, .781, .001)
M = np.zeros((10, 10))
for d in range(1, 11):
    M[d - 1, d - 1] = 1
    if d > 1: M[d - 1, d - 2] = -d / 10
    if d < 10: M[d - 1, d] = -(10 - d) / 10
ck("117 cube stroll", np.linalg.solve(M, np.ones(10))[-1], 1187, .6)
def hw(t, c):
    a = np.zeros((2, 2 * t + 3), complex); a[:, t + 1] = c
    for _ in range(t): l, r = (a[0] + a[1]) / sqrt(2), (a[0] - a[1]) / sqrt(2); a = np.array([np.roll(l, -1), np.roll(r, 1)])
    return sqrt(((abs(a)**2).sum(0) * (np.arange(2 * t + 3) - t - 1)**2).sum())
sy = np.array([1, 1j]) / sqrt(2); ck("117 ten steps", hw(10, sy) * 10, 54.1, .7); ck("117 looked at", .541 * sqrt(10 * 1000), 54.1, .05)
def cliffwalk(steps, c=0):
    a = np.zeros((2, steps + 4)); a[c, 1] = 1; out = []
    for _ in range(steps): l, r = (a[0] + a[1]) / sqrt(2), (a[0] - a[1]) / sqrt(2); a = np.zeros_like(a); a[0, :-1] = l[1:]; a[1, 1:] = r[:-1]; out.append(a[0, 0]**2); a[:, 0] = 0
    return out
o = cliffwalk(4000); ck("117 step 1", o[0], .5); ck("117 step 3", o[2], .125); ck("117 step 5", o[4], 0); ck("117 for ever", sum(o), 2 / pi, 1e-5)
# added at the fact-check
t = asin(sqrt(1 / 8)); ck("115 third round worse", sin(7 * t)**2, .330, .001); ck("115 beyond rank 100", sum(1 / j / sqrt(j - 1) for j in range(101, 10**6 + 1)) / 1.8583, .106, .001)
ck("112 three neighbours", min(int((abs(np.fft.fft(c, 1000)) > 1e-9).sum()) for c in ([1, 1, 1], [1, -2, 1], [1, -2 * cos(pi / 100), 1])), 998); ck("113 first hand alone", 1 / (2 * pi * sqrt(102300)) / (.1 / (2 * pi * 512)), 16, .05)
ck("116 flights", 1e8 / (2 * 62832), 796, 1)
print(bad, "failed")
