"""Independent checks of the long problems for chapters 98 to 107 (mostly by building the states and matrices themselves)."""
import itertools
from math import *
import numpy as np
from scipy.linalg import expm, sqrtm
from scipy.optimize import minimize, minimize_scalar

bad = 0
def ck(name, a, b, tol=1e-9):
    global bad
    ok = abs(a - b) <= tol; bad += not ok
    print("ok  " if ok else "FAIL", name, a, b)

rng = np.random.default_rng(98)
I = np.eye(2); X = np.array([[0, 1], [1, 0]], complex); Y = np.array([[0, -1j], [1j, 0]]); Z = np.diag([1, -1]).astype(complex)
H = (X + Z) / sqrt(2); S = np.diag([1, 1j]); T = np.diag([1, np.exp(.25j * pi)])
k0, k1 = I[0].astype(complex), I[1].astype(complex); kp, km = (k0 + k1) / sqrt(2), (k0 - k1) / sqrt(2)
def kr(*a):
    r = np.eye(1)
    for m in a: r = np.kron(r, m)
    return r
v = lambda *a: kr(*[x.reshape(-1, 1) for x in a]).ravel()
P = lambda a: np.outer(a, np.conj(a))
CX = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0]], complex); CZ = np.diag([1, 1, 1, -1]).astype(complex); SW = np.eye(4)[[0, 2, 1, 3]]
rq = lambda d=2: (lambda a: a / np.linalg.norm(a))(rng.standard_normal(d) + 1j * rng.standard_normal(d))
bell = {"P+": (v(k0, k0) + v(k1, k1)) / sqrt(2), "P-": (v(k0, k0) - v(k1, k1)) / sqrt(2), "S+": (v(k0, k1) + v(k1, k0)) / sqrt(2), "S-": (v(k0, k1) - v(k1, k0)) / sqrt(2)}
B = bell["P+"]; noisy = lambda p: p * P(B) + (1 - p) * np.eye(4) / 4
ent = lambda r: -sum(x * log2(x) for x in np.linalg.eigvalsh(r) if x > 1e-14)
def trB(r): return np.einsum("ijkj->ik", r.reshape(2, 2, 2, 2))
def conc(r):
    yy = kr(Y, Y); e = np.sort(np.sqrt(np.abs(np.linalg.eigvals(r @ yy @ r.conj() @ yy))))[::-1]; return max(0, e[0] - e[1] - e[2] - e[3])
fid = lambda a, b: abs(np.vdot(a, b))**2
h2 = lambda p: -p * log2(p) - (1 - p) * log2(1 - p)

# 98
def parity(st):   # helper is the last qubit; CNOT from qubit 1, then from qubit 2
    C1 = np.zeros((8, 8)); C2 = np.zeros((8, 8))
    for a, b, c in itertools.product((0, 1), repeat=3): C1[4*a+2*b+(c ^ a), 4*a+2*b+c] = 1; C2[4*a+2*b+(c ^ b), 4*a+2*b+c] = 1
    return (C2 @ C1 @ np.kron(st, k0)).reshape(4, 2)
r = parity(v(kp, kp)); ck("98 equal -> Bell", fid(r[:, 0] * sqrt(2), B), 1); ck("98 different -> Bell", fid(r[:, 1] * sqrt(2), bell["S+"]), 1)
q = .6 * k0 + .8 * k1; ck("98 uneven", np.linalg.norm(parity(v(q, q))[:, 0])**2, .539, .001); ck("98 XX ZZ commute", abs(kr(X, X) @ kr(Z, Z) - kr(Z, Z) @ kr(X, X)).max(), 0)
def swaptest(r): return np.trace((np.eye(4) + SW) / 2 @ r).real
a = k0; b = cos(pi / 6) * k0 + sin(pi / 6) * k1; ck("98 swap test", swaptest(P(v(a, b))), .875); ck("98 tests", next(n for n in range(1, 99) if .875**n < .01), 35)
rh = .5 * (I + .8 * X); ck("98 blur", swaptest(kr(rh, rh)), .91)
HZH = {o: sum((1 / 2) * (-1)**(m * o) * (-1)**m for m in (0, 1)) for o in (0, 1)}; ck("98 paths 0", HZH[0], 0); ck("98 paths 1", HZH[1], 1)
ck("98 path time", 2.**100 / 1e18 / 3.156e7 / 1e3, 40.2, .1); ck("98 CZ in two terms", abs(kr(P(k0), I) + kr(P(k1), Z) - CZ).max(), 0); ck("98 half memory", 2**25 * 16 / 1e9, .537, .001)
K = sum(kr(m, m) for m in (X, Y, Z)); ck("98 swap in disguise", abs(K - 2 * SW + np.eye(4)).max(), 0)
J = 2 * pi * 1e8; U = lambda t: expm(-1j * J / 4 * K * t); ck("98 SWAP at 5 ns", abs(np.trace(U(5e-9).conj().T @ SW)) / 4, 1); ck("98 half entangles", conc(P(U(2.5e-9) @ v(k0, k1))), 1, 1e-6); ck("98 00 stays", fid(U(2e-9) @ v(k0, k0), v(k0, k0)), 1)

# 99
M = rng.standard_normal((2, 2)); A, C = expm(1j * (X + .3 * Y)), expm(1j * (Z - .7 * Y)); ck("99 table", abs((kr(A, C) @ M.ravel()).reshape(2, 2) - A @ M @ C.T).max(), 0, 1e-9)
ck("99 move a gate", abs(kr(A, I) @ B - kr(I, A.T) @ B).max(), 0); ck("99 weight", np.linalg.svd(np.array([[1, 1], [1, 0]]) / sqrt(3))[1][0]**2, .873, .001)
def W(n):
    s = np.zeros(2**n); s[[1 << i for i in range(n)]] = 1 / sqrt(n); return s
def pairof(s, n): m = s.reshape(4, -1); return m @ m.conj().T
for n in (3, 6): ck(f"99 W{n} pair", conc(pairof(W(n), n)), 2 / n, 1e-7); ck(f"99 W{n} budget", (n - 1) * 4 / n**2, 4 / n * (n - 1) / n)
g = np.zeros(8); g[[0, 7]] = 1 / sqrt(2); ck("99 GHZ pair", conc(pairof(g, 3)), 0, 1e-7)
def hardy(x):
    a, b = sqrt(x), sqrt((1 - x) / 2); s = a * v(k0, k0) + b * (v(k0, k1) + v(k1, k0)); u = (b * k0 - a * k1) / hypot(a, b)
    return fid(v(u, u), s), fid(v(u, k0), s), fid(v(k0, u), s), fid(v(k1, k1), s)
m = minimize_scalar(lambda x: -hardy(x)[0], bounds=(.01, .99), method="bounded", options={"xatol": 1e-10}); ck("99 Hardy", -m.fun, .0902, .0001); ck("99 Hardy at", m.x, sqrt(5) - 2, 1e-5); ck("99 Hardy nevers", sum(hardy(m.x)[1:]), 0)
ck("99 klyshko", 4e5 * 3e5 / 6e4 / 1e6, 2); ck("99 mu limit", 1 / (1 + .41421), 1 / sqrt(2), 1e-5)

# 100
for x, y, z in itertools.product((0, 1), repeat=3): ck("100 and from sums", 4 * x * y * z, x + y + z + (x ^ y ^ z) - (x ^ y) - (x ^ z) - (y ^ z))
ph = [np.exp(.25j * pi * (x + y + z + (x ^ y ^ z) - (x ^ y) - (x ^ z) - (y ^ z))) for x, y, z in itertools.product((0, 1), repeat=3)]; ck("100 CCZ", abs(np.array(ph) - ([1] * 7 + [-1])).max(), 0)
zz = lambda t: expm(-.5j * t * kr(Z, Z)); rz = lambda t: expm(-.5j * t * Z); ck("100 CZ from ZZ", abs(np.trace((kr(rz(-pi / 2), rz(-pi / 2)) @ zz(pi / 2)).conj().T @ CZ)) / 4, 1)
for t in (.3, 1.1, 2.): ck("100 entangling", conc(P(zz(t) @ v(kp, kp))), abs(sin(t)), 1e-6)
ck("100 echo", abs(kr(X, I) @ zz(.7) @ kr(X, I) @ zz(.7) - np.eye(4)).max(), 0); ck("100 time", 1e9 / 8e6, 125)
def key(U):
    w = U.ravel(); i = np.argmax(abs(w) > .3); w = w * abs(w[i]) / w[i]; return tuple(np.round(w, 5) + 0.)
cl = {key(np.eye(2, dtype=complex)): np.eye(2, dtype=complex)}; todo = list(cl.values())
while todo:
    U0 = todo.pop()
    for G in (H, S):
        if key(G @ U0) not in cl: cl[key(G @ U0)] = G @ U0; todo.append(G @ U0)
seen = dict(cl); front = list(cl.values())
for t in range(1, 6):
    new = {}
    for U0 in front:
        for c in cl.values():
            k = key(c @ T @ U0)
            if k not in seen and k not in new: new[k] = c @ T @ U0
    seen.update(new); front = list(new.values()); ck(f"100 turns with {t} T", len(seen), 24 * (3 * 2**t - 2), 0)
s = rng.standard_normal((4000000, 4)); s /= np.linalg.norm(s, axis=1)[:, None]; e = .2; ck("100 share of a ball", (abs(s[:, 0]) > cos(2 * asin(e / 2))).mean(), 4 * e**3 / 3 / pi, 1e-4)
ck("100 bound", ceil(3 * log2(1e10) - log2(96 / pi)), 95)
J2 = np.array([[0, -1], [1, 0]]); real = lambda U: np.kron(U.real, I) + np.kron(U.imag, J2); st = lambda a: np.kron(a.real, k0.real) + np.kron(a.imag, k1.real); a = rq(); U0 = S @ H @ T; ck("100 real gates", abs(real(U0) @ st(a) - st(U0 @ a)).max(), 0)

# 101
Kp = lambda g: np.diag([sqrt((1 + g) / 2), sqrt((1 - g) / 2)]); Km = lambda g: Kp(-g); a = rq()
ck("101 undo", abs(Km(.6) @ Kp(.6) @ a / .4 - a).max(), 0); ck("101 undo chance", 2 * np.linalg.norm(Km(.6) @ Kp(.6) @ a)**2, .32); Ku = np.diag([sqrt(.4 / 1.6), 1]); ck("101 better", 2 * np.linalg.norm(Ku @ Kp(.6) @ a)**2, .4)
z = np.full(20000, .6); n = 0
while (abs(z) < .9999).any(): u = np.where(rng.random(z.size) < (1 + .3 * z) / 2, .3, -.3); z = (z + u) / (1 + u * z); n += 1
ck("101 ends up", (z > 0).mean(), .8, .01); ck("101 surplus", ceil(log(999) / log(1.1 / .9)), 35)
hel = lambda p, a, b: .5 * (1 + abs(np.linalg.eigvalsh(p * P(a) - (1 - p) * P(b))).sum()); a, b = k0, .8 * k0 + .6 * k1
ck("101 prior", hel(.9, a, b), .939, .001); ck("101 joint", hel(.5, v(a, a), v(b, b)), .884, .001); p1 = hel(.5, a, b); ck("101 adaptive = joint", hel(p1, a, b), hel(.5, v(a, a), v(b, b)))
tr = [cos(t) * k0 + sin(t) * k1 for t in (0, pi / 3, 2 * pi / 3)]; op = [cos(t + pi / 2) * k0 + sin(t + pi / 2) * k1 for t in (0, pi / 3, 2 * pi / 3)]
E = [2 / 3 * P(o) for o in op]; ck("101 exclude complete", abs(sum(E) - I).max(), 0); pm = np.array([[np.trace(e @ P(t)).real for e in E] for t in tr]); ck("101 never wrong", np.trace(pm), 0)
def info(pm): j = pm / 3; q = j.sum(0); return sum(j[i, k] * log2(j[i, k] / (q[k] / 3)) for i in range(3) for k in range(3) if j[i, k] > 1e-12)
ck("101 gain not", info(pm), .585, .001); ck("101 gain name", info(np.array([[np.trace(2 / 3 * P(e) @ P(t)).real for e in tr] for t in tr])), .333, .001); ck("101 plain", 1 - fid(tr[1], tr[0]) / 3, .917, .001)
Vv = np.array([[sqrt(2 / 3) * s * o[0].real, sqrt(2 / 3) * s * o[1].real, 1 / sqrt(3)] for s, o in zip((1, -1, 1), op)]); ck("101 cube corner", abs(Vv @ Vv.T - np.eye(3)).max(), 0)

# 102
opp = lambda a: np.array([-a[1].conj(), a[0].conj()]); a = rq(); ck("102 opposite", fid(a, opp(a)), 0); u = rng.uniform(-1, 1, 2000000); ck("102 mirror by measuring", (.5 * (1 + u * u)).mean(), 2 / 3, .001)
yi = (k0 + 1j * k1) / sqrt(2); Uy = np.array([[0, -1], [1, 0]]); ck("102 third axis stays", fid(Uy @ yi, yi), 1)
def pcopy(c, M):   # largest p with c = p c^M + (1-p) f, 0 <= f <= 1, on a grid
    return max(p for p in np.linspace(0, 1, 100001)[:-1] if (c - p * c**M) / (1 - p) <= 1)
ck("102 lucky", pcopy(.6, 2), .625, 1e-4); ck("102 lucky 3", pcopy(.6, 3), .510, .001); ck("102 lucky many", pcopy(.6, 60), .4, 1e-4)
dist = {1: 1.}
for m in range(1, 10):
    nd = {}
    for n, w in dist.items(): u = (n + 1) / (m + 2); nd[n + 1] = nd.get(n + 1, 0) + w * u; nd[n] = nd.get(n, 0) + w * (1 - u)
    dist = nd
    if m + 1 in (2, 10): ck(f"102 laser {m+1} copies", sum(n * w for n, w in dist.items()) / (m + 1), (2 * m + 3) / 3 / (m + 1))
soft = lambda g, r: Kp(g) @ r @ Kp(g) + Km(g) @ r @ Km(g); ck("102 spy error", np.trace(P(km) @ soft(.5, P(kp))).real * 100, 6.70, .01); gs = sqrt(1 - .92**2); ck("102 spy g", (np.trace(P(km) @ soft(gs, P(kp))).real) / 2, .02)

qs2 = [rq() for _ in range(40)]; ck("102 same overlaps", max(abs(fid(v(a, a), v(b, b)) - fid(v(a, opp(a)), v(b, opp(b)))) for a in qs2 for b in qs2), 0)
ck("102 room parallel", np.linalg.matrix_rank(np.array([v(a, a) for a in qs2])), 3); ck("102 room opposite", np.linalg.matrix_rank(np.array([v(a, opp(a)) for a in qs2])), 4)

# 103
f = .83; e = lambda s: (k0 + np.exp(1j * s) * k1) / sqrt(2); ck("103 other side", abs((v(e(-f), e(f)) + v(e(-f + pi), e(f + pi))) / sqrt(2) - B).max(), 0); ck("103 Z repairs", fid(Z @ e(f + pi), e(f)), 1); ck("103 rate", 8e7 * 1e-4 * .2**4 / 2, 6.4)
def tele(a, al):
    pair = cos(al) * v(k0, k0) + sin(al) * v(k1, k1); tot = np.kron(a, pair).reshape(4, 2); F = 0
    for n, fix in (("P+", I), ("P-", Z), ("S+", X), ("S-", X @ Z)): F += abs(np.vdot(a, fix.conj().T @ (bell[n].conj() @ tot)))**2
    return F
t6 = [k0, k1, kp, km, yi, (k0 - 1j * k1) / sqrt(2)]   # six states average like the whole ball
for al in (0, pi / 8, pi / 4): ck("103 lopsided", np.mean([tele(a, al) for a in t6]), (2 + sin(2 * al)) / 3)
r = P(rq()); ck("103 lock", abs(sum(m @ r @ m.conj().T for m in (I, X, Z, X @ Z)) / 4 - I / 2).max(), 0); ck("103 half lock", np.trace(X @ (r + X @ r @ X) / 2).real, np.trace(X @ r).real)
same = lambda A, B: abs(abs(np.trace(A.conj().T @ B)) - 2); ck("103 H on locked", same(H @ X, Z @ H), 0); ck("103 T on locked", min(same(T @ X, X @ m @ T) for m in (S, S.conj())), 0)

# 104
hk = 6.62607015e-34 / 1.380649e-23; Gu = exp(-hk * 5e9 / .05); ck("104 fever", 100 * Gu / (1 + Gu), .817, .001); ck("104 thermometer", hk * 5e9 / log(99) * 1e3, 52.2, .1)
def link(t, d):   # qubit + one hidden spin, exact
    r = kr(P(kp), I / 2); Ut = expm(-.25j * d * t * kr(Z, Z)); return 2 * trB(Ut @ r @ Ut.conj().T)[0, 1].real
d = 2 * pi * .1; ck("104 one neighbour gone", link(5, d), 0); ck("104 back", link(10, d), -1); ck("104 many", cos(2 * pi * .01 * 4.50 / 2)**100, exp(-1), .005)
def coh(a, n=60): return np.array([exp(-a * a / 2) * a**i / sqrt(factorial(i)) for i in range(n)])
ck("104 cats overlap", coh(3.) @ coh(-3.), exp(-18), 1e-12); ck("104 cat link", coh(sqrt(.05) * 3) @ coh(-sqrt(.05) * 3), .407, .001)
def half(l):   # apply the squeeze to one half of a Bell pair
    r = np.zeros((4, 4), complex)
    for c, m, L in ((1, I, 1), (1, X, l[0]), (-1, Y, l[1]), (1, Z, l[2])): r += c * L * kr(m, m) / 4
    return r
for n, w in (("P+", .75), ("P-", -.25), ("S+", .25), ("S-", .25)): ck("104 pancake " + n, np.vdot(bell[n], half((1, 1, 0)) @ bell[n]).real, w)
low = lambda l: np.linalg.eigvalsh(half(l))[0]; ck("104 flat .5", low((.5, .5, 0)), 0); ck("104 flat .51 fails", float(low((.51, .51, 0)) < 0), 1); ck("104 inside out 1/3", low((-1 / 3,) * 3), 0)

# 105
rx = lambda t: expm(-.5j * t * X); ck("105 ordered", 1 - fid(np.linalg.matrix_power(rx(2 * asin(.01)), 50) @ k0, k0), .230, .001); ck("105 random", .5 * (1 - (1 - 2e-4)**50), .005, .0001)
rho = (P(k0) + P(kp)) / 2; w, V = np.linalg.eigh(rho); ck("105 lambda", w[1], .854, .001); mm, mb = V[:, 1], V[:, 0]
Pi = sum(P(v(*c)) for c in ((mm, mm, mm), (mb, mm, mm), (mm, mb, mm), (mm, mm, mb)))
for c in itertools.product((k0, kp), repeat=3): ck("105 corner", np.vdot(v(*c), Pi @ v(*c)).real, .942, .0005)
I2 = lambda r: ent(trB(r)) + ent(trB(SW @ r @ SW)) - ent(r); r = P(B); ck("105 Bell", I2(r), 2, 1e-9); r = (r + kr(Z, I) @ r @ kr(Z, I)) / 2; ck("105 one bit", I2(r), 1, 1e-9); r = (r + kr(X, I) @ r @ kr(X, I)) / 2; ck("105 two bits", I2(r), 0, 1e-9); ck("105 noisy", I2(noisy(.9)), 1.497, .001)
def err(n): return .5 * sum(comb(n, j) * min(.5**n, .9**j * .1**(n - j)) for j in range(n + 1))
ck("105 rule holds", float(all(err(n) <= .5 * (sqrt(.45) + sqrt(.05))**n for n in range(1, 60))), 1); ck("105 coins by the rule", next(n for n in range(1, 99) if .5 * (sqrt(.45) + sqrt(.05))**n < .001), 56); ck("105 coins exactly", next(n for n in range(1, 99) if err(n) < .001), 43)
F = fid(kp, sqrt(.9) * k0 + sqrt(.1) * k1); ck("105 copies", next(n for n in range(1, 99) if .5 * (1 - sqrt(1 - F**n)) < .001), 25)

# 106
o = max(-minimize(lambda t: -fid(B, v(cos(t[0]) * k0 + sin(t[0]) * np.exp(1j * t[1]) * k1, cos(t[2]) * k0 + sin(t[2]) * np.exp(1j * t[3]) * k1)), rng.random(4) * 3).fun for _ in range(5)); ck("106 products", o, .5, 1e-6)
ck("106 three settings", abs((np.eye(4) + kr(X, X) - kr(Y, Y) + kr(Z, Z)) / 4 - P(B)).max(), 0); ck("106 F", (1 + .92 + .88 + .9) / 4, .925)
sim = sum(s * (2 * rng.binomial(1000, (1 + e) / 2, 200000) / 1000 - 1) for s, e in ((1, .92), (-1, -.88), (1, .9))) / 4; ck("106 error", sim.std(), .0060, .0001)
cs = lambda x: np.cumsum(sorted(x, reverse=True)); aa, bb, cc = [.4, .4, .1, .1], [.5, .25, .25, 0], [.6, .4]; pr = lambda x: [i * j for i in x for j in cc]; le = lambda x, y: float((cs(x) <= cs(y) + 1e-12).all())
ck("106 no way", le(aa, bb) + le(bb, aa), 0); ck("106 catalyst", le(pr(aa), pr(bb)), 1); ck("106 third sum", cs(pr(aa))[2], .64); ck("106 no friend", min(np.cumsum(aa[::-1])[::-1][i] / np.cumsum(sorted(bb))[::-1][i] for i in range(3)), .8)
ck("106 hashing", 1000 * (1 - h2(.1)), 531, .1); ck("106 yield", 1 - ent(noisy(.9)), .497, .001); from scipy.optimize import brentq
ck("106 S=1 at F", (1 + 3 * brentq(lambda p: ent(noisy(p)) - 1, .5, .9)) / 4, .81, .002); C = conc(noisy(.9)); ck("106 concurrence", C, .85, 1e-7); ef = h2((1 + sqrt(1 - C * C)) / 2); ck("106 cost", ef, .789, .001); ck("106 share", (1 - ent(noisy(.9))) / ef, .630, .001)

# 107
qs = ((0, 0, 0), (0, 1, 1), (1, 0, 1), (1, 1, 0)); ck("107 best plan", max(sum((a[x] * b[y] * c[w] == (1 if x + y + w == 0 else -1)) for x, y, w in qs) / 4 for a in itertools.product((1, -1), repeat=2) for b in itertools.product((1, -1), repeat=2) for c in itertools.product((1, -1), repeat=2)), .75)
g = g.astype(complex)
for x in qs: ck("107 GHZ", np.vdot(g, kr(*[(X, Y)[i] for i in x]) @ g).real, 1 if sum(x) == 0 else -1)
ax = lambda t: cos(t) * Z + sin(t) * X
for N in (2, 5):
    win = [.5 * (1 + (1 if j < 2 * N - 1 else -1) * np.vdot(B, kr(ax(pi / 2 / N * j), ax(pi / 2 / N * ((j + 1) % (2 * N)))) @ B).real) for j in range(2 * N)]; ck(f"107 chain {N}", min(win), cos(pi / 4 / N)**2); ck(f"107 chain {N} even", max(win) - min(win), 0)
ck("107 chain classical", max(sum((s[j] == s[(j + 1) % 6]) == (j < 5) for j in range(6)) / 6 for s in itertools.product((0, 1), repeat=6)), 5 / 6)
def Sg(eta):   # +1 when silent
    t = 0
    for x, y, sg in ((0, 0, 1), (0, 1, 1), (1, 0, 1), (1, 1, -1)):
        A = ax((0, pi / 2)[x]); Bb = ax((pi / 4, -pi / 4)[y]); f = lambda M: eta * M + (1 - eta) * I; t += sg * np.vdot(B, kr(f(A), f(Bb)) @ B).real
    return t
ck("107 detectors", brentq(lambda e: Sg(e) - 2, .5, 1), .828, .001); ck("107 formula", Sg(.9), 2 * sqrt(2) * .81 + .02); ck("107 light", 1300 / 299.792458, 4.34, .01)
Pq = cos(pi / 8)**2; ck("107 ten boxes", sum(comb(10, j) * (1 - Pq)**j * Pq**(10 - j) for j in range(0, 11, 2)), .516, .001)
print(bad, "failed")
