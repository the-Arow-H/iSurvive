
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



print("---- declination + dip + H, Arctic hubs (WMM2025), epoch 2026.97")
pts={
"Utqiagvik AK 71.290,-156.789 elev 0.005km":(71.290,-156.789,0.005),
"Prudhoe Bay/Deadhorse AK 70.200,-148.465 elev 0.020km":(70.200,-148.465,0.020),
"Kotzebue AK 66.898,-162.597 elev 0.005km":(66.898,-162.597,0.005),
"Nome AK 64.501,-165.406 elev 0.005km":(64.501,-165.406,0.005),
"Inuvik NT 68.360,-133.723 elev 0.060km":(68.360,-133.723,0.060),
"Iqaluit NU 63.747,-68.517 elev 0.010km":(63.747,-68.517,0.010),
"Resolute Bay NU 74.698,-94.829 elev 0.030km":(74.698,-94.829,0.030),
"Nuuk Greenland 64.175,-51.739 elev 0.010km":(64.175,-51.739,0.010),
}
for k,(la,lo,hk) in pts.items():
    D,I,X,Y,Zv=field(la,lo,hk,2026.97)
    H=math.hypot(X,Y)
    zone="BLACKOUT(H<2000)" if H<2000 else ("CAUTION(2000-6000)" if H<6000 else "ok(>6000)")
    D5,_,_,_,_=field(la,lo,hk,2025.0); D9,_,_,_,_=field(la,lo,hk,2029.99)
    print("%-54s D= %+7.2f deg (%s) I= %5.2f deg H=%7.0f nT %-19s drift %+.3f deg/yr" % (k,D,"E" if D>=0 else "W",I,H,zone,(D9-D5)/4.99))
