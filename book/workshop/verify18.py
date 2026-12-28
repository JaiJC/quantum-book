"""Independent checks of the derivations added to cover missing syllabus topics
(chapters 29, 31, 33, 36, 37, 40-43, 46, 48, 60-63, 144, 145, 161)."""
import numpy as np, itertools, math
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq, minimize_scalar
from scipy.linalg import expm, eigh_tridiagonal
from scipy.special import zeta
h,hb,e,me,kB=6.62607015e-34,1.054571817e-34,1.602176634e-19,9.1093837e-31,1.380649e-23
bad=0;cnt=0
def ck(n,a,b,t=1e-3):
    global bad,cnt; cnt+=1
    ok=np.all(np.abs(np.asarray(a)*1.-np.asarray(b)*1.)<=t*max(1,np.max(np.abs(b)))); bad+=(not ok)
    print('ok  ' if ok else 'FAIL',n,a if np.size(a)<4 else '',b if np.size(b)<4 else '')
# 29 parity and shifts, on a grid
x=np.linspace(-10,10,2001);d=x[1]-x[0]
w,v=eigh_tridiagonal(1/d**2+x**4/4,-.5/d**2*np.ones(len(x)-1),select='i',select_range=(0,5))
ck('29 levels alternate in parity',[v[:,i]@v[::-1,i] for i in range(6)],[1,-1,1,-1,1,-1],1e-6)
ck('29 x links opposite parity only',[abs(v[:,0]@(x*v[:,2])),abs(v[:,1]@(x*v[:,3]))],[0,0],1e-8)
# 31 steady force: momentum cloud moves rigidly (split-step), delta well
N=4096;X=np.linspace(-200,200,N,endpoint=False);dx=X[1]-X[0];p=2*np.pi*np.fft.fftfreq(N,dx)
psi=np.exp(-X**2/8+0j)*(1+.4*X);F=.7;T=3.;n=3000;dt=T/n;f0=np.abs(np.fft.fft(psi))**2
for _ in range(n): psi=np.exp(1j*F*X*dt/2)*np.fft.ifft(np.exp(-1j*p**2/2*dt)*np.fft.fft(np.exp(1j*F*X*dt/2)*psi))
f1=np.abs(np.fft.fft(psi))**2;o=np.argsort(p)
ck('31 momentum cloud shifted by Ft',np.interp(p[o]-F*T,p[o],f0[o]),f1[o],2e-3)
ck('31 delta well',brentq(lambda E:1.3/(2*np.pi)*quad(lambda q:1/(q*q/2+E),-np.inf,np.inf)[0]-1,.1,5),1.3**2/2)
# 33 Kronig-Penney against a plane-wave matrix, and against a finite ring of spikes
P=3.;M=400;G=2*np.pi*np.arange(-M,M+1)
for K in (0.,1.,2.5):
    E=np.linalg.eigvalsh(np.diag((K+G)**2/2)+P*np.ones((2*M+1,)*2))[0]
    k=brentq(lambda k:np.cos(k)+P*np.sin(k)/k-np.cos(K),1e-6,np.pi); ck(f'33 band energy K={K}',E,k*k/2,3e-3)
ck('33 bottom rule',2*brentq(lambda y:y*np.tan(y)-1.5,.1,1.5),brentq(lambda k:np.cos(k)+3*np.sin(k)/k-1,.1,3),1e-9)
ck('33 effective mass',(hb**2/me/e*1e18)/(2*.5*.16),.476,2e-3)
# 36 coherent states
n=90;a=np.diag(np.sqrt(np.arange(1,n)),1);ad=a.T
def coh(z): return np.exp(-abs(z)**2/2)*np.array([z**k/math.sqrt(math.factorial(k)) for k in range(n)],complex)
z=1.5*np.exp(.4j);s=coh(z);q=(a+ad)/np.sqrt(2);pp=1j*(ad-a)/np.sqrt(2)
ck('36 a|z>=z|z>',a@s,z*s,1e-9);st=np.exp(-1j*np.arange(n)*.8)*s;ck('36 turns',st,coh(z*np.exp(-.8j)),1e-9)
av=lambda O,s:(s.conj()@O@s).real
ck('36 place',av(q,st),np.sqrt(2)*1.5*np.cos(.8-.4),1e-9);ck('36 widths',[av(q@q,st)-av(q,st)**2,av(pp@pp,st)-av(pp,st)**2],[.5,.5],1e-9)
ck('36 overlap',abs(coh(z).conj()@coh(-.3+.2j))**2,np.exp(-abs(z+.3-.2j)**2),1e-9)
ck('36 five widths',(5*np.sqrt(.5)/np.sqrt(2))**2,6.25,1e-9)
# 37 Morse: numerical levels, both perturbation terms
D=20.;al=1/np.sqrt(2*D);r=np.linspace(-6,40,46001);dr=r[1]-r[0]
w=eigh_tridiagonal(1/dr**2+D*(1-np.exp(-al*r))**2,-.5/dr**2*np.ones(len(r)-1),select='i',select_range=(0,5))[0]
ck('37 Morse levels',w,[(k+.5)-(k+.5)**2/(4*D) for k in range(6)],1e-5)
big=np.zeros((60,60));A=np.diag(np.sqrt(np.arange(1,60)),1);Q=(A+A.T)/np.sqrt(2);Q3=Q@Q@Q;Q4=Q3@Q
for k in range(4):
    ck(f'37 quartic n={k}',7/12*D*al**4*Q4[k,k],(14*k*k+14*k+7)/(64*D),1e-9)
    ck(f'37 cubic n={k}',sum((D*al**3*Q3[j,k])**2/(k-j) for j in range(40) if j!=k),-(30*k*k+30*k+11)/(64*D),1e-9)
# 40 Kramers: random time-reversal symmetric spin Hamiltonians
sx=np.array([[0,1],[1,0]],complex);sy=np.array([[0,-1j],[1j,0]]);sz=np.diag([1,-1]).astype(complex);I=np.eye(2);rg=np.random.default_rng(1)
def site(o,i,n):
    r=np.eye(1)
    for j in range(n): r=np.kron(r,o if j==i else I)
    return r
def Hn(n): return sum(rg.normal()*site(a,i,n)@site(b,j,n) for i in range(n) for j in range(i) for a in(sx,sy,sz) for b in(sx,sy,sz))
w=np.linalg.eigvalsh(Hn(3));ck('40 three spins: all double',w[::2],w[1::2],1e-9)
w=np.linalg.eigvalsh(Hn(4));ck('40 four spins: single levels exist',float(np.min(np.diff(w))>1e-6),1)
t=np.kron(np.kron(1j*sy,1j*sy),1j*sy);ck('40 Theta^2=-1 for three',t@t.conj(),-np.eye(8),1e-12)
# 41 Wigner-Eckart in the p shell with spin: (L+2S) along J, matrix elements of position between l=1 and l=0
def J(j):
    m=np.arange(j,-j-1,-1);P=np.diag(np.sqrt(j*(j+1)-m[1:]*(m[1:]+1)),1);return (P+P.T)/2,(P-P.T)/2j,np.diag(m)
for l,s_ in ((1,.5),(2,.5),(2,2),(1,1)):
    L=[np.kron(o,np.eye(int(2*s_+1))) for o in J(l)];Sp=[np.kron(np.eye(2*l+1),o) for o in J(s_)];JJ=[a+b for a,b in zip(L,Sp)];J2=sum(o@o for o in JJ)
    w,v=np.linalg.eigh(J2)
    for j in np.arange(abs(l-s_),l+s_+1):
        if j==0: continue
        V=v[:,abs(w-j*(j+1))<1e-8];g=1+(j*(j+1)+s_*(s_+1)-l*(l+1))/(2*j*(j+1))
        ck(f'41 Lande l={l} s={s_} j={j}',max(np.abs(V.conj().T@(L[i]+2*Sp[i]-g*JJ[i])@V).max() for i in range(3)),0,1e-9)
Jx,Jy,Jz=J(.5);ck('41 no quadrupole for 1/2',np.abs(3*Jz@Jz-.75*np.eye(2)).max(),0,1e-12);ck('41 quadrupole for 1',np.abs(3*J(1)[2]@J(1)[2]-2*np.eye(3)).max()>.5,True)
# 42 SSH and Laughlin
def ssh(v_,w_,n=40):
    t=[v_ if i%2==0 else w_ for i in range(2*n-1)];return np.linalg.eigh(np.diag(t,1)+np.diag(t,-1))
for v_,w_ in((.5,1.),(1.,.5)):
    E,U=ssh(v_,w_);z0=np.sum(abs(E)<1e-6);ck(f'42 end states v={v_} w={w_}',z0,2 if w_>v_ else 0)
    K=np.linspace(0,2*np.pi,4001);hh=v_+w_*np.exp(1j*K);ck('42 turns',np.sum(np.angle(hh[1:]/hh[:-1]))/2/np.pi,1. if w_>v_ else 0.,1e-9)
    ck('42 gap',2*abs(hh).min(),2*abs(v_-w_),1e-6)
E,U=ssh(.5,1.);z=U[:,abs(E)<1e-6];rho=(z**2).sum(1);ck('42 first place',rho[0],.75,1e-6);ck('42 third B',3e15*h/e,12.41,1e-3)
# 43 terms of p2, d6, BEC
def terms(l,n):
    orb=[(m,s) for m in range(-l,l+1) for s in(.5,-.5)];c={}
    for z in itertools.combinations(orb,n): q=(sum(a for a,_ in z),sum(b for _,b in z));c[q]=c.get(q,0)+1
    out=[]
    while any(c.values()):
        S=max(b for (a,b),k in c.items() if k);L=max(a for (a,b),k in c.items() if k and b==S);out.append((S,L))
        for a in range(-L,L+1):
            for i in range(int(2*S+1)): c[(a,S-i)]-=1
    return out
ck('43 p2 terms',sorted(terms(1,2)),[(0,0),(0,2),(1,1)]);ck('43 d6 ground term',terms(2,6)[0],(2,2));ck('43 d2 count',sum((2*S+1)*(2*L+1) for S,L in terms(2,2)),45)
ck('43 integral',quad(lambda x:np.sqrt(x)/np.expm1(x),0,60)[0],np.sqrt(np.pi)/2*zeta(1.5),1e-6);ck('43 zeta',zeta(1.5),2.612,1e-3)
ck('43 helium',2*np.pi*hb**2/6.6465e-27*(2.18e28/zeta(1.5))**(2/3)/kB,3.13,2e-3)
# 43 exchange: K for helium 1s2s (Z=2, hydrogen-like) by the radial integral; spin form; mean field
Ra=lambda r:2*2**1.5*np.exp(-2*r);Rb=lambda r:2**1.5/np.sqrt(2)*(1-r)*np.exp(-r)
K=2*quad(lambda r:Ra(r)*Rb(r)*r*quad(lambda s:Ra(s)*Rb(s)*s*s,0,r)[0],0,40,limit=200)[0]
ck('43 exchange integral positive, 16Z/729 hartree',K,32/729,1e-6)
SS=sum(np.kron(a_,a_)/4 for a_ in(sx,sy,sz));ck('43 S1.S2',np.linalg.eigvalsh(SS),[-.75,.25,.25,.25],1e-12)
ck('43 mean field',brentq(lambda m:m-np.tanh(2*m),.5,1),.957,1e-3)
# 46 Hellmann-Feynman, radial integrals for hydrogen
from scipy.special import genlaguerre
def R(n,l):
    f=lambda r:np.exp(-r/n)*(2*r/n)**l*genlaguerre(n-l-1,2*l+1)(2*r/n);c=quad(lambda r:(f(r)*r)**2,0,200,limit=400)[0];return lambda r:f(r)/np.sqrt(c)
for n_,l in((1,0),(2,1),(3,0),(3,2)):
    f=R(n_,l);ck(f'46 1/r {n_}{l}',quad(lambda r:f(r)**2*r,0,200,limit=400)[0],1/n_**2,1e-6);ck(f'46 1/r2 {n_}{l}',quad(lambda r:f(r)**2,0,200,limit=400)[0],1/(n_**3*(l+.5)),1e-6)
ck('46 wall force',2*h**2/(8*me*1e-18)/1e-9*1e12,120.5,2e-3)
# 48 spike by a narrow box: share passing
def share(beta,wd=1e-4):
    V=beta/wd;k=1.;sol=np.eye(2,dtype=complex);q=np.sqrt(complex(k*k-2*V*k));c,s=np.cos(q*wd),np.sin(q*wd)
    M=np.array([[c,s/q],[-q*s,c]]);A=np.array([[1,1],[1j*k,-1j*k]]);tm=np.linalg.inv(A)@M@A;return 1/abs(tm[1,1])**2
ck('48 spike',[share(.5),share(2.)],[1/1.25,1/5],1e-3);ck('48 four terms',abs(1-.5j+(.5j)**2-(.5j)**3)**2,.703,1e-3)
f=lambda r:np.exp(1.3j*r)/r;r0=.9;d_=1e-3;ck('48 ripple',abs((((r0+d_)*f(r0+d_)-2*r0*f(r0)+(r0-d_)*f(r0-d_))/d_**2)/r0+1.69*f(r0)),0,1e-4)
# 60 chain, Debye
n=60;m=np.zeros((n,n))
for i in range(n): m[i,i]=2;m[i,(i+1)%n]-=1;m[i,(i-1)%n]-=1
ck('60 chain',np.sqrt(np.abs(np.linalg.eigvalsh(m))),np.sort(2*np.abs(np.sin(np.pi*np.arange(n)/n))),1e-6)
def CD(t): return 9*t**3*quad(lambda x:x**4*np.exp(x)/np.expm1(x)**2,1e-9,min(1/t,200))[0]
ck('60 T^3',CD(10/343),12*np.pi**4/5*(10/343)**3,1e-3);ck('60 T^3 rel',CD(10/343)/(12*np.pi**4/5*(10/343)**3),1,3e-3);ck('60 high T',CD(50.),3.,1e-3);ck('60 copper',8.314463*CD(10/343)*1e3,48.2,3e-3)
# 61 Cooper pair and gap by discrete levels
gg=.3;xi=(np.arange(200000)+.5)/200000
Dp=brentq(lambda D:gg*np.mean(1/(2*xi+D))-1,1e-5,1);ck('61 pair',Dp,2*np.exp(-2/gg),2e-3);ck('61 pair rel',Dp/(2*np.exp(-2/gg)),1,3e-3)
Dg=brentq(lambda D:gg*np.mean(1/np.sqrt(xi**2+D*D))-1,1e-4,1);ck('61 gap rel',Dg/(2*np.exp(-1/gg)),1,3e-3)
f=lambda y:quad(lambda x:np.tanh(x*y/2)/x,1e-12,1,limit=400)[0]-1/gg
Tc=1/brentq(f,1,1e4);ck('61 2Delta/kTc',2*Dg/Tc,3.53,4e-3)
nl=400;xg=(np.arange(nl)+.5)/nl;w=np.linalg.eigvalsh(np.diag(2*xg)-.6*np.ones((nl,nl))/nl)[0];ck('61 pair by matrix',-w,2/(np.exp(2/.6)-1),5e-3)
# 62 reduction formula for a driven oscillator: change of a = i * integral e^{iwt} j
w0=1.3;j=lambda t:.8*np.exp(-(t-10)**2);sol=solve_ivp(lambda t,y:[y[1],-w0**2*y[0]+j(t)],(0,20),[.3,.2],rtol=1e-10,atol=1e-12)
aa=lambda t,y:1j*(np.exp(1j*w0*t)*y[1]-y[0]*1j*w0*np.exp(1j*w0*t))
ck('62 change of a',aa(20,sol.y[:,-1])-aa(0,sol.y[:,0]),1j*quad(lambda t:np.cos(w0*t)*j(t),0,20)[0]-quad(lambda t:np.sin(w0*t)*j(t),0,20)[0],1e-7)
# 63 Grassmann algebra as matrices: product of 1 - tb M t, Berezin integral by coefficient
def gmul(a,b):
    o={}
    for s,c in a.items():
        for u,d_ in b.items():
            if set(s)&set(u): continue
            l=list(s+u);sg=1
            for i in range(len(l)):
                for k in range(len(l)-1-i):
                    if l[k]>l[k+1]: l[k],l[k+1]=l[k+1],l[k];sg=-sg
            o[tuple(l)]=o.get(tuple(l),0)+sg*c*d_
    return o
def gint(a,i):  # remove i after moving it to the left
    return {tuple(x for x in s if x!=i):c*(-1)**s.index(i) for s,c in a.items() if i in s}
def bell(M):    # tb_i = 2i, t_i = 2i+1; integrate d tb_i d t_i from the inside
    n=len(M);X={}
    for i in range(n):
        for k in range(n):
            for s,c in gmul({(2*i,):-M[i][k]},{(2*k+1,):1}).items(): X[s]=X.get(s,0)+c
    ex={():1.};t={():1.}
    for r in range(1,n+1):
        t={s:c/r for s,c in gmul(t,X).items()}
        for s,c in t.items(): ex[s]=ex.get(s,0)+c
    for i in range(n): ex=gint(gint(ex,2*i+1),2*i)
    return ex.get((),0)
ck('63 det 1x1',bell([[7.]]),7);ck('63 det 2x2',bell([[3,1],[1,2]]),5);Mr=rg.normal(size=(3,3));ck('63 det 3x3',bell(Mr.tolist()),np.linalg.det(Mr),1e-9)
# 144 Jaynes-Cummings
n=12;a=np.kron(np.diag(np.sqrt(np.arange(1,n)),1),I);sm=np.kron(np.eye(n),np.array([[0,0],[1,0]]));H=.1*(a.T@sm+a@sm.T)  # up = first
v0=np.zeros(2*n);v0[0]=1;Pe=np.kron(np.eye(n),np.diag([1,0]));u=expm(-1j*H*7.)@v0;ck('144 vacuum swing',(u.conj()@Pe@u).real,np.cos(.7)**2,1e-9)
w=np.linalg.eigvalsh(H);ck('144 root law',[min(abs(w-.1*np.sqrt(k))) for k in(1,2,3)],[0,0,0],1e-9)
# 145 Doppler limit: force slope and random walk balance
def kT(x_):
    Rr=lambda d_:.5*.01/(1+4*d_*d_);dl=-x_/2;eps=1e-5;beta=-((Rr(dl-eps)-Rr(dl+eps))/eps);heat=2*Rr(dl);return heat/beta  # Gamma=hbar=k=m=1: heating 2R*(1/m)
ck('145 kT(x)',[kT(.5),kT(1),kT(2)],[.625,.5,.625],1e-4);ck('145 best',minimize_scalar(kT,bounds=(.3,3),method='bounded').x,1,1e-3)
ck('145 sodium',hb*2*np.pi*9.79e6/2/kB*1e6,235,2e-3);ck('145 kick',h/589.158e-9/(22.98977*1.66053907e-27)*100,2.95,2e-3)
# 161 Lindblad from Kraus steps; T2; no-jump
gm,kp=.01,.005;L1=np.sqrt(gm)*np.array([[0,1],[0,0]]);L2=np.sqrt(kp/2)*sz;H=.02*sz.real;r=np.full((2,2),.5,complex);r[0,1]=.4-.1j;r[1,0]=.4+.1j;c0=abs(r[0,1]);dt=.002
B=-.5*(L1.T@L1+L2.conj().T@L2);M0=np.eye(2)+(-1j*H+B)*dt
for _ in range(50000): r=M0@r@M0.conj().T+dt*(L1@r@L1.T+L2@r@L2.conj().T)
ck('161 trace',np.trace(r).real,1,1e-4);ck('161 coherence after 100',abs(r[0,1])/c0,np.exp(-1),1e-3);ck('161 leak',r[1,1].real,.5*np.exp(-1),1e-3)
ck('161 silence',np.exp(-2)/(1+np.exp(-2)),.119,2e-3)
print(f'{cnt} checks, {bad} failed')
