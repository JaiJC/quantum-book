"""Independent checks for the long problems of chapters 39-48. Needs numpy, scipy, sympy."""
import numpy as np, sympy as sp
from numpy import pi, sqrt, exp, sin, cos, tan
from scipy.linalg import expm, eigh_tridiagonal
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq, minimize_scalar, minimize
from scipy.special import zeta, ai_zeros
h=6.62607015e-34; hb=h/2/pi; e=1.602176634e-19; me=9.1093837e-31; mn=1.67492750e-27; c=299792458.; kB=1.380649e-23
eps0=8.8541878e-12; G=6.6743e-11; a0=5.29177211e-11; Ry=13.605693; al=1/137.035999; muB=5.7883818e-5; mp=1.67262192e-27
bad=0
def ck(name,got,want,tol):
    global bad; ok=bool(np.all(abs(np.asarray(got)-np.asarray(want))<=tol)); bad+=not ok
    print('ok  ' if ok else 'FAIL',name,np.round(got,8) if np.ndim(got)==1 else '' if np.ndim(got) else f'{got:.7g}', want if np.ndim(want)<2 else '')
def J(j):
    m=np.arange(j,-j-1,-1); p=np.diag(sqrt(j*(j+1)-m[1:]*(m[1:]+1)),1).astype(complex)
    return (p+p.conj().T)/2,(p-p.conj().T)/2j,np.diag(m).astype(complex)
# 39
x,y,z=J(1); ck('spin 1 Jx',x,np.array([[0,1,0],[1,0,1],[0,1,0]])/sqrt(2),1e-12)
w,v=np.linalg.eigh(x); ck('from m=1 to Jx',abs(v[0])**2,[.25,.5,.25],1e-12)
b=pi/3; U=expm(-1j*b*y); ck('spin 1 turned 60',abs(U[:,0])**2,[.5625,.375,.0625],1e-12); ck('d00',U[1,1].real,cos(b),1e-12)
ck('closed form',U,np.eye(3)-1j*sin(b)*y-(1-cos(b))*y@y,1e-12)
N=12; a=np.diag(sqrt(np.arange(1,N)),1); I=np.eye(N); A=np.kron(a,I); B=np.kron(I,a); Jp=A.T@B; Jm=Jp.T; Jz=(A.T@A-B.T@B)/2
n=np.array([(i,k) for i in range(N) for k in range(N)]); low=np.where(n.sum(1)<=6)[0]
ck('Schwinger comm',((Jp@Jm-Jm@Jp)-2*Jz)[np.ix_(low,low)],0,1e-10)
J2=(Jp@Jm+Jm@Jp)/2+Jz@Jz; q=n.sum(1)/2; ck('Schwinger J2',(J2-np.diag(q*(q+1)))[np.ix_(low,low)],0,1e-10)
ck('cone j=100',np.degrees(np.arccos(sqrt(100/101))),5.711,.001); ck('cone 1 degree',1/tan(np.radians(1))**2,3282.1,.1)
# 40
ck('ten magnets',cos(pi/40)**20,.940,.0005)
sx,sy,sz=[2*s for s in J(.5)]
P=expm(-1j*pi/4*sx)
for ph in (0,.7,2.): 
    Z=expm(-1j*ph/2*sz); ck('Ramsey',abs((P@Z@P)[1,0])**2,cos(ph/2)**2,1e-12)
    R=expm(-1j*pi/2*sx); st=Z@R@Z@P[:,0]; ck('echo',st,(R@P)[:,0],1e-12)
ck('Ramsey noise Hz',1/(2*pi*.5*1e3),3.183e-4,1e-6); ck('relative',1/(2*pi*.5*1e3)/9192631770,3.46e-14,1e-16)
ck('dephasing ms',1e3*sqrt(2)/(2*pi*10),22.5,.05)
th=pi/3; w0=1.; om=.002; T=2*pi/om
f=lambda t,s:-.5j*w0*((cos(th)*sz+sin(th)*(cos(om*t)*sx+sin(om*t)*sy))@s)
s0=np.array([cos(th/2),sin(th/2)],complex); r=solve_ivp(f,(0,T),s0,method='DOP853',rtol=1e-10,atol=1e-12).y[:,-1]
ck('Berry numeric',np.angle(np.vdot(s0,r)*exp(.5j*w0*T)),-pi/2,.006)
# 41
def cg(j1,j2):
    a=J(j1);b=J(j2);I1=np.eye(len(a[0]));I2=np.eye(len(b[0])); return [np.kron(p,I2)+np.kron(I1,q) for p,q in zip(a,b)]
t=cg(1,.5); J2=sum(k@k for k in t); w,v=np.linalg.eigh(J2+.01*t[2]); i=np.argmin(abs(w-(3.75+.005))); ck('CG 1x1/2',abs(v[:,i])**2,[0,1/3,2/3,0,0,0],1e-9)
t=cg(1,1); J2=sum(k@k for k in t); w,v=np.linalg.eigh(J2+.01*t[2])
for E,want in ((6,2/3),(2,0),(0,1/3)): ck('CG 1x1',abs(v[4,np.argmin(abs(w-E))])**2,want,1e-9)
# pion-nucleon: basis (pi+,pi0,pi-)x(p,n); keep only 3/2
t=cg(1,.5); J2=sum(k@k for k in t).real; P32=(J2-.75*np.eye(6))/3
# order: pi+p, pi+n, pi0p, pi0n, pi-p, pi-n
ck('9:2:1',[9*P32[0,0]**2,9*P32[3,4]**2,9*P32[4,4]**2],[9,2,1],1e-9)
A_=5.874326e-6; Bf=.001; bs=[np.kron(p,np.eye(2)) for p in J(.5)]; bi=[np.kron(np.eye(2),p) for p in J(.5)]
H=lambda B:A_*sum(p@q for p,q in zip(bs,bi))+2*muB*B*bs[2]
w=np.linalg.eigvalsh(H(Bf)); X=muB*Bf; ck('Breit-Rabi',w,sorted([A_/4+X,A_/4-X,-A_/4+sqrt(A_**2/4+X*X),-A_/4-sqrt(A_**2/4+X*X)]),1e-15)
ck('field half',A_/2/muB,.0507,.0001); ck('clock shift kHz',(2*sqrt(A_**2/4+X*X)-A_)*e/h/1e3,275.8,.2); ck('muB/h MHz/mT',muB*1e-3*e/h/1e6,13.996,.001)
t=[np.kron(p,np.eye(2)) for p in J(1)]; s=[np.kron(np.eye(3),p) for p in J(.5)]; j=[p+q for p,q in zip(t,s)]; J2=sum(k@k for k in j)
w,v=np.linalg.eigh(J2+.01*j[2]); 
for E,g in ((3.755,4/3),(.755,2/3)):
    u=v[:,np.argmin(abs(w-E))]; ck('Lande',(u.conj()@(t[2]+2*s[2])@u).real/.5,g,1e-9)
ck('D1 outer meV',4/3*muB*1e3,.0772,.0001)
# 42
ck('area per state nm2',h/e/10*1e18,413.6,.1); ck('Hall',h/e**2/2,12906.4,.1)
n_=4000; L=60.; X=np.linspace(-L/2,L/2,n_); d=X[1]-X[0]; f=.05; k=1.3
lv=lambda k:eigh_tridiagonal(1/d**2+.5*(X-k)**2-f*X,-.5/d**2*np.ones(n_-1),select='i',select_range=(0,0))[0][0]
ck('crossed fields',lv(k),.5-f*k-f*f/2,1e-4)
R=1e-7; ck('ring current nA',hb**2/(2*me*R*R*h/e)*1e9,.1476,.0002); ck('ring unit ueV',hb**2/(2*me*R*R)/e*1e6,3.81,.005)
ck('anomaly MHz',e*5/(2*pi*me)*.00115965218/1e6,162.3,.05); ck('cyclotron GHz',e*5/(2*pi*me)/1e9,139.96,.01)
# 43
fn=lambda p,q:quad(lambda x:4*sin(p*pi*x)**2*sin(q*pi*x)**2,0,1)[0]; ck('contact',[fn(1,2),fn(1,1)],[1,1.5],1e-9)
Ms=1.98841e30; Ne=Ms/2/(1.6605391e-27); K=.6*hb**2/(2*me)*(3*pi**2/(4*pi/3))**(2/3)*Ne**(5/3); g=.6*G*Ms**2
Rw=2*K/g; ck('white dwarf km',Rw/1e3,7247,3); pf=hb*(3*pi**2*Ne/(4*pi/3*Rw**3))**(1/3)/(me*c); print('    p_F/mc',pf)
Rn=minimize_scalar(lambda r:K/r**2-g/r,bounds=(1e6,3e7),method='bounded',options=dict(xatol=1)).x; ck('dwarf min',Rn/Rw,1,1e-3)
Kr=.75*hb*c*(9*pi/4)**(1/3); mu=1.6605391e-27; Mc=(Kr/(.6*G))**1.5/(2*mu)**2; print('    limit mass (uniform)',Mc/Ms)
ck('HOM',[.55**2+.45**2,(.55-.45)**2,2*.55*.45/(.55**2+.45**2)],[.505,.01,.9802],1e-4)
ck('trap Tc nK',h*100/kB*(4e4/zeta(3))**(1/3)*1e9,154.4,.2)
ck('bose integral',quad(lambda x:x*x/np.expm1(x),0,60)[0],2*zeta(3),1e-8)
# 44
r,t_=sp.symbols('r t',positive=True); R20=(1-r/2)*sp.exp(-r/2)/sp.sqrt(2); R21=r*sp.exp(-r/2)/sp.sqrt(24)
ck('2s z 2p0',float(sp.integrate(R20*R21*r**3,(r,0,sp.oo))/sp.sqrt(3)),-3,1e-12)
ck('field kV/cm',45.283e-6/(3*a0)/1e5,2.852,.003)
mc2=510998.95
for n_q,l in ((2,1),(3,1),(3,2)):
    E=-Ry/n_q**2
    for j_ in (l-.5,l+.5):
        rel=-(E*E/(2*mc2))*(4*n_q/(l+.5)-3); so=E*E/mc2*n_q*(j_*(j_+1)-l*(l+1)-.75)/(l*(l+.5)*(l+1)); ck('fine sum',rel+so,E*E/(2*mc2)*(3-4*n_q/(j_+.5)),1e-12)
E=Ry/4; ck('n=2 ueV',[E*E/2/mc2*1e6*(3-8),E*E/2/mc2*1e6*(3-4)],[-56.60,-11.32],.01)
for n_q,l in ((1,0),(2,0),(2,1)):
    u=r**(l+1)*sp.exp(-r/n_q)*sp.assoc_laguerre(n_q-l-1,2*l+1,2*r/n_q); N0=sp.integrate(sp.expand(u*u),(r,0,sp.oo))
    ck('<1/r2>',float(sp.integrate(sp.expand(u*u/r**2),(r,0,sp.oo))/N0),1/(n_q**3*(l+.5)),1e-12)
u=r**2*sp.exp(-r/2); ck('<1/r3>',float(sp.integrate(u*u/r**3,(r,0,sp.oo))/sp.integrate(u*u,(r,0,sp.oo))),1/24,1e-12)
ck('vdW',[.5*(sqrt(1.2)+sqrt(.8))-1,-.04/8],[-.005064,-.005],1e-6)
M=np.arange(-20,21); V0=.1; Hr=np.diag(M**2.)+V0/2*(np.eye(41,k=2)+np.eye(41,k=-2)); w=np.linalg.eigvalsh(Hr)
ck('ring split 1',w[2]-w[1],V0,1e-4); ck('ring split 2',w[4]-w[3],V0**2/8,2e-6); ck('ring shifts',[w[3]-4,w[4]-4],[-V0**2/48,5*V0**2/48],2e-6)
# 45
def osc(F0,tau,N=30):
    a=np.diag(sqrt(np.arange(1,N)),1); H0=np.diag(np.arange(N)+.5); Xo=(a+a.T)/sqrt(2)
    y0=np.zeros(N,complex); y0[0]=1; s=solve_ivp(lambda t,y:-1j*(H0@y-F0*exp(-t*t/tau**2)*(Xo@y)),(-8*tau,8*tau),y0,rtol=1e-9,atol=1e-11).y[:,-1]; return abs(s)**2
F0=.2; tau=sqrt(2); lam=F0**2/2*pi*tau**2*exp(-tau**2/2); ck('pulsed spring',osc(F0,tau)[:2],[exp(-lam),lam*exp(-lam)],1e-6); ck('.1 case',.1*exp(-.1),.0905,.0001)
d=sp.integrate(2*sp.exp(-r)*R21*r**3,(r,0,sp.oo))/sp.sqrt(3); ck('1s z 2p',float(d),2**7.5/3**5,1e-12)
w_=.75*Ry*e/hb; Gm=w_**3*(e*float(d)*a0)**2/(3*pi*eps0*hb*c**3); ck('2p lifetime ns',1e9/Gm,1.596,.003)
ck('LZ first order',1e12*4*pi**2/2e13,1.974,.001); ck('LZ follow',1-exp(-1.9739),.861,.0005)
al_=1.;V=.5; T=300.; Hl=lambda t:np.array([[al_*t/2,V],[V,-al_*t/2]]); s=solve_ivp(lambda t,y:-1j*(Hl(t)@y),(-T,T),[1+0j,0],method='DOP853',rtol=1e-8,atol=1e-10).y[:,-1]
ck('LZ exact',abs(s[0])**2,exp(-2*pi*V*V/al_),.004)
ck('photons 500 nm 5800 K',1/np.expm1(h*c/(5e-7*kB*5800)),.00705,.00003)
# 46
ck('ball exp',minimize_scalar(lambda b:b*b/2+1.5/b,bounds=(.5,3),method='bounded').fun,1.9656,.0001)
ck('ball gauss',minimize_scalar(lambda q:1.5*q+2/sqrt(2*pi*q),bounds=(.1,2),method='bounded').fun,1.8611,.0001)
ex=-ai_zeros(1)[0][0]/2**(1/3); ck('ball exact',ex,1.8558,.0001); gg=9.80665; ck('neutron peV',(mn*gg*gg*hb*hb)**(1/3)*ex/e*1e12,1.407,.002); 
hw=hb*hb/(2*me)/e*1e18; Ab=.02; ck('shallow meV',-Ab**2/(4*hw)*1e3,-2.62,.01)
kap=brentq(lambda E:(lambda k,K:k*tan(k*.5)-K)(sqrt((.02-E)/hw),sqrt(E/hw)),1e-6,.0199); print('    exact shallow well meV',kap*1e3)
def q4(w,N=60):
    a=np.diag(sqrt(np.arange(1,N)),1); X_=(a+a.T)/sqrt(2*w); P_=(a-a.T)*sqrt(w/2)/1j; return (P_@P_).real/2+np.linalg.matrix_power(X_,4)
W=6**(1/3); Hq=q4(W); ck('quartic E00',Hq[0,0],.68142,1e-5); ck('no 0-2 coupling',Hq[0,2],0,1e-12)
M2=Hq[np.ix_([0,4],[0,4])]; print('    H00,H04,H44',M2[0,0],M2[0,1],M2[1,1]); ck('quartic mixed',np.linalg.eigvalsh(M2)[0],.67061,.00002); ck('quartic exact',np.linalg.eigvalsh(Hq)[0],.66799,1e-5)
ck('yukawa zeta=1',.5-4/2.2**2,-.32645,1e-5)
def yuk(mu,rmax=60.,n=30000):
    rr=np.linspace(0,rmax,n+2)[1:-1]; dd=rr[1]-rr[0]; return eigh_tridiagonal(1/dd**2-exp(-mu*rr)/rr,-.5/dd**2*np.ones(n-1),select='i',select_range=(0,0))[0][0]
ck('yukawa exact .2',yuk(.2),-.3268,.0001); ck('yukawa free at 1.25',float(yuk(1.25)>0),1,0); ck('yukawa bound at 1.1',float(yuk(1.1,120)<0),1,0)
# 47
ck('quartic ratio',(20.5/10.5)**(4/3),2.4405,.001)
def half(Z,Q,A,R=9.0):
    m=4.0015*A/(4.0015+A)*931.494; b=2*Z*1.43996/Q; x=R/b; th=2*sqrt(2*m*Q)/197.32698*b*(np.arccos(sqrt(x))-sqrt(x*(1-x)))
    num=2*quad(lambda r:sqrt(max(2*m*Q*(b/r-1),0))/197.32698,R,b,limit=200)[0]; assert abs(num/th-1)<1e-5
    v=sqrt(2*Q/m)*c; return b,th,np.log10(np.log(2)*2*R*1e-15/v*exp(th))
for nm,a_ in (('Po212',(82,8.954,208)),('Th232',(88,4.082,228))): print('   ',nm,half(*a_))
print('    measured log10',np.log10(2.94e-7),np.log10(1.405e10*3.15576e7))
def dw(V,E0,lo,hi,n=6000,L=6.):
    X=np.linspace(-L,L,n); d=X[1]-X[0]; return eigh_tridiagonal(1/d**2+V(X),-.5/d**2*np.ones(n-1),select='i',select_range=(0,3))[0]
D=1.5; Vd=lambda x:D*(x*x-4)**2/4
E4=dw(Vd,0,0,0); Em=(E4[2]+E4[3])/2; roots=[brentq(lambda x:Vd(x)-Em,0,2),brentq(lambda x:Vd(x)-Em,2,5)]
p_=lambda x:sqrt(abs(2*(Em-Vd(x)))); th=quad(p_,-roots[0],roots[0])[0]; Tm=2*quad(lambda u:(roots[1]-roots[0])*sin(2*u)/p_(roots[0]+(roots[1]-roots[0])*sin(u)**2),1e-9,pi/2-1e-9)[0]
print('    double well split n=1 exact',E4[3]-E4[2],'WKB',2/Tm*exp(-th)); 
ck('ammonia theta',-np.log(pi*23.786/(950*29.979)),5.943,.003)
ck('no Langer eV',Ry/(.5+sqrt(2))**2,3.713,.001); ck('sodium defect',3-sqrt(Ry/5.1391),1.373,.001)
A2,B2,C2=.25,1.,2.25; r1,r2=[(B2+s*sqrt(B2*B2-A2*C2))/A2 for s in(-1,1)]
ck('radial integral',quad(lambda r:sqrt(max(-A2+2*B2/r-C2/r**2,0)),r1,r2,limit=200)[0],pi*(B2/sqrt(A2)-sqrt(C2)),1e-5)
# 48
d0,d1=np.radians(60),np.radians(20); f_=lambda c_:exp(1j*d0)*sin(d0)+3*exp(1j*d1)*sin(d1)*c_
ck('front/back',abs(f_(1))**2/abs(f_(-1))**2,(abs(f_(1))/abs(f_(-1)))**2,1e-9); print('    f(0)2,f(pi)2',abs(f_(1))**2,abs(f_(-1))**2,'ratio',abs(f_(1))**2/abs(f_(-1))**2)
ck('optical',f_(1).imag,sin(d0)**2+3*sin(d1)**2,1e-12); ck('total',quad(lambda c_:2*pi*abs(f_(c_))**2,-1,1)[0],4*pi*(sin(d0)**2+3*sin(d1)**2),1e-9)
K=sqrt(33.73/41.471); aw=2.1; at=aw*(1-tan(K*aw)/(K*aw)); ck('triplet length',at,5.41,.03)
kk=1e-4; Ki=sqrt(K*K+kk*kk); dl=np.arctan(kk/Ki*tan(Ki*aw))-kk*aw; ck('length from phase',-dl/kk,at,1e-4)
ck('np barns',(.75*4*pi*5.42**2+.25*4*pi*23.7**2)/100,20.4,.1)
ck('H form factor',quad(lambda r:4*r*r*exp(-2*r)*sin(1.3*r)/(1.3*r),0,60)[0],1/(1+1.3**2/4)**2,1e-9)
ck('proton slope',sqrt(6*(1-sqrt(.9766))/.1),.840,.001)
ck('Delta time',6.582119569e-22/117,5.63e-24,.01e-24); kd=227/197.327; ck('Delta peak mb',8*pi/kd**2*10,190,.5)
print(bad,'failed')
