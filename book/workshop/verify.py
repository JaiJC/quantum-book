"""Checks the derivations in the workshops with computer algebra. Needs sympy. Run: python3 book/workshop/verify.py"""
from sympy import *
x, a, L, r = symbols('x a L r', positive=True); k, q, V0, E, s = symbols('k q V0 E s', positive=True); I_ = I
n = symbols('n', integer=True, positive=True); u = symbols('u', real=True)
def ok(name, c): print(("ok   " if c else "FAIL ") + name); assert c, name
z = lambda e: simplify(e) == 0
# 26
ok("26 norm", z(integrate(2/L*sin(pi*x/L)**2, (x, 0, L)) - 1))
ok("26 <x2>", z(integrate(2*u**2*sin(pi*u)**2, (u, 0, 1)) - (Rational(1, 3) - 1/(2*pi**2))))
ok("26 parts", z(integrate(u**2*cos(2*pi*u), (u, 0, 1)) - 1/(2*pi**2)) and z(integrate(u*sin(2*pi*u), (u, 0, 1)) + 1/(2*pi)))
ok("26 <x2> n=2", z(integrate(2*u**2*sin(2*pi*u)**2, (u, 0, 1)) - (Rational(1, 3) - 1/(8*pi**2))))
B = symbols('B', real=True); psi = exp(I*k*x) + B*exp(-I*k*x)
ok("26 current", z(im(expand(conjugate(psi)*diff(psi, x), complex=True)).rewrite(cos) - k*(1 - B**2)))
# 29
f, X, Y, Z = Function('f'), *symbols('X Y Z'); F = f(X, Y, Z); p = lambda g, v: -I*diff(g, v)
xp = lambda g: X*p(g, X) - p(X*g, X); ok("29 [x,p]", z(xp(F) - I*F))
ok("29 [x,p3]", z(X*p(p(p(F, X), X), X) - p(p(p(X*F, X), X), X) - 3*I*p(p(F, X), X)))
Lx = lambda g: Y*p(g, Z) - Z*p(g, Y); Ly = lambda g: Z*p(g, X) - X*p(g, Z); Lz = lambda g: X*p(g, Y) - Y*p(g, X)
ok("29 [Lx,Ly]", z(expand(Lx(Ly(F)) - Ly(Lx(F)) - I*Lz(F))))
# BCH on 3x3 nilpotent matrices, where [A,B] is central
A_, B_ = Matrix([[0, 1, 0], [0, 0, 0], [0, 0, 0]]), Matrix([[0, 0, 0], [0, 0, 1], [0, 0, 0]]); c = A_*B_ - B_*A_
ok("29 BCH", A_.exp()*B_.exp() == (A_ + B_ + c/2).exp())
# 31
ok("31 overlap", z(integrate(u*sin(pi*u)*sin(2*pi*u), (u, 0, 1)) + 8/(9*pi**2)))
ok("31 V from psi", z(diff(exp(-u**2/2), u, 2)/exp(-u**2/2) - (u**2 - 1)))
# 33
c = integrate(sqrt(2)*sin(pi*u)*2**0*sin(pi*u/2), (u, 0, 1)); ok("33 sudden doubling", z(c**2 - 32/(9*pi**2)))
# 34: solve the four matching conditions directly and compare with the exact formula
kp = symbols('kappa', positive=True); R, C, D, T = symbols('R C D T')
sol = solve([1 + R - C - D, I*k*(1 - R) - kp*(C - D), C*exp(kp*L) + D*exp(-kp*L) - T, kp*(C*exp(kp*L) - D*exp(-kp*L)) - I*k*T], [R, C, D, T], dict=True)[0]
for kk, kq, ll in [(1.3, .7, 1.1), (.4, 2.1, .6), (2, 2, 1.5)]:
    v = {k: kk, kp: kq, L: ll}; t = abs(N(sol[T].subs(v)))**2; ex = 1/(1 + (kk*kk + kq*kq)**2*N(sinh(kq*ll))**2/(4*kk*kk*kq*kq))
    ok("34 exact T", abs(t - ex) < 1e-12)
    ok("34 flow conserved", abs(t + abs(N(sol[R].subs(v)))**2 - 1) < 1e-12)
# 36
ph = lambda j: hermite(j, u)*exp(-u**2/2)/sqrt(2**j*factorial(j)*sqrt(pi)); up = lambda g: (u*g - diff(g, u))/sqrt(2); dn = lambda g: (u*g + diff(g, u))/sqrt(2)
for j in range(4): ok(f"36 ladder {j}", z(up(ph(j)) - sqrt(j + 1)*ph(j + 1)) and z(dn(ph(j)) - (sqrt(j)*ph(j - 1) if j else 0)))
ok("36 <X2> n=2", z(integrate(u**2*ph(2)**2, (u, -oo, oo)) - Rational(5, 2)))
# 38
w = Function('w'); l = symbols('l', integer=True, nonnegative=True); U = r**(l + 1)*exp(-kp*r)*w(r)
lhs = simplify((diff(U, r, 2) - (kp**2 - 2/r + l*(l + 1)/r**2)*U)/(r**l*exp(-kp*r)))
ok("38 equation for w", z(expand(lhs - (r*diff(w(r), r, 2) + 2*(l + 1 - kp*r)*diff(w(r), r) + 2*(1 - kp*(l + 1))*w(r)))))
for nn in range(1, 5):
    for ll in range(nn):
        K, cs = Rational(1, nn), [Integer(1)]
        for j in range(nn): cs.append(cs[-1]*2*(K*(j + ll + 1) - 1)/((j + 1)*(j + 2*ll + 2)))
        W = r**(ll + 1)*exp(-K*r)*sum(ci*r**i for i, ci in enumerate(cs))
        ok(f"38 recipe n={nn} l={ll}", cs[-1] == 0 and z(diff(W, r, 2) - (K**2 - 2/r + ll*(ll + 1)/r**2)*W))
ok("38 1s", z(integrate(4*r**2*exp(-2*r), (r, 0, oo)) - 1) and z(integrate(4*r**2*exp(-2*r), (r, 0, 1)) - (1 - 5*exp(-2))) and z(integrate(4*r*exp(-2*r), (r, 0, oo)) - 1))
