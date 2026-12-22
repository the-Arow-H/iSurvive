
import math, zipfile, io, os
z = type('Z', (), {'read': staticmethod(lambda n: open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', n), 'rb').read())})()  # reads data/WMM2025COF/*.txt|COF relative to this file
cof = z.read('WMM2025COF/WMM.COF').decode().splitlines()
hdr = cof[0].split(); epoch=float(hdr[0]); print("model", hdr)
N=12
g=[[0.0]*(N+1) for _ in range(N+1)]; h=[[0.0]*(N+1) for _ in range(N+1)]
gd=[[0.0]*(N+1) for _ in range(N+1)]; hd=[[0.0]*(N+1) for _ in range(N+1)]
for ln in cof[1:]:
    p=ln.split()
    if len(p)<6: continue
    n,m=int(p[0]),int(p[1])
    g[n][m],h[n][m],gd[n][m],hd[n][m]=map(float,p[2:6])
a=6371.2; A=6378.137; f=1/298.257223563; e2=f*(2-f)
def field(lat,lon,hkm,year):
    dt=year-epoch
    phi=math.radians(lat); lam=math.radians(lon)
    Rc=A/math.sqrt(1-e2*math.sin(phi)**2)
    p=(Rc+hkm)*math.cos(phi); zz=(Rc*(1-e2)+hkm)*math.sin(phi)
    r=math.hypot(p,zz); phic=math.asin(zz/r)
    ct,st=math.sin(phic),math.cos(phic)  # ct=cos(theta)=sin(phic), st=sin(theta)
    # Schmidt semi-normalised Legendre
    P=[[0.0]*(N+2) for _ in range(N+2)]; dP=[[0.0]*(N+2) for _ in range(N+2)]
    P[0][0]=1.0
    for n in range(1,N+1):
        for m in range(0,n+1):
            if n==m:
                P[n][m]=st*P[n-1][m-1]; dP[n][m]=st*dP[n-1][m-1]+ct*P[n-1][m-1]
            elif n==1 and m==0:
                P[n][m]=ct*P[n-1][m]; dP[n][m]=ct*dP[n-1][m]-st*P[n-1][m]
            else:
                K=((n-1)**2-m*m)/((2*n-1)*(2*n-3))
                P[n][m]=ct*P[n-1][m]-(K*P[n-2][m] if n>=2 else 0)
                dP[n][m]=ct*dP[n-1][m]-st*P[n-1][m]-(K*dP[n-2][m] if n>=2 else 0)
    # Schmidt normalization
    S=[[0.0]*(N+2) for _ in range(N+2)]
    S[0][0]=1.0
    for n in range(1,N+1):
        S[n][0]=S[n-1][0]*(2*n-1)/n
        for m in range(1,n+1):
            S[n][m]=S[n][m-1]*math.sqrt(((n-m+1)*(1 if m>1 else 2))/(n+m))
    Br=Bt=Bp=0.0
    for n in range(1,N+1):
        rr=(a/r)**(n+2)
        for m in range(0,n+1):
            gg=g[n][m]+dt*gd[n][m]; hh=h[n][m]+dt*hd[n][m]
            cm,sm=math.cos(m*lam),math.sin(m*lam)
            Pn=S[n][m]*P[n][m]; dPn=S[n][m]*dP[n][m]
            Br+=rr*(n+1)*(gg*cm+hh*sm)*Pn
            Bt+=-rr*(gg*cm+hh*sm)*dPn   # B_theta = -dV/dtheta /r... sign handled by dP wrt theta
            Bp+= rr*m*(gg*sm-hh*cm)*Pn/st if abs(st)>1e-10 else 0
    # convert: X north = -Btheta ; Y east = Bphi ; sign conventions: Bt computed as dV/dtheta-based already giving -dV/dtheta => X=-Bt
    X=-Bt; Y=Bp; Z=-Br
    # rotate to geodetic
    psi=phic-phi
    Xg=X*math.cos(psi)-Z*math.sin(psi); Zg=X*math.sin(psi)+Z*math.cos(psi)
    D=math.degrees(math.atan2(Y,Xg)); H=math.hypot(Xg,Y); I=math.degrees(math.atan2(Zg,H))
    return D,I,Xg,Y,Zg
# validate vs test values
for ln in z.read('WMM2025COF/WMM2025_TEST_VALUES.txt').decode().splitlines():
    if ln.startswith('#') or not ln.strip(): continue
    q=list(map(float,ln.split()))
    D,I,X,Y,Zv=field(q[2],q[3],q[1],q[0])
    print("test",q[0],q[1],q[2],q[3],"exp D %.2f I %.2f X %.1f Y %.1f Z %.1f"%(q[10],q[9],q[4],q[5],q[6]),"| got D %.2f I %.2f X %.1f Y %.1f Z %.1f"%(D,I,X,Y,Zv))



print("---- declination + dip + H, Gulf Coast & SE Coastal Plain hubs (WMM2025), epoch 2026.97")
pts={
"Miami/Everglades FL 25.762,-80.192 elev 0.002km":(25.762,-80.192,0.002),
"Everglades City/Big Cypress FL 25.859,-81.387 elev 0.001km":(25.859,-81.387,0.001),
"Tampa FL 27.951,-82.457 elev 0.015km":(27.951,-82.457,0.015),
"Tallahassee FL 30.438,-84.281 elev 0.055km":(30.438,-84.281,0.055),
"Okefenokee/Folkston GA 30.756,-82.004 elev 0.030km":(30.756,-82.004,0.030),
"Savannah GA 32.081,-81.091 elev 0.012km":(32.081,-81.091,0.012),
"Mobile AL 30.695,-88.040 elev 0.010km":(30.695,-88.040,0.010),
"New Orleans LA 29.951,-90.072 elev 0.001km":(29.951,-90.072,0.001),
"Atchafalaya/Morgan City LA 29.699,-91.207 elev 0.001km":(29.699,-91.207,0.001),
"Houston TX 29.760,-95.370 elev 0.015km":(29.760,-95.370,0.015),
"Galveston TX 29.301,-94.797 elev 0.003km":(29.301,-94.797,0.003),
"Corpus Christi TX 27.801,-97.396 elev 0.006km":(27.801,-97.396,0.006),
}
for k,(la,lo,hk) in pts.items():
    D,I,X,Y,Zv=field(la,lo,hk,2026.97)
    H=math.hypot(X,Y)
    D5,_,_,_,_=field(la,lo,hk,2025.0); D9,_,_,_,_=field(la,lo,hk,2029.99)
    print("%-54s D= %+7.2f deg (%s) I= %6.2f deg H=%7.0f nT drift %+.3f deg/yr" % (k,D,"E" if D>=0 else "W",I,H,(D9-D5)/4.99))

# --- agonic-line crossing (D=0) along fixed latitudes, bisection on longitude ---
def agonic(lat, lo_w, lo_e, hkm=0.0, year=2026.97):
    a_, b_ = lo_w, lo_e
    da = field(lat,a_,hkm,year)[0]; db = field(lat,b_,hkm,year)[0]
    if da*db > 0: return None
    for _ in range(40):
        m_ = (a_+b_)/2; dm = field(lat,m_,hkm,year)[0]
        if da*dm <= 0: b_=m_; db=dm
        else: a_=m_; da=dm
    return (a_+b_)/2
print("---- agonic line (D=0) crossing longitude, epoch 2026.97")
for lat in (28.0, 29.0, 29.7, 30.5):
    x = agonic(lat,-98.0,-88.0)
    print("lat %.1f N: agonic at lon %s" % (lat, ("%.2f" % x) if x is not None else "none in -98..-88"))
sv=field(32.081,-81.091,0.012,2026.97)[0]; cc=field(27.801,-97.396,0.006,2026.97)[0]
print("swing Savannah->Corpus Christi: %.2f deg" % (sv-cc if False else cc-sv))
import math as _m
for d in (1.0, 2.86, 7.54):
    print("uncorrected %.2f deg -> cross-track error %.0f m per km, %.0f m over 10 km" % (d, 1000*_m.tan(_m.radians(d)), 10000*_m.tan(_m.radians(d))))

