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
print("\n%d failed" % bad); raise SystemExit(bad > 0)
