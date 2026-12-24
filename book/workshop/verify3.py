"""Checks for the derivation steps of the Part Two workshops (Chapters 55 onwards).
Run: python3 book/workshop/verify3.py   (needs sympy and numpy)"""
import numpy as np, sympy as sp, math
from sympy import symbols, sqrt, exp, pi, oo, diff, simplify, expand, series, Rational as R, sin, cos, I, Matrix, eye, zeros, kronecker_product as kr
bad = 0
def ok(name, c):
    global bad; c = bool(c); bad += not c; print("ok  " if c else "FAIL", name)
def near(a, b, t=1e-6): return abs(complex(a) - complex(b)) < t*max(1, abs(b))
x, y, z, r, t, k, m, w, E, p, v, al, n, l, d, eps = symbols("x y z r t k m omega E p v alpha n l d epsilon", positive=True)
s1, s2, s3, one = Matrix([[0,1],[1,0]]), Matrix([[0,-I],[I,0]]), Matrix([[1,0],[0,-1]]), eye(2)

# 55
g = 1/sqrt(1-v**2)
ok("55 invariant mass", simplify((g*(E-v*p))**2 - (g*(p-v*E))**2 - E**2 + p**2) == 0)
ok("55 squeeze pays for a pair", simplify(sqrt((sqrt(8)*m)**2 + m**2) - 3*m) == 0)
def D(s, M=1.0):  # damped integral of exp(ips)/(2E)/2pi
    q = np.linspace(-400, 400, 1600001); return np.trapezoid(np.cos(q*s)*np.exp(-(q/90)**2)/(2*np.sqrt(q*q+M*M)), q)/(2*math.pi)
D1, D2 = D(4.0), D(6.0); rate = -math.log(D2/D1)/2
ok("55 leak is not zero and falls like exp(-ms), up to a power", D1 > 0 and 1.0 < rate < 1.15)
ok("55 position amplitude = 2i dD/dt", simplify(2*I*diff(exp(-I*E*t)/(2*E), t) - exp(-I*E*t)) == 0)
q0 = symbols("q0", positive=True)
ok("55 fair sum leaves 1/2E", simplify(1/diff(q0**2-p**2-m**2, q0).subs(q0, E) - 1/(2*E)) == 0)
# 56
a, b = symbols("a b", real=True); ph = a*exp(-I*m*t)+b*exp(I*m*t); pc = a*exp(I*m*t)+b*exp(-I*m*t)
ok("56 density of a mixture", simplify(expand(I*(pc*diff(ph,t)-ph*diff(pc,t))) - 2*m*(a**2-b**2)) == 0)
f = exp(-m*r)/r
ok("56 Yukawa solves the static equation", simplify(diff(r**2*diff(f,r),r)/r**2 - m**2*f) == 0)
f1, f2 = sp.Function("f1")(x,t), sp.Function("f2")(x,t); con = I*(f2*diff(f1,t)-f1*diff(f2,t)); cj = -I*(f2*diff(f1,x)-f1*diff(f2,x))
e = (diff(con,t)+diff(cj,x)).doit().subs({diff(f1,t,2): diff(f1,x,2)-m**2*f1, diff(f2,t,2): diff(f2,x,2)-m**2*f2})
ok("56 current is conserved", simplify(expand(e)) == 0)
dl = l+R(1,2)-sqrt((l+R(1,2))**2-al**2)
ok("56 smaller l", simplify((l-dl)*(l-dl+1) - l*(l+1) + al**2) == 0)
EN = lambda N_, L_: 1/sqrt(1+al**2/(N_-(L_+R(1,2))+sqrt((L_+R(1,2))**2-al**2))**2)
ok("56 hydrogen without spin", all(simplify(series(EN(N_, L_), al, 0, 6).removeO() - (1 - al**2/(2*N_**2) - al**4/(2*N_**3)*(1/(L_+R(1,2))-R(3,4)/N_))) == 0 for N_, L_ in [(1,0),(2,0),(2,1),(3,1),(3,2)]))
ok("56 too big by 8/3", (R(1,16)*(2-R(2,3)))/(R(1,16)*(1-R(1,2))) == R(8,3))
# 57
al3 = [kr(s1, s) for s in (s1,s2,s3)]; be = kr(s3, one); ok4 = al3+[be]
ok("57 four anticommuting matrices", all((ok4[i]*ok4[j]+ok4[j]*ok4[i]) == (2*eye(4) if i==j else zeros(4)) for i in range(4) for j in range(4)))
c0,c1,c2,c3 = symbols("c0:4"); M = c0*one+c1*s1+c2*s2+c3*s3
ok("57 no fourth 2x2 matrix", sp.solve(sum([list(M*s+s*M) for s in (s1,s2,s3)], []), [c0,c1,c2,c3], dict=True) == [{c0:0,c1:0,c2:0,c3:0}])
px,py,pz = symbols("p_x p_y p_z", real=True); H = al3[0]*px+al3[1]*py+al3[2]*pz+be*m
ok("57 square of H", (H*H).applyfunc(expand) == ((px**2+py**2+pz**2+m**2)*eye(4)).applyfunc(expand))
F = Matrix([sp.Function("g%d"%i)(x,y,z) for i in range(4)]); P = lambda i,u: -I*diff(u,(x,y,z)[i])
Hf = lambda u: al3[0]*P(0,u)+al3[1]*P(1,u)+al3[2]*P(2,u)+be*m*u; Lz = lambda u: x*P(1,u)-y*P(0,u); Sz = lambda u: kr(one,s3)*u/2
zero = lambda M: simplify(M.applyfunc(expand)) == zeros(4,1); W = al3[0]*P(1,F)-al3[1]*P(0,F)
ok("57 [H,Lz]", zero(Hf(Lz(F))-Lz(Hf(F))+I*W)); ok("57 [H,S]", zero(Hf(Sz(F))-Sz(Hf(F))-I*W))
A = [sp.Function("A%d"%i)(x,y,z) for i in range(3)]; q = symbols("q"); h = Matrix([sp.Function("h%d"%i)(x,y,z) for i in range(2)])
Pi = lambda i,u: P(i,u)-q*A[i]*u; sp_ = lambda u: s1*Pi(0,u)+s2*Pi(1,u)+s3*Pi(2,u)
Bf = [diff(A[2],y)-diff(A[1],z), diff(A[0],z)-diff(A[2],x), diff(A[1],x)-diff(A[0],y)]
res = sp_(sp_(h)) - sum((Pi(i,Pi(i,h)) for i in range(3)), zeros(2,1)) + q*(Bf[0]*s1+Bf[1]*s2+Bf[2]*s3)*h
ok("57 magnetic term, g = 2", simplify(res.applyfunc(lambda u: expand(u.doit()))) == zeros(2,1))
# 58
N = 24; K = np.zeros((N,N)); w0, kp = 0.7, 1.3
for i in range(N): K[i,i] = w0**2+2*kp; K[i,(i+1)%N] = K[i,(i-1)%N] = -kp
th = sorted(w0**2+4*kp*math.sin(math.pi*j/N)**2 for j in range(N)); ok("58 bead chain frequencies", np.allclose(np.linalg.eigvalsh(K), th))
fx = sp.Function("f")(x); fxs = sp.Function("f")
ok("58 second difference", near((math.sin(1.001)-2*math.sin(1)+math.sin(0.999))/1e-6, -math.sin(1), 1e-4))
from sympy.calculus.euler import euler_equations
u = sp.Function("u")(x,t); lam = symbols("lambda")
eq = euler_equations(diff(u,t)**2/2-diff(u,x)**2/2-m**2*u**2/2-lam*u**4/24, u, [x,t])[0].lhs
ok("58 field equation", simplify(eq + diff(u,t,2)-diff(u,x,2)+m**2*u+lam*u**3/6) == 0)
# 59
from sympy import Function
X, Y = Function("X")(t), Function("Y")(t); ep = symbols("epsilon_")
dL = diff(X*diff(Y,t)-Y*diff(X,t), t).subs({diff(X,t,2): -(1+ep)*X, diff(Y,t,2): -Y}); ok("59 squashed bowl", simplify(expand(dL) - ep*X*Y) == 0)
kk, mm, tt, AA = 3., 4., np.linspace(0, 2*math.pi/5, 2000, endpoint=False), 1.7
fi, fd, fs = AA*np.cos(-5*tt), AA*5*np.sin(-5*tt), -AA*kk*np.sin(-5*tt)
en, mo = (0.5*(fd**2+fs**2+16*fi**2)).mean(), (-fd*fs).mean(); ok("59 momentum over energy", near(mo/en, 0.6) and near(en, 0.5*25*AA**2))
# 60
L, M0, x0, y0 = 1.0, 0, 0.3, 0.3
wk = symbols("w_k", positive=True); ok("60 commutator roots", simplify(1/sqrt(2*wk*L)*sqrt(wk/(2*L)) - R(1,2)) == 0)
q = np.linspace(-600, 600, 2400001)
def comm(tt, xx, M=1.0): ww = np.sqrt(q*q+M*M); return -np.trapezoid(np.sin(ww*tt)*np.cos(q*xx)/ww*np.exp(-(q/150)**2), q)/(2*math.pi)
J0 = lambda z: np.trapezoid(np.cos(z*np.sin(np.linspace(0, math.pi, 4001))), np.linspace(0, math.pi, 4001))/math.pi
ok("60 zero outside the cone", abs(comm(4, 5)) < 1e-6 and abs(comm(4, 7)) < 1e-6)
ok("60 Bessel function inside", near(comm(4, 1), -0.5*J0(math.sqrt(15)), 1e-4) and near(comm(4, 3), -0.5*J0(math.sqrt(7)), 1e-4))
ok("60 vacuum energy density", simplify(sp.integrate(4*pi*k**2*k/2/(2*pi)**3, (k,0,w)) - w**4/(16*pi**2)) == 0)
ee, dd = 0.01, 1.3; nn = np.arange(1, 20000); S_ = 0.5*(nn*math.pi/dd*np.exp(-ee*nn*math.pi/dd)).sum(); ok("60 wall energy", near(S_-dd/(2*math.pi*ee**2), -math.pi/(24*dd), 1e-3))
# 61
from itertools import combinations_with_replacement, permutations
M_ = 9; an = np.diag(np.sqrt(np.arange(1, M_)), 1); ad = an.T; v0 = np.eye(M_)[0]
ok("61 ladder lengths", all(near(np.linalg.norm(np.linalg.matrix_power(ad, j) @ v0)**2, math.factorial(j)) for j in range(6)))
b_ = np.array([[0,1],[0,0]]); nb = b_.T @ b_
ok("61 fermion number squares to itself", (nb@nb == nb).all() and (b_@b_.T+b_.T@b_ == np.eye(2)).all())
xs = symbols("xs", positive=True); nn_ = symbols("nn"); ok("61 Planck from balance", simplify(sp.solve(nn_ - (nn_+1)*exp(-xs), nn_)[0] - 1/(exp(xs)-1)) == 0)
ok("61 boson states", len(list(combinations_with_replacement(range(5), 3))) == 35)
Tt, Rr = math.sqrt(2/3), math.sqrt(1/3); U = np.array([[Tt, Rr], [-Rr, Tt]]); ok("61 two photons", near(np.allclose(U@U.T, np.eye(2)) and (U[0,0]*U[1,1]+U[0,1]*U[1,0])**2, 1/9))
# 62
rng = np.random.default_rng(1); h_ = rng.normal(size=(5,5)) + 1j*rng.normal(size=(5,5)); h_ = h_+h_.conj().T; ew, ev = np.linalg.eigh(h_); Sm = ev@np.diag(np.exp(-1j*ew))@ev.conj().T; Tm = (Sm-np.eye(5))/1j
ok("62 optical theorem", np.allclose(2*np.diag(Tm).imag, (abs(Tm)**2).sum(0)))
hh = lambda q_: np.array([[0,q_],[q_,1]], complex); dt = 1/600; tg = (np.arange(600)+.5)*dt; Un = np.eye(2, dtype=complex)
Hs = [hh(math.cos(3*q_))*0.1 for q_ in tg]; first = sum(Hs)*dt; second = np.zeros((2,2), complex); cum = np.zeros((2,2), complex)
for H_ in Hs: second += H_@(cum+H_*dt/2)*dt; cum = cum+H_*dt; e_, w_ = np.linalg.eigh(H_); Un = w_@np.diag(np.exp(-1j*e_*dt))@w_.conj().T@Un
ok("62 later times to the left", np.abs(Un-(np.eye(2)-1j*first-second)).max() < 3e-4)
big = 40; aa = np.diag(np.sqrt(np.arange(1, big)), 1); e_, w_ = np.linalg.eigh(math.sqrt(.5)*(aa+aa.T)); amp = w_@np.diag(np.exp(-1j*e_))@w_.T; ok("62 Poisson", near(abs(amp[1,0])**2, .5*math.exp(-.5)))
# 63
def wick(ix, cov):
    if not ix: return 1
    return sum(cov[ix[0]][ix[j]]*wick(ix[1:j]+ix[j+1:], cov) for j in range(1, len(ix)))
ones = [[1]*10 for _ in range(10)]; ok("63 pairing counts", [wick(list(range(j)), ones) for j in (2,4,6,8,10)] == [1,3,15,105,945])
def classes(ix, ps, out):
    if not ix: out.append(ps); return out
    for j in range(1, len(ix)): classes(ix[1:j]+ix[j+1:], ps+[(ix[0], ix[j])], out)
    return out
cnt = [sum(1 for q_ in p_ if q_[0] < 4 <= q_[1]) for p_ in classes(list(range(8)), [], [])]; ok("63 sort the 105", [cnt.count(j) for j in (4,2,0)] == [24,72,9])
ph_ = an+ad; four = np.diag(np.sqrt(np.arange(1, 30)), 1); four = (four+four.T); ok("63 oscillator x^4", near(np.linalg.matrix_power(four/math.sqrt(2), 4)[0,0], .75))
g_ = 1e-2; Z_ = lambda g_: quad(lambda q_: np.exp(-q_**2/2-g_*q_**4/24)/math.sqrt(2*math.pi), -15, 15)
def quad(f, a, b, n=200001):
    q_ = np.linspace(a, b, n); y_ = f(q_); h1 = q_[1]-q_[0]; return h1/3*(y_[0]+y_[-1]+4*y_[1:-1:2].sum()+2*y_[2:-1:2].sum())
ok("63 one-point theory", abs((Z_(g_)-1+g_/8)/g_**2 - 35/384) < 3e-3)
ee_ = 0.02; pz_ = lambda t_: quad(lambda q_: (1j*np.exp(-1j*q_*t_)/(q_**2-1.44+1j*ee_)/(2*math.pi)), -3000, 3000, 2000001)
Ec = np.sqrt(1.44-1j*ee_); ok("63 propagator from the contour", near(pz_(2.), np.exp(-1j*Ec*2)/(2*Ec), 1e-3) and near(pz_(-2.), np.exp(-1j*Ec*2)/(2*Ec), 1e-3))
# 64
ok("64 power counting", all(4*((4*V_-E_)//2-V_+1)-2*((4*V_-E_)//2) == 4-E_ for V_ in range(1,6) for E_ in (0,2,4,6) if 4*V_ >= E_))
mm_, rr_, qq_ = 1.3, 0.8, np.linspace(0, 4000, 4000001); fv = qq_*np.sin(qq_*rr_)/(qq_**2+mm_**2)*np.exp(-(qq_/900)**2); ok("64 Yukawa from exchange", near(np.trapezoid(fv, qq_)/(2*math.pi**2*rr_), math.exp(-mm_*rr_)/(4*math.pi*rr_), 1e-3))
ok("64 two-vertex diagrams", R(1,48)+R(1,16)+R(1,128) == R(35,384))
# 65
M1, m1, m2 = symbols("M1 m1 m2", positive=True); E1 = (M1**2+m1**2-m2**2)/(2*M1); E2 = (M1**2+m2**2-m1**2)/(2*M1); ok("65 two-body energies", simplify(E1+E2-M1) == 0 and simplify(E1**2-m1**2-E2**2+m2**2) == 0)
pp_ = symbols("pp", positive=True); d_ = diff(sqrt(pp_**2+m1**2)+sqrt(pp_**2+m2**2), pp_); ee1, ee2 = sqrt(pp_**2+m1**2), sqrt(pp_**2+m2**2)
ok("65 phase space", simplify(pp_**2/((2*pi)**2*4*ee1*ee2)/d_ - pp_/(16*pi**2*(ee1+ee2))) == 0)
ms = [.5, 1.2, .3, 2.]; dot = lambda a_, b_: a_[0]*b_[0]-a_[1:]@b_[1:]; pin = 3.; p1 = np.array([math.hypot(pin, ms[0]),0,0,pin]); p2 = np.array([math.hypot(pin, ms[1]),0,0,-pin]); rs = p1[0]+p2[0]
e3 = (rs**2+ms[2]**2-ms[3]**2)/(2*rs); pf = math.sqrt(e3**2-ms[2]**2); p3 = np.array([e3, pf*math.sin(1), 0, pf*math.cos(1)]); p4 = p1+p2-p3; ok("65 s+t+u", near(dot(p1+p2,p1+p2)+dot(p1-p3,p1-p3)+dot(p1-p4,p1-p4), sum(q_*q_ for q_ in ms)))
# 66
dd_, ep_ = 1.0, 0.02; fn = lambda q_: np.exp(-ep_*q_)*(q_**2/ep_+2*q_/ep_**2+2/ep_**3)/(2*math.pi); nr = np.arange(0, 6000)*math.pi/dd_; f_ = fn(nr); ok("66 Casimir energy", near(f_.sum()-f_[0]/2 - (6/ep_**4)/(2*math.pi)*dd_/math.pi, -math.pi**2/720, 1e-2))
dv = symbols("dv", positive=True); ok("66 pressure and ball", simplify(-diff(-pi**2/(720*dv**3), dv) + pi**2/(240*dv**4)) == 0)
# 67
G0 = kr(s3, one); G5 = [G0] + [G0*q_ for q_ in al3]; mt = [1,-1,-1,-1]
sl = lambda P_: sum((mt[i]*P_[i]*G5[i] for i in range(4)), zeros(4)); cth = symbols("cth", real=True); sth = symbols("sth", real=True)
pa, pb, pc_, pd = [1,0,0,1], [1,0,0,-1], [1,sth,0,cth], [1,-sth,0,-cth]
T1 = [[(sl(pb)*G5[i]*sl(pa)*G5[j]).trace() for j in range(4)] for i in range(4)]; T2 = [[(sl(pc_)*G5[i]*sl(pd)*G5[j]).trace() for j in range(4)] for i in range(4)]
tot = expand(sum(mt[i]*mt[j]*T1[i][j]*T2[i][j] for i in range(4) for j in range(4))/4/16); ok("67 trace gives e^4(1+cos^2)", simplify(tot.subs(sth**2, 1-cth**2) - (1+cth**2)) == 0)
thx = symbols("thx", real=True); ok("67 current product", simplify(Matrix([1,I,0]).dot(Matrix([cos(thx),-I,-sin(thx)])) - 1 - cos(thx)) == 0)
ok("67 solid angle", simplify(sp.integrate((1+cos(thx)**2)*sin(thx)*2*pi, (thx,0,pi)) - 16*pi/3) == 0)
psi, A1, A2 = sp.Function("psi")(x,y), sp.Function("A1")(x,y), sp.Function("A2")(x,y); ec = symbols("e_c"); Dx = lambda u_: diff(u_,x)+I*ec*A1*u_; Dy = lambda u_: diff(u_,y)+I*ec*A2*u_
ok("67 commutator of D", simplify(expand(Dx(Dy(psi))-Dy(Dx(psi)) - I*ec*(diff(A2,x)-diff(A1,y))*psi)) == 0)
# 68
eps_ = 1.7; Ei, th_ = eps_, 0.9; Eo = Ei/(1+eps_*(1-math.cos(th_))); pe = np.array([Ei-Eo*math.cos(th_), -Eo*math.sin(th_)]); ok("68 Compton energy", near(1+Ei-Eo, math.sqrt(1+pe@pe)))
KN = lambda e_, c_: (lambda P_: .5*P_**2*(P_+1/P_-1+c_**2))(1/(1+e_*(1-c_))); tot_ = lambda e_: quad(lambda c_: KN(e_, c_), -1, 1, 20001)*2*math.pi*0.079408
ok("68 totals", near(tot_(1e-9), .6652, 1e-3) and near(tot_(1000/510.999), .2112, 1e-3) and near(tot_(1e4/510.999), .0510, 1e-2))
ok("68 backward at high energy", near(KN(1e5, -1)*4*1e5, 1, 1e-3)); ff, fg = symbols("ff fg", real=True); ok("68 identical electrons", expand(R(3,4)*(ff-fg)**2+R(1,4)*(ff+fg)**2 - ff**2-fg**2+ff*fg) == 0)
# 69
kk_, LL = symbols("kk_ LL", positive=True); F69 = (sp.log(kk_**2+m**2)+m**2/(kk_**2+m**2))/2; ok("69 loop integral", simplify(diff(F69, kk_) - kk_**3/(kk_**2+m**2)**2) == 0)
ok("69 large cutoff", sp.limit(F69.subs(kk_, LL)-F69.subs(kk_, 0)-sp.log(LL/m), LL, oo) == -R(1,2)); Af, Bf_ = symbols("Af Bf_", positive=True)
ok("69 Feynman trick", simplify(diff(-1/((Af-Bf_)*(Bf_+x*(Af-Bf_))), x) - 1/(Bf_+x*(Af-Bf_))**2) == 0 and simplify((1/Bf_-1/Af)/(Af-Bf_)-1/(Af*Bf_)) == 0)
# 71
KK = symbols("KK", positive=True); ok("71 decimation, two forms", simplify(((sp.cosh(2*KK)-1)/(sp.cosh(2*KK)+1) - sp.tanh(KK)**2).rewrite(exp)) == 0)
ring = lambda K_, N_, r_: (lambda T_: (np.trace(np.diag([1,-1])@np.linalg.matrix_power(T_, r_)@np.diag([1,-1])@np.linalg.matrix_power(T_, N_-r_))/np.trace(np.linalg.matrix_power(T_, N_))))(np.array([[math.exp(K_), math.exp(-K_)],[math.exp(-K_), math.exp(K_)]]))
ok("71 chain correlation", near(ring(.6, 200, 5), math.tanh(.6)**5)); ks = .3; 
from scipy.optimize import brentq
ks = brentq(lambda q_: .5*math.log(math.cosh(4*q_))-q_, .1, 1); ok("71 tipping point and exponent", near(ks, .30469, 1e-4) and near(math.log(2)/math.log(2*math.tanh(4*ks)), 1.338, 1e-3))
# 72
zz = symbols("zz", positive=True); ok("72 Schwinger integral", sp.integrate(simplify((1-zz)*2*zz*(1-zz)/(1-zz)**2), (zz,0,1)) == 1)
# 73
GM = [np.zeros((3,3), complex) for _ in range(8)]
for a_, (i_, j_) in zip((0,3,5), ((0,1),(0,2),(1,2))): GM[a_][i_,j_] = GM[a_][j_,i_] = .5; GM[a_+1][i_,j_] = -.5j; GM[a_+1][j_,i_] = .5j
Tg = [GM[0],GM[1],np.diag([.5,-.5,0]).astype(complex),GM[3],GM[4],GM[5],GM[6],np.diag([1,1,-2])/math.sqrt(12)+0j]
cm = lambda A_, B_: A_@B_-B_@A_; fs_ = np.array([[[(-2j*np.trace(cm(Tg[i],Tg[j])@Tg[l_])).real for l_ in range(8)] for j in range(8)] for i in range(8)])
ok("73 algebra closes", all(np.allclose(cm(Tg[i],Tg[j]), 1j*sum(fs_[i,j,l_]*Tg[l_] for l_ in range(8))) for i in range(8) for j in range(8)))
ok("73 Casimirs 4/3 and 3", np.allclose(sum(q_@q_ for q_ in Tg), 4/3*np.eye(3)) and np.allclose(np.einsum('acd,bcd->ab', fs_, fs_), 3*np.eye(8)))
ex = lambda H_: (lambda e_: e_[1]@np.diag(np.exp(1j*e_[0]))@e_[1].conj().T)(np.linalg.eigh(H_)); Ua, Va = ex(.01*Tg[0]), ex(.01*Tg[4]); ok("73 four small moves", np.abs(Ua.conj().T@Va.conj().T@Ua@Va - (np.eye(3)-1e-4*cm(Tg[0],Tg[4]))).max() < 2e-6)
def pairs_(A_, B_): e_ = np.linalg.eigvalsh(sum(np.kron(p_, q_) for p_, q_ in zip(A_, B_))); return sorted((round(v_, 4), int((abs(e_-v_) < 1e-6).sum())) for v_ in set(np.round(e_, 7)))
bar = [-q_.conj() for q_ in Tg]; ok("73/78 quark-antiquark", pairs_(Tg, bar) == [(-1.3333,1),(.1667,8)]); ok("73/78 two quarks", pairs_(Tg, Tg) == [(-.6667,3),(.3333,6)])
adj = [-1j*fs_[i] for i in range(8)]; T3s = [np.kron(np.kron(q_,np.eye(3)),np.eye(3))+np.kron(np.kron(np.eye(3),q_),np.eye(3))+np.kron(np.eye(9),q_) for q_ in Tg]; e_ = np.round(np.linalg.eigvalsh(sum(q_@q_ for q_ in T3s)), 6); ok("73 27 = 10+8+8+1", [int((e_ == q_).sum()) for q_ in (6,3,0)] == [10,16,1])
# 74, 75
lk = rng.normal(size=4); al_ = rng.normal(size=4); ok("74 loop is unchanged", near((lk+np.roll(al_,-1)-al_).sum(), lk.sum()))
Ax = lambda x_, y_: ex(.3*math.sin(x_+2*y_)*Tg[0]*2+.2*x_*Tg[4]+.1*y_*Tg[7]); A0x, A0y = .4*Tg[1]+.3*Tg[5], .2*Tg[3]-.5*Tg[2]; h1 = 1e-4; gg = 1.7
D_ = lambda fn_, i_: (fn_(.3+(i_==0)*h1, .5+(i_==1)*h1)-fn_(.3-(i_==0)*h1, .5-(i_==1)*h1))/(2*h1)
Ap = lambda i_: (lambda x_, y_: Ax(x_,y_)@[A0x,A0y][i_]@Ax(x_,y_).conj().T - 1j/gg*((Ax(x_+(i_==0)*h1,y_+(i_==1)*h1)-Ax(x_-(i_==0)*h1,y_-(i_==1)*h1))/(2*h1))@Ax(x_,y_).conj().T)
Fp = D_(Ap(1),0)-D_(Ap(0),1)-1j*gg*cm(Ap(0)(.3,.5),Ap(1)(.3,.5)); F0 = -1j*gg*cm(A0x,A0y); ok("75 field strength only gets turned", np.abs(Fp-Ax(.3,.5)@F0@Ax(.3,.5).conj().T).max() < 1e-5)
ok("75 roots have length 1", all(near(np.linalg.norm([(cm(Tg[l_],E_)[i_,j_]/E_[i_,j_]).real for l_ in (2,7)]), 1) for i_, j_ in ((0,1),(0,2),(1,2)) for E_ in [np.eye(3)[:,[i_]]@np.eye(3)[[j_],:]]))
# 76
sg, pp1, mu, lm, hh_ = symbols("sg pp1 mu lm hh_", positive=True); V_ = -mu**2*(sg**2+pp1**2)/2+lm*(sg**2+pp1**2)**2/4; at = {sg: mu/sqrt(lm), pp1: 0}
ok("76 masses in the hat", simplify(diff(V_,sg,2).subs(at)-2*mu**2) == 0 and simplify(diff(V_,pp1,2).subs(at)) == 0 and simplify(V_.subs(at)+mu**4/(4*lm)) == 0)
ok("76 tilt", simplify((diff(V_,pp1,2)-(diff(V_,sg))/sg).subs(pp1,0)) == 0 and near(1.04668**3-1.04668, .1, 1e-3))
# 77
gw, gb, vv, W1, W2, W3, B0 = symbols("gw gb vv W1 W2 W3 B0", real=True); act = (gw*(W1*s1+W2*s2+W3*s3)+gb*B0*one)/2*Matrix([0, vv/sqrt(2)])
ok("77 W, Z and photon", simplify(expand((act.H*act)[0] - vv**2/8*(gw**2*(W1**2+W2**2)+(gw*W3-gb*B0)**2))) == 0)
# 78
eps3 = np.array([[[ (i-j)*(j-l_)*(l_-i)/2 for l_ in range(3)] for j in range(3)] for i in range(3)]); Us = ex(sum(q_*T_ for q_, T_ in zip(rng.normal(size=8), Tg))); ok("78 colour singlet", np.allclose(np.einsum('abc,ia,jb,kc->ijk', eps3, Us, Us, Us), eps3) and near((eps3**2).sum(), 6))
# 79
from fractions import Fraction as Fr
ok("79 b0 from spins", 3*(4-Fr(1,3)) == 11 and Fr(11,3)*3 == 11 and Fr(4,3)*Fr(1,2) == 1-Fr(1,3))
al79 = lambda Q_: 1/(1/.118+23/3/(2*math.pi)*math.log(Q_/91.19)); ok("79 beta function and Lambda", near(1000*(al79(1000.1)-al79(999.9))/.2, -23/3/(2*math.pi)*al79(1000)**2, 1e-5) and near(1000*math.exp(-6*math.pi/(23*al79(1000))), 91.19*math.exp(-6*math.pi/(23*.118)), 1e-9))
uu = np.linspace(0, math.pi/2, 20001); tz = lambda y_: float(((y_[1:]+y_[:-1])/2).sum()*(uu[1]-uu[0])); ok("79 spinning string", near(2*tz(np.ones_like(uu)), math.pi, 1e-6) and near(2*tz(np.sin(uu)**2), math.pi/2, 1e-6))
# 80
Sp = [np.array(m_)/2 for m_ in ([[0,1],[1,0]], [[0,-1j],[1j,0]], [[1,0],[0,-1]])]; on = lambda m_, i_: np.kron(np.kron(*( [m_ if j==i_ else np.eye(2) for j in range(2)])), m_ if i_==2 else np.eye(2))
S1 = [[on(m_, i_) for m_ in Sp] for i_ in range(3)]; dot = lambda i_, j_: sum(S1[i_][q_]@S1[j_][q_] for q_ in range(3)); Jz = sum(S1[i_][2] for i_ in range(3))
up_, dn_ = np.array([1,0.]), np.array([0,1.]); t1 = np.kron(up_,up_); t0 = (np.kron(up_,dn_)+np.kron(dn_,up_))/math.sqrt(2); pr = math.sqrt(2/3)*np.kron(t1,dn_)-math.sqrt(1/3)*np.kron(t0,up_)
J2 = sum(sum(S1[i_][q_] for i_ in range(3))@sum(S1[i_][q_] for i_ in range(3)) for q_ in range(3)); ok("80 proton state has spin 1/2", np.allclose(J2@pr, .75*pr) and np.allclose(Jz@pr, .5*pr))
avs = [2*(pr@S1[i_][2]@pr).real for i_ in range(3)]; ok("80 moments 4/3 and -1/3", near(avs[0]+avs[1], 4/3) and near(avs[2], -1/3)); ok("80 pair sums", near((pr@(dot(0,1)+dot(0,2)+dot(1,2))@pr).real, -.75) and near((pr@dot(0,1)@pr).real, .25) and near((pr@(dot(0,2)+dot(1,2))@pr).real, -1))
# 81
gz = lambda T_, Q_, S_: T_-Q_*S_; th = .5; g_, gp_ = .65, .65*math.tan(th); ok("81 photon and Z couplings", all(near(g_*T_*math.sin(th)+gp_*(Q_-T_)*math.cos(th), g_*math.sin(th)*Q_) and near(g_*T_*math.cos(th)-gp_*(Q_-T_)*math.sin(th), g_/math.cos(th)*gz(T_,Q_,math.sin(th)**2)) for T_, Q_ in ((.5,0),(-.5,-1),(0,-1),(.5,2/3),(0,-1/3))))
# pi -> l nu from the trace: |M|^2 ~ m^2 (mpi^2-m^2), phase space ~ (1-m^2/mpi^2)
Pp, m_l = 139.57, 105.66; pl = (Pp**2-m_l**2)/(2*Pp); El = Pp-pl; ok("81 pion decay factor", near(2*(Pp*El)*(Pp*pl)-Pp**2*(El*pl+pl*pl), m_l**2*(Pp**2-m_l**2)/2, 1e-3))
# 82
def anom(N, a, l): return (N*a+l, 2*N*a-N*(a+Fr(1,2))-N*(a-Fr(1,2))+2*l-(l-Fr(1,2)), 2*a-(a+Fr(1,2))-(a-Fr(1,2)), 2*N*a**3-N*(a+Fr(1,2))**3-N*(a-Fr(1,2))**3+2*l**3-(l-Fr(1,2))**3)
ok("82 anomalies", all(anom(N, Fr(1,2*N), Fr(-1,2)) == (0,0,0,0) for N in (1,3,5,7)) and anom(3, Fr(1,5), Fr(-1,2))[3] != 0); ok("82 parameters", 3*18-(45-4) == 13)
# 83, 84
Vc = lambda t12, t13, t23, d_: (lambda c1,s1_,c3,s3_,c2,s2_: np.array([[c1*c3, s1_*c3, s3_*np.exp(-1j*d_)],[-s1_*c2-c1*s2_*s3_*np.exp(1j*d_), c1*c2-s1_*s2_*s3_*np.exp(1j*d_), s2_*c3],[s1_*s2_-c1*c2*s3_*np.exp(1j*d_), -c1*s2_-s1_*c2*s3_*np.exp(1j*d_), c2*c3]]))(math.cos(t12),math.sin(t12),math.cos(t13),math.sin(t13),math.cos(t23),math.sin(t23))
V3 = Vc(math.asin(.22501), math.asin(.003732), math.asin(.04183), 1.147); sd = [V3[i,0]*V3[i,2].conj() for i in range(3)]; Jj = (V3[0,1]*V3[1,2]*V3[0,2].conj()*V3[1,1].conj()).imag; rb = -sd[0]/sd[1]
ok("83 unitarity triangle", abs(sum(sd)) < 1e-15 and near(abs((sd[0]*sd[1].conj()).imag), abs(Jj), 1e-12) and near(rb.real, .159, .003) and near(rb.imag, .352, .004) and near(abs(Jj)*1e5, 3.12, .03)); ok("83 largest J", near(1/(6*math.sqrt(3)), .0962, 1e-4))
Hk = np.array([[0,5.29/2],[5.29/2,0]])*1-0j; Gk = np.array([[1,1],[1,1]])/2/.0895+np.array([[1,-1],[-1,1]])/2/51.16; He = -Hk-.5j*Gk
def prop(t_): w2, V2 = np.linalg.eig(He); return V2@np.diag(np.exp(-1j*w2*t_))@np.linalg.inv(V2)
ok("84 kaon oscillation", near(abs(prop(.2)[1,0])**2, .25*(math.exp(-.2/.0895)+math.exp(-.2/51.16)-2*math.exp(-.1*(1/.0895+1/51.16))*math.cos(5.29*.2)), 1e-9))
ok("84 two paths", near(abs(1+.3*np.exp(1j*(.5-.9)))**2-abs(1+.3*np.exp(1j*(.5+.9)))**2, 1.2*math.sin(.5)*math.sin(.9)))
# 85
Hm = lambda E_, V_: (lambda U_: U_@np.diag([0,7.5e-5])@U_.T/(2*E_)+np.diag([V_,0]))(np.array([[math.sqrt(.691),math.sqrt(.309)],[-math.sqrt(.309),math.sqrt(.691)]]))
def pvac(L_, E_): w2, V2 = np.linalg.eigh(Hm(E_, 0)); return abs((V2@np.diag(np.exp(-1j*w2*L_/1.973269804e-7))@V2.T)[0,0])**2
ok("85 oscillation from the Hamiltonian", near(pvac(52.5e3, 4e6), 1-4*.309*.691*math.sin(1.26693*7.5e-5*52.5/.004)**2, 1e-4)); ok("85 factor 1.267", near(1e3/(4*1.973269804e-7*1e9), 1.267, 1e-4))
hv = lambda E_: np.linalg.eigh(Hm(E_, 7.632e-12))[1][:,1]; ok("85 heavy state in the core", hv(1e8)[0]**2 > .999 and near(hv(1.8769e6)[0]**2, .5, 1e-3))
# 86
cr = lambda f_, n_: np.linalg.matrix_power(np.array([[1,1],[0,1.]])@np.array([[1,0],[1/f_,1]])@np.array([[1,1],[0,1.]])@np.array([[1,0],[-1/f_,1]]), n_)
ok("86 lens row stable for d < 2f", np.abs(cr(.51,400)).max() < 1e2 and np.abs(cr(.49,400)).max() > 1e6 and near(np.trace(cr(1.3,1)), 2-1/1.69)); xx, ff, dd = symbols("xx ff dd"); ok("86 two lenses", simplify(-xx/ff+xx*(1-dd/ff)/ff+xx*dd/ff**2) == 0 and simplify(xx/ff-xx*(1+dd/ff)/ff+xx*dd/ff**2) == 0)
qe, e0, cc_ = 1.602176634e-19, 8.8541878128e-12, 299792458.; ok("86 88.5 keV", near(qe/(3*e0)*(1/.51099895e-3)**4/1e3, 88.46, .02))
ov = np.linspace(-12, 12, 4801); gs = np.exp(-ov**2/2)/math.sqrt(2*math.pi); ok("86 overlap area", near((gs*gs).sum()*(ov[1]-ov[0]), 1/math.sqrt(4*math.pi), 1e-9))
# 87, 88
Rr = 100/(.299792458*3.8); ok("87 sagitta", near((Rr-math.sqrt(Rr*Rr-.55**2))*1e3, 1.7231, 1e-3)); ok("87 largest transverse mass", near(max(math.sqrt(2*(40.2*math.sin(t_))**2*2) for t_ in np.linspace(0,math.pi,2001)), 80.4, 1e-4))
ps3 = .5*math.erfc(3/math.sqrt(2)); mx = np.random.default_rng(3).normal(size=(40000,100)).max(1); ok("88 look elsewhere by simulation", near((mx > 3).mean(), 1-(1-ps3)**100, .008)); po = np.random.default_rng(4).poisson(2, 4000000); ok("88 Poisson scatter", near(po.std(), math.sqrt(2), .003))
pk = lambda n_, l_: math.exp(-l_)*l_**n_/math.factorial(n_); ok("88 likelihood ratio", near(2*math.log(pk(10,10)/pk(10,2)), 2*(10*math.log(5)-8), 1e-12))
# 89, 90
k1 = 70*np.array([1,1,0,0.]); th = math.radians(150); k2 = 60*np.array([1,math.cos(th),math.sin(th),0]); K_ = k1+k2; ok("89 photon pair mass", near(math.sqrt(K_[0]**2-(K_[1:]**2).sum()), 125.2, .01)); E_h = math.hypot(125.2,100)/2; ok("89 Higgs in flight", near(2*E_h*math.cos(math.radians(102.8/2)), 100, .1))
Yh = Fr(3,5); dirY = 3*(6*Fr(1,36)+3*Fr(4,9)+3*Fr(1,9)+2*Fr(1,4)+1); ok("90 slopes of the Standard Model", Yh*(Fr(2,3)*dirY+Fr(1,3)*2*Fr(1,4)) == Fr(41,10) and -Fr(22,3)+Fr(2,3)*Fr(1,2)*12+Fr(1,6) == -Fr(19,6) and -11+Fr(2,3)*6 == -7)
ok("90 slopes with supersymmetry", Yh*(dirY+2*2*Fr(1,4)) == Fr(33,5) and -6+Fr(1,2)*12+Fr(1,2)*2 == 1 and -9+Fr(1,2)*12 == -3)
# 91, 92
import sympy as sy8
aa = np.linspace(0, 1, 400001)[1:]-1/800000; ok("91 age of the universe", near((1/np.sqrt(.315/aa+.685*aa**2)).sum()/400000, 2/(3*math.sqrt(.685))*math.asinh(math.sqrt(.685/.315)), 1e-5))
m1_, m2_ = 100., 122.; vcm = m1_/(m1_+m2_); ok("91 recoil", near(.5*m2_*(2*vcm)**2, 2*(m1_*m2_/(m1_+m2_))**2/m2_))
rr_, L2 = symbols("rr_ L2", positive=True); Vg = (1-2/rr_)*(1+L2/rr_**2); ok("92 last orbit", simplify(diff(Vg,rr_).subs(L2,12).subs(rr_,6)) == 0 and simplify(diff(Vg,rr_,2).subs(L2,12).subs(rr_,6)) == 0 and simplify(Vg.subs({L2:12,rr_:6})) == sy8.Rational(8,9) and simplify(diff(Vg,rr_)*rr_**4/2-(rr_**2-L2*rr_+3*L2)) == 0)
rh = symbols("rh", positive=True); eps_ = symbols("eps_", positive=True); ok("92 near the horizon", simplify((sy8.series(1-1/(1+eps_), eps_, 0, 2).removeO()) - eps_) == 0 and near((lambda r_: math.sqrt(1-2/r_)/(math.sqrt(r_*(r_-2))+2*math.log((math.sqrt(r_)+math.sqrt(r_-2))/math.sqrt(2))))(2+1e-7), 1/4, 1e-5))
ok("92 black-body evaporation", near((lambda G_,h_,c_,M_: M_*c_**2/3/((math.pi**2/60)*(h_*c_**3/(8*math.pi*G_*M_))**4/(h_**3*c_**2)*4*math.pi*(2*G_*M_/c_**2)**2) / (5120*math.pi*G_**2*M_**3/(h_*c_**4)))(1.3,.7,2.1,3.), 1, 1e-9))
print("\n%d failed" % bad); raise SystemExit(bad > 0)
