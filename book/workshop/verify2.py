"""Checks for the derivation steps of the workshops for Chapters 21-54 (the ones not in verify.py) and the practice exam.
Run: python3 book/workshop/verify2.py   (needs sympy and numpy)"""
import numpy as np, sympy as sp, math
from sympy import symbols, sqrt, exp, pi, oo, integrate, diff, simplify, Rational as R, sin, cos, I, Matrix, eye, kronecker_product as kr
bad = 0
def ok(name, c):
    global bad; c = bool(c); bad += not c; print("ok  " if c else "FAIL", name)
def near(a, b, t=1e-6): return abs(complex(a) - complex(b)) < t*max(1, abs(b))
def quad(f, a, b, n=200001):
    x = np.linspace(a, b, n); y = f(x); h = x[1]-x[0]
    return h/3*(y[0]+y[-1]+4*y[1:-1:2].sum()+2*y[2:-1:2].sum())
x, y, r, t, k, a, b, m, w, hb, T, E, V, n, th = symbols("x y r t k a b m omega hbar T E V n theta", positive=True)
X, Y, Z, one = Matrix([[0,1],[1,0]]), Matrix([[0,-I],[I,0]]), Matrix([[1,0],[0,-1]]), eye(2)

# 21
B = symbols("B", positive=True)
ok("21 equipartition", simplify(-diff(sp.log(integrate(exp(-B*a*y**2), (y,-oo,oo))), B) - 1/(2*B)) == 0)
th0 = symbols("theta0", positive=True); u_ = 3*th0/(exp(th0/T)-1); xx = th0/T
ok("21 Einstein heat capacity", simplify(diff(u_, T)/3 - xx**2*exp(xx)/(exp(xx)-1)**2) == 0)
K, c = symbols("K c", positive=True); re = K/(m*c**2); rdot = symbols("rdot")
s = sp.solve(K/(2*r**2)*rdot + 2*K*(K/(m*r**2))**2/(3*c**3), rdot)[0]
ok("21 classical fall", simplify(s + 4*re**2*c/(3*r**2)) == 0)
ok("21 fall time", near((0.529177e-10)**3/(4*(2.81794e-15)**2*2.998e8), 1.556e-11, 1e-2))
# 22
q = symbols("q", positive=True)
ok("22 mean number", simplify(q*diff(1/(1-q), q)*(1-q) - q/(1-q)) == 0)
ok("22 integral pi^4/15", near(quad(lambda x: np.where(x>0, x**3/np.expm1(np.where(x>0,x,1)), 0), 0, 80), math.pi**4/15))
N = 60; g = np.arange(1, N+1); G = np.add.outer(np.add.outer(g**2, g**2), g**2)
ok("22 octant counting tends to a volume", abs((G < N*N).sum()/(math.pi*N**3/6) - 1) < 0.05)
# 23
E1, E2, M = symbols("E1 E2 M", positive=True)
lhs = (E1-E2+M)**2 - M**2 - (E1**2+E2**2-2*E1*E2*cos(th))
ok("23 Compton", simplify(sp.solve(lhs, E2)[0] - 1/(1/E1+(1-cos(th))/M)) == 0)
# 24
v = n*hb/(m*r); rn = sp.solve(m*v**2/r - K/r**2, r)[0]
ok("24 Bohr radius", simplify(rn - n**2*hb**2/(m*K)) == 0)
ok("24 Bohr energy", simplify((m*v**2/2-K/r).subs(r, rn) + m*K**2/(2*hb**2*n**2)) == 0)
# 25
ph = symbols("phi", real=True)
ok("25 two slits", simplify(sp.expand((1+exp(I*ph))*(1+exp(-I*ph))).rewrite(cos) - 4*cos(ph/2)**2) == 0)
ok("25 one wide slit", simplify(integrate(cos(2*k*x), (x,-a/2,a/2)) - a*sin(k*a)/(k*a)) == 0)
# 27
S = cos(th)*Z + sin(th)*X; up = Matrix([cos(th/2), sin(th/2)])
ok("27 tilted eigenvector", simplify(sp.expand_trig((S*up-up).applyfunc(lambda e: e.subs(th, 2*y)))) == sp.zeros(2,1))
ok("27 eigenvalues", set(simplify(e) for e in S.eigenvals()) == {1, -1})
# 28
ok("28 flat state in a box", simplify(integrate(sqrt(2)*sin(pi*x), (x,0,1))**2 - 8/pi**2) == 0)
ok("28 cusp transform", simplify(2*integrate(exp(-x/b)*cos(k*x), (x,0,oo)) - 2*b/(1+k**2*b**2)) == 0)
# 32: propagate a real, non-Gaussian packet on a grid and test the width law
L_, N_ = 160., 4096; xs = (np.arange(N_)-N_/2)*L_/N_; ks = 2*np.pi*np.fft.fftfreq(N_, L_/N_)
p0 = np.exp(-xs**2/4) * (1+0.5*xs**2); p0 = p0/np.sqrt((p0**2).sum())
wid = lambda p: (np.abs(p)**2*xs**2).sum()
pk = np.fft.fft(p0); dp2 = (np.abs(pk)**2*ks**2).sum()/(np.abs(pk)**2).sum()
pt = np.fft.ifft(pk*np.exp(-0.5j*ks**2*3))
ok("32 width law for a non-Gaussian real packet", near(wid(pt), wid(p0)+9*dp2, 1e-6))
# 35
h_ = sp.Function("h"); eps = symbols("epsilon"); ps = h_(x)*exp(-x**2/2)
ok("35 Hermite equation", simplify((diff(ps,x,2)-(x**2-eps)*ps)*exp(x**2/2) - (diff(h_(x),x,2)-2*x*diff(h_(x),x)+(eps-1)*h_(x))) == 0)
ok("35 h=1-2y^2 solves n=2", simplify(diff(1-2*x**2,x,2)-2*x*diff(1-2*x**2,x)+4*(1-2*x**2)) == 0)
# 37
u1 = sin(k*r)/(k*r)-cos(k*r)
ok("37 l=1 solution", simplify(diff(u1,r,2)-2*u1/r**2+k**2*u1) == 0)
ok("37 first zero 4.4934", near(math.tan(4.493409457909), 4.493409457909, 1e-6))
# 39
def J(j):
    d = int(2*j+1); ms = [j-i for i in range(d)]; Jp = np.zeros((d,d))
    for i in range(1,d): Jp[i-1,i] = math.sqrt(j*(j+1)-ms[i]*(ms[i]+1))
    return (Jp+Jp.T)/2, (Jp-Jp.T)/2j, np.diag(ms).astype(complex)
def rot(H, al):
    e, U = np.linalg.eigh(H); return U@np.diag(np.exp(-1j*al*e))@U.conj().T
for j in (.5, 1, 1.5, 2):
    A, Bm, C = J(j); d = len(A)
    ok(f"39 j={j}: algebra, J^2, full turn", np.allclose(A@Bm-Bm@A, 1j*C) and np.allclose(A@A+Bm@Bm+C@C, j*(j+1)*np.eye(d)) and np.allclose(rot(A, 2*np.pi), (-1)**round(2*j)*np.eye(d)))
# 40
D, Om = 0.7, 1.3; W = math.hypot(D, Om); U = rot(np.array([[D,Om],[Om,-D]])/2, 2.1)
ok("40 Rabi", near(abs(U[1,0])**2, Om**2/W**2*math.sin(W*2.1/2)**2))
hp = rot(np.array([[0,1],[1,0]])/2, np.pi/2); dl = 0.9
ok("40 Ramsey", near(abs((hp@np.diag([np.exp(-1j*dl/2),np.exp(1j*dl/2)])@hp)[1,0])**2, math.cos(dl/2)**2))
# 41
def tot(js):
    ds = [int(2*j+1) for j in js]; out = [0,0,0]
    for i, j in enumerate(js):
        for c_ in range(3):
            M_ = np.eye(1)
            for l_, d in enumerate(ds): M_ = np.kron(M_, J(j)[c_] if l_ == i else np.eye(d))
            out[c_] = out[c_] + M_
    return sum(o@o for o in out), out
J2, _ = tot([1,.5]); ok("41 1 x 1/2", np.allclose(np.linalg.eigvalsh(J2), [.75]*2+[3.75]*4))
J2, _ = tot([.5]*3); ok("41 three halves: two doublets", np.allclose(np.linalg.eigvalsh(J2), [.75]*4+[3.75]*4))
J2, o = tot([1,.5]); vv = np.zeros(6); vv[0*2+1] = 1/math.sqrt(3); vv[1*2+0] = math.sqrt(2/3)
ok("41 |3/2,1/2>", np.allclose(J2@vv, 3.75*vv) and np.allclose(o[2]@vv, .5*vv))
# 42
qB, px = symbols("qB p_x", positive=True)
ok("42 Landau completes the square", simplify((hb*k-qB*x)**2/(2*m) - m/2*(qB/m)**2*(x-hb*k/qB)**2) == 0)
# 43
f1, f2 = sqrt(2)*sin(pi*x), sqrt(2)*sin(2*pi*x)
ok("43 x12 = 16/9pi^2", simplify(abs(integrate(x*f1*f2, (x,0,1))) - 16/(9*pi**2)) == 0)
g1, g2 = sqrt(2)*sin(pi*y), sqrt(2)*sin(2*pi*y)
ex = {s_: integrate(integrate(sp.expand((x-y)**2*(f1*g2+s_*f2*g1)**2/2), (x,0,1)), (y,0,1)) for s_ in (1,-1)}
ok("43 fermions farther apart by 4x12^2", near(sp.N(ex[-1]-ex[1]), 4*(16/(9*math.pi**2))**2))
ok("43 mean energy 3/5", integrate(x**4,(x,0,1))/integrate(x**2,(x,0,1)) == R(3,5))
# 44
rng = np.random.default_rng(1); H0 = np.diag([0.,1.,2.5,4.]); V0 = rng.normal(size=(4,4)); V0 = V0+V0.T; l = 1e-3
ex_ = np.linalg.eigvalsh(H0+l*V0)[1]; e2 = sum(V0[i,1]**2/(1-H0[i,i]) for i in (0,2,3))
ok("44 second order against exact", abs(ex_-(1+l*V0[1,1]+l*l*e2)) < 1e-7)
r_ = symbols("r_", positive=True); s2 = (2-r_)*exp(-r_/2)/(4*sqrt(2*pi)); p2 = r_*exp(-r_/2)/(4*sqrt(2*pi))
ok("44 Stark 3 e a0", simplify(abs(integrate(s2*p2*r_**3,(r_,0,oo))*2*pi*R(2,3)) - 3) == 0)
ok("44 middle bump", near(sp.N(2*integrate(sin(pi*x)**2,(x,R(45,100),R(55,100)))), .1+math.sin(.1*math.pi)/math.pi))
# 45
ok("45 area 2 pi t", near(quad(lambda d: np.sinc(d*3/2/np.pi)**2*9, -4000, 4000, 2000001), 2*math.pi*3, 1e-3))
# 46
psi = exp(-b*r**2); no = integrate(4*pi*r**2*psi**2,(r,0,oo))
ok("46 Gaussian hydrogen", simplify(integrate(2*pi*r**2*diff(psi,r)**2,(r,0,oo))/no - 3*b/2) == 0 and simplify(integrate(4*pi*r*psi**2,(r,0,oo))/no - 2*sqrt(2*b/pi)) == 0)
z = symbols("z", positive=True); r1, r2 = symbols("r1 r2", positive=True); rho = z**3/pi
inner = integrate(rho*exp(-2*z*r2)*4*pi*r2**2/r1,(r2,0,r1)) + integrate(rho*exp(-2*z*r2)*4*pi*r2,(r2,r1,oo))
ok("46 helium repulsion 5Z/8", simplify(integrate(sp.expand(rho*exp(-2*z*r1)*4*pi*r1**2*inner),(r1,0,oo)) - 5*z/8) == 0)
def levels(Vf, L=8, N=1600):
    xs = np.linspace(-L, L, N); h = xs[1]-xs[0]
    return np.linalg.eigvalsh(np.diag(1/h**2+Vf(xs)) - np.diag(np.full(N-1,.5/h**2),1) - np.diag(np.full(N-1,.5/h**2),-1))[:4]
q4 = levels(lambda x: x**4, 4.5, 1400)
ok("46/47 quartic levels 0.668, 4.697", near(q4[0], .668, 1e-3) and near(q4[2], 4.697, 1e-3))
# 47
ok("47 quartic loop area", near(2*math.sqrt(2)*quad(lambda th: np.sqrt(1+np.sin(th)**2)*np.cos(th)**2, -np.pi/2, np.pi/2), 4.94416, 1e-5))
# 48
mu = symbols("mu", positive=True)
ok("48 Yukawa integral", simplify(integrate(exp(-mu*r)*sin(q*r),(r,0,oo)) - q/(q**2+mu**2)) == 0)
de = symbols("delta", real=True)
ok("48 partial-wave amplitude", simplify(sp.expand((exp(2*I*de)-1)/(2*I) - exp(I*de)*sin(de), complex=True)) == 0)
ok("48 ball form factor zero at tan x = x", simplify(integrate(r*sin(q*r),(r,0,1))*q**2 - (sin(q)-q*cos(q))) == 0)
# 49
R3 = np.array([.3,-.2,.5]); P = [np.array(m_.tolist(), complex) for m_ in (X,Y,Z)]; rh = .5*(np.eye(2)+sum(c_*p_ for c_, p_ in zip(R3,P)))
ok("49 purity", near(np.trace(rh@rh).real, .5*(1+R3@R3)))
# 50
c4 = rng.normal(size=4)+1j*rng.normal(size=4); c4 /= np.linalg.norm(c4); Mx = c4.reshape(2,2); Cc = 2*abs(np.linalg.det(Mx))
ok("50 Schmidt weights from concurrence", np.allclose(np.linalg.eigvalsh(Mx@Mx.conj().T), [.5*(1-math.sqrt(1-Cc**2)), .5*(1+math.sqrt(1-Cc**2))]))
Ub = np.linalg.qr(rng.normal(size=(2,2))+1j*rng.normal(size=(2,2)))[0]
ok("50 no signalling", np.allclose((Mx@Ub.T)@(Mx@Ub.T).conj().T, Mx@Mx.conj().T))
# 51
sg = np.array([0,1,-1,0])/math.sqrt(2); ax_ = lambda t_: math.cos(t_)*P[2]+math.sin(t_)*P[0]
Ec = lambda a_, b_: -(sg@np.kron(ax_(a_),ax_(b_))@sg).real; tt = .6
ok("51 S(theta)", near(Ec(2*tt,tt)+Ec(2*tt,3*tt)+Ec(0,tt)-Ec(0,3*tt), 3*math.cos(tt)-math.cos(3*tt)))
A0, A1, B0, B1 = ax_(.3), ax_(1.4), ax_(.8), ax_(2.2); I2 = np.eye(2); kk = np.kron
Sop = kk(A0,B0+B1)+kk(A1,B0-B1); com = lambda p_, q_: p_@q_-q_@p_
ok("51 Tsirelson identity", np.allclose(Sop@Sop, 4*np.eye(4)-kk(com(A0,A1),com(B0,B1))))
C = .6; sv = np.array([math.sqrt(.9),0,0,math.sqrt(.1)]); be = math.atan(C)
Sc = lambda a_, b_: (sv@np.kron(ax_(a_),ax_(b_))@sv).real
ok("exam 11 Horodecki value reached", near(Sc(0,be)+Sc(0,-be)+Sc(math.pi/2,be)-Sc(math.pi/2,-be), 2*math.sqrt(1+C*C)))
gz = np.zeros(8); gz[0] = gz[7] = 1/math.sqrt(2); e3 = lambda *o_: (gz@kk(kk(P[o_[0]],P[o_[1]]),P[o_[2]])@gz).real
ok("51 GHZ", near(e3(0,1,1),-1) and near(e3(1,0,1),-1) and near(e3(1,1,0),-1) and near(e3(0,0,0),1))
# 52
ok("52 small-angle exponential", near(math.cos(.01)**2000, math.exp(-2000*.02**2/8), 1e-4))
# 53
ok("53 midpoint square", simplify(y**2+(x-y)**2 - 2*(y-x/2)**2 - x**2/2) == 0)
pp = symbols("p", real=True)
ok("53 short step (imaginary time)", simplify(integrate(exp(I*pp*x/hb-pp**2*t/(2*m*hb)),(pp,-oo,oo))/(2*pi*hb) - sqrt(m/(2*pi*hb*t))*exp(-m*x**2/(2*hb*t))) == 0)
ok("53 bent path action", simplify(2*(m*(x**2/4+a**2)/2/(T/2)) - m*x**2/(2*T) - 2*m*a**2/T) == 0)
ok("53 oscillator energy", simplify(-diff(sp.log(1/(2*sp.sinh(B*w/2))),B) - w/2/sp.tanh(B*w/2)) == 0)
# 54
sq = [[kr(X,one),kr(one,X),kr(X,X)],[kr(one,Y),kr(Y,one),kr(Y,Y)],[kr(X,Y),kr(Y,X),kr(Z,Z)]]
ok("54 Mermin-Peres square", all(q_[0]*q_[1]*q_[2] == eye(4) for q_ in sq) and [q_[0]*q_[1]*q_[2] for q_ in zip(*sq)] == [eye(4), eye(4), -eye(4)])
# exam
ok("exam 3 sudden change", simplify((integrate(exp(-x**2/2)*exp(-x**2),(x,-oo,oo))/sqrt(sqrt(pi)*sqrt(pi/2)))**2 - 2*sqrt(2)/3) == 0)
ok("exam 6 sin^4", simplify(2*integrate(sin(pi*x)**4,(x,0,1)) - R(3,4)) == 0)
print("\n%d failed" % bad); raise SystemExit(bad > 0)
