# Pasa las animaciones de Jill (TU RE3) al formato y al cuerpo de Grace (TU Requiem) y las deja sueltas en la carpeta de Requiem, en ch0290.
# No cambia ningun archivo del juego: para quitarlas, borra natives\\stm\\animation\\ch\\ch02\\ch0290.
# Uso: blender.exe -b --python animar_jill.py      (con sacar_animaciones.py al lado)
# Formato motlist: gracias a RE-Engine-Lib (shadowcookie, MIT).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import struct, numpy as np
U=struct.unpack_from
def ws(d,o):
    e=o
    while d[e:e+2]!=b'\0\0': e+=2
    return d[o:e].decode('utf-16-le')
def mul(a,b):
    ax,ay,az,aw=np.moveaxis(np.asarray(a,float),-1,0); bx,by,bz,bw=np.moveaxis(np.asarray(b,float),-1,0)
    return np.stack([aw*bx+ax*bw+ay*bz-az*by, aw*by-ax*bz+ay*bw+az*bx, aw*bz+ax*by-ay*bx+az*bw, aw*bw-ax*bx-ay*by-az*bz],-1)
def inv(q): return np.asarray(q,float)*np.array([-1,-1,-1,1.])
def rot(q,v):
    q=np.asarray(q,float); v=np.asarray(v,float); u=q[...,:3]; t=2*np.cross(u,v); return v+q[...,3:]*t+np.cross(u,t)
def norm(q): return q/np.linalg.norm(q,axis=-1,keepdims=True)
def arco(a,b):
    a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); return norm(np.r_[np.cross(a,b),1+a@b])
def esqueleto(d):
    v=U('<I',d)[0]; o=U('<Q',d,16)[0]; n=U('<I',d,32)[0]; r=[]
    for i in range(n):
        q=o+64*i; nom=U('<Q',d,q)[0]; pa=U('<h',d,q+12)[0]
        if v<8: t=np.array(U('<3f',d,q+16)); r_=np.array(U('<4f',d,q+32))
        else: r_=np.array(U('<4f',d,q+16)); t=np.array(U('<3f',d,q+32))
        r.append((ws(d,nom),pa,t,r_))
    return r
def grueso(d,o,k,n,orden):
    b=np.frombuffer(d,np.uint8,k*n,o).reshape(k,n).astype(np.uint64); r=np.zeros(k,np.uint64)
    for j in range(n): r|=b[:,j]<<np.uint64(8*(n-1-j if orden=='>' else j))
    return r
BR={0x20:(5,2,'<'),0x30:(8,3,'<'),0x40:(10,4,'<'),0x50:(13,5,'>'),0x60:(16,6,'>'),0x70:(18,7,'>'),0x80:(21,8,'<')}
def pista(d,m,o,v):
    f,k,fi,fd,un=U('<IiIII',d,m+o); tipo=f&0xfff; c=(f>>12)&0xff; fs=f>>20
    if fi: ix=np.frombuffer(d,{2:np.uint8,4:np.int16,5:np.int32}[fs],k,m+fi).astype(int)
    else: ix=np.arange(k) if k>1 else np.zeros(1,int)
    u=U('<8f',d,m+un) if un else None; a=m+fd; hi,lo=c>>4<<4,c&15
    F=lambda n:np.frombuffer(d,'<f4',k*n,a).reshape(k,n).astype(float)
    def campos(bits,n,orden,cuantos):
        w=grueso(d,a,k,n,orden); M=(1<<bits)-1
        return [((w>>np.uint64(bits*j))&np.uint64(M)).astype(float)/M for j in range(cuantos)]
    if tipo==274:
        if c==0: return ix,F(4),f
        x=np.zeros((k,3))
        if c==0xC0: x=F(3)
        elif lo==0:
            bits,n,orden=BR[c]
            if c==0x60 and v<932: orden='<'
            for j,w in enumerate(campos(bits,n,orden,3)): x[:,j]=u[j]*w+u[4+j]
        elif hi==0x40: x[:,lo-1]=F(1)[:,0]
        else:
            n={0x20:2,0x30:3}[hi]; x[:,lo-1]=u[0]*campos(8*n,n,'<' if n==2 else '>',1)[0]+u[1]
        w=np.sqrt(np.clip(1-(x**2).sum(1),0,None)); return ix,np.c_[x,w],f
    x=np.zeros((k,3))
    if c==0: x=F(3)
    elif c==0x44: x[:]=F(1)
    elif c==0x24: x[:]=(u[0]*campos(16,2,'<',1)[0]+u[1])[:,None]
    elif lo==0:
        bits,n,orden=BR[c]
        for j,w in enumerate(campos(bits,n,orden,3)): x[:,j]=u[j]*w+u[3+j]
    elif lo in(1,2,3):
        if hi==0x40:
            x[:]=u[:3]; x[:,lo-1]=F(1)[:,0]
        else:
            n={0x20:2,0x30:3}[hi]; x[:]=u[1:4]; x[:,lo-1]=u[0]*campos(8*n,n,'<' if n==2 else '>',1)[0]+u[lo]
    else:
        # 5,6,7: dos ejes
        if hi in(0x20,0x40): ejes={5:(0,1),6:(0,2),7:(1,2)}[lo]
        elif hi==0x30: ejes={5:(1,2),6:(0,2),7:(0,1)}[lo]
        else: ejes={5:(0,1),6:(1,2),7:(2,0)}[lo]
        if hi==0x80:
            w=F(2); x[:]=u[:3]; x[:,ejes[0]]=w[:,0]; x[:,ejes[1]]=w[:,1]
        else:
            bits,n={0x20:(8,2),0x30:(12,3),0x40:(16,4),0x50:(20,5),0x60:(24,6),0x70:(28,7)}[hi]
            w=campos(bits,n,'<' if hi in(0x20,0x40) else '>',2); x[:]=u[2:5]
            for j in(0,1): x[:,ejes[j]]=u[j]*w[j]+u[2+ejes[j]]
    return ix,x,f
class Lista:
    def __init__(s,d):
        s.d=d; s.v=U('<I',d)[0]; s.po,s.io=U('<QQ',d,16); s.n=U('<I',d,56 if s.v>=1036 else 48)[0]
        s.of=U('<%dQ'%s.n,d,s.po); s.id=[U('<H',d,s.io+72*i+8)[0] for i in range(s.n)]
        s.huesos=None; s.mv={524:492,1047:983}[s.v]
        for o in s.of:
            if o and d[o+4:o+8]==b'mot ':
                b=U('<Q',d,o+16)[0]
                if b: s.huesos=huesos(d,o,o+b); break
    def mot(s,ident):
        d=s.d; o=s.of[s.id.index(ident)]
        if not o: return None
        fc=U('<f',d,o+96)[0]; bc,cc=U('<2H',d,o+112); q=o+U('<Q',d,o+24)[0]; r={}
        for i in range(cc):
            bi,fl,w,h,to=U('<HBBII',d,q+12*i); e={}; x=to
            for b,n in((1,'t'),(2,'r'),(4,'s')):
                if fl&b: e[n]=pista(d,o,x,s.mv); x+=20
            r[h]=e; e['cab']=q+12*i; e['peso']=w
        return dict(n=ws(d,o+U('<Q',d,o+88)[0]),fr=fc,c=r,o=o)
def huesos(d,base,o):
    ini,n=U('<QQ',d,o); r=[]
    for i in range(n):
        q=base+ini+80*i
        nom,pa,hi,her=U('<4Q',d,q); f=U('<8f',d,q+32); ix,h,a,b=U('<iIii',d,q+64)
        r.append(dict(n=ws(d,base+nom),pa=(pa-ini)//80 if pa else -1,t=np.array(f[:3]),q=np.array(f[4:8]),ix=ix,h=h))
    return r
def muestrear(p,T,rota):
    ix,x,_=p
    if len(ix)==1: return np.repeat(x[:1],len(T),0)
    j=np.clip(np.searchsorted(ix,T,'right')-1,0,len(ix)-2); f=np.clip((T-ix[j])/np.maximum(ix[j+1]-ix[j],1e-9),0,1)[:,None]
    a,b=x[j],x[j+1]
    if rota: b=np.where((a*b).sum(1,keepdims=True)<0,-b,b)
    r=a*(1-f)+b*f
    return norm(r) if rota else r
def globales(H,m,T,rest=None):
    """{nombre:(pos,rot)} por fotograma"""
    R={};n=len(T)
    P=[None]*len(H);Q=[None]*len(H)
    for i,b in enumerate(H):
        c=m['c'].get(b['h'],{}) if m else {}
        t0,q0=(rest[b['n']] if rest and b['n'] in rest else (b['t'],b['q']))
        t=muestrear(c['t'],T,0) if 't' in c else np.repeat(t0[None],n,0); q=muestrear(c['r'],T,1) if 'r' in c else np.repeat(q0[None],n,0)
        if b['pa']>=0: t=P[b['pa']]+rot(Q[b['pa']],t); q=mul(Q[b['pa']],q)
        P[i],Q[i]=t,q; R[b['n']]=(t,q)
    return R
def base(E):
    r={};P=[];Q=[]
    for n,pa,t,q in E:
        if pa>=0: t=P[pa]+rot(Q[pa],t); q=mul(Q[pa],q)
        P.append(t);Q.append(q); r[n]=(t,q)
    return r
X180=np.array([1,0,0,0.])
def deM(M):   # columnas = ejes
    w=np.sqrt(max(0,1+M[0,0]+M[1,1]+M[2,2]))/2
    if w>1e-3: return norm(np.array([(M[2,1]-M[1,2])/(4*w),(M[0,2]-M[2,0])/(4*w),(M[1,0]-M[0,1])/(4*w),w]))
    v=[np.sqrt(max(0,1+2*M[i,i]-np.trace(M)))/2 for i in range(3)]; i=int(np.argmax(v)); q=np.zeros(4); q[i]=v[i]
    for j in range(3):
        if j!=i: q[j]=(M[j,i]+M[i,j])/(4*v[i])
    return norm(q)
LADOS=(('L','l'),('R','r'))
PARES=dict(Hip='hips',Spine_0='spine_0',Spine_1='spine_1',Spine_2='spine_2',Neck_0='neck_0',Neck_1='neck_1',Head_0='head')
for g,j in LADOS:
    PARES.update({g+'_Arm_Clavicle':j+'_arm_clavicle',g+'_Arm_Upper':j+'_arm_humerus',g+'_Arm_Lower':j+'_arm_radius',g+'_Arm_Hand':j+'_arm_wrist',
      g+'_Leg_Upper':j+'_leg_femur',g+'_Leg_Lower':j+'_leg_tibia',g+'_Leg_Ankle':j+'_leg_ankle',g+'_Leg_Foot':j+'_leg_ankle',g+'_Leg_Toes':j+'_leg_ball'})
SIGUE=dict(L_Leg_IK='L_Leg_Foot',R_Leg_IK='R_Leg_Foot',L_Hand_Target='R_Arm_Hand',R_Hand_Target='L_Arm_Hand',C_Prop_Spine2_A='Spine_2')
class Adaptador:
    def __init__(s,bg,bj):
        s.bg,s.bj=bg,bj; s.C={}
        for g,j in PARES.items(): s.C[g]=mul(inv(bj[j][1]),bg[g][1])
        L=np.column_stack([[0,-1,0],[1,0,0],[0,0,1]]).astype(float); R=np.column_stack([[0,1,0],[1,0,0],[0,0,-1]]).astype(float)
        for g,j in LADOS:
            for h in ('Upper','Lower'):
                s.C[g+'_Arm_'+h]=np.array([0,0,0,1.]) if g=='L' else X180
                s.C[g+'_Leg_'+h]=deM(L if g=='L' else R)
            def marco(b,mano,me,ix,me2):
                q=inv(b[mano][1]); p=b[mano][0]; x=rot(q,b[me][0]-p); y=rot(q,b[ix][0]-b[me2][0]); x/=np.linalg.norm(x); z=np.cross(x,y); z/=np.linalg.norm(z)
                return np.column_stack([x,np.cross(z,x),z])
            A=marco(bg,g+'_Arm_Hand',g+'_Hand_MiddleF_1',g+'_Hand_IndexF_1',g+'_Hand_RingF_1'); B=marco(bj,j+'_arm_wrist',j+'_hand_middle_0',j+'_hand_index_0',j+'_hand_ring_1')
            s.C[g+'_Arm_Hand']=deM(B@A.T)
        a=lambda b,x,y:b[x][0]-b[y][0]
        s.pie=a(bg,'L_Leg_Ankle','L_Leg_Toes')-a(bj,'l_leg_ankle','l_leg_ball'); s.pie[0]=0; s.pie[1]+=bg['L_Leg_Toes'][0][1]-bj['l_leg_ball'][0][1]
    def pose(s,H,G0,J,avance=None,juntas=False):
        """H huesos de Grace, G0 globales de Grace en cada fotograma, J globales de Jill (mismos fotogramas). Devuelve globales nuevas."""
        rj=J['root']; rg=G0['root']; I=inv(rj[1])
        P={b:rot(I,J[b][0]-rj[0]) for b in set(PARES.values())}; Q={b:mul(I,J[b][1]) for b in set(PARES.values())}
        n={b['n']:b for b in H}; pad=lambda x:H[n[x]['pa']]['n'] if n[x]['pa']>=0 else None
        loc={b['n']:(rot(inv(G0[pad(b['n'])][1]),G0[b['n']][0]-G0[pad(b['n'])][0]),mul(inv(G0[pad(b['n'])][1]),G0[b['n']][1])) if pad(b['n']) else G0[b['n']] for b in H}
        N={'root':(np.zeros_like(rg[0]),np.tile([0,0,0,1.],(len(rg[0]),1)))}
        q=mul(Q['hips'],s.C['Hip']); medio=(P['l_leg_femur']+P['r_leg_femur'])/2
        eje=(loc['L_Leg_Upper'][0]+loc['R_Leg_Upper'][0])/2; N['Hip']=(medio-rot(q,eje),q)
        pies={}
        for g,j in LADOS:
            a=P[j+'_leg_ankle']+rot(Q[j+'_leg_ankle'],s.pie)
            if avance is not None:
                d,k=avance; c=(medio@d).mean(); a=a+((a@d-c)*(k-1))[:,None]*d
            pies[g]=a
        for b in H:
            m=b['n']
            if m in N or m in SIGUE: continue
            pp,pq=N[pad(m)]; t=pp+rot(pq,loc[m][0])
            N[m]=(t,mul(Q[PARES[m]],s.C[m]) if m in PARES else mul(pq,loc[m][1]))
            if m[1:]=='_Leg_Ankle': s.ik(N,m[0]+'_Leg_Upper',m[0]+'_Leg_Lower',m,pies[m[0]])
            if juntas and m=='L_Arm_Hand' and 'R_Arm_Hand' in N:
                rel=rot(inv(Q['r_arm_wrist']),P['l_arm_wrist']-P['r_arm_wrist']); rel=rot(inv(s.C['R_Arm_Hand']),rel)
                s.ik(N,'L_Arm_Upper','L_Arm_Lower',m,N['R_Arm_Hand'][0]+rot(N['R_Arm_Hand'][1],rel))
        for b in H:
            m=b['n']
            if m in SIGUE:
                a=SIGUE[m]; q=mul(N[a][1],inv(G0[a][1])); N[m]=(N[a][0]+rot(q,G0[m][0]-G0[a][0]),mul(q,G0[m][1]))
        return {m:(rg[0]+rot(rg[1],p),mul(rg[1],q)) for m,(p,q) in N.items()}
    def arriba(s,H,G0,J,juntas=False):
        """Piernas y cadera de Grace; de la espalda para arriba, lo que Jill hace respecto a su cadera"""
        rj=J['root']; I=inv(J['hips'][1]); C=s.C; N={}; n={b['n']:b for b in H}
        Qh=mul(J['hips'][1],C['Hip'])
        for b in H:
            m=b['n']
            if b['pa']<0 or m in SIGUE: N[m]=G0[m]; continue
            pm=H[b['pa']]['n']; pp,pq=N[pm]; g0=G0[pm]; t=rot(inv(g0[1]),G0[m][0]-g0[0])
            if m in ARRIBA: q=mul(N['Hip'][1],mul(inv(Qh),mul(J[PARES[m]][1],C[m])))
            else: q=mul(pq,mul(inv(g0[1]),G0[m][1]))
            N[m]=(pp+rot(pq,t),q)
            if juntas and m=='L_Arm_Hand' and 'R_Arm_Hand' in N:
                r=rot(inv(J['r_arm_wrist'][1]),J['l_arm_wrist'][0]-J['r_arm_wrist'][0]); r=rot(inv(C['R_Arm_Hand']),r)
                s.ik(N,'L_Arm_Upper','L_Arm_Lower',m,N['R_Arm_Hand'][0]+rot(N['R_Arm_Hand'][1],r))
        for m,a in SIGUE.items():
            if m in n: q=mul(N[a][1],inv(G0[a][1])); N[m]=(N[a][0]+rot(q,G0[m][0]-G0[a][0]),mul(q,G0[m][1]))
        return N
    def funde(s,H,G0,a,b,w):
        """De la postura a (w=0) a la b (w=1), hueso a hueso respecto a su padre: nada se estira"""
        N={}; w=w[:,None]
        for h in H:
            m=h['n']
            if h['pa']<0: N[m]=G0[m]; continue
            if m in SIGUE: continue
            pm=H[h['pa']]['n']; l=[(rot(inv(x[pm][1]),x[m][0]-x[pm][0]),mul(inv(x[pm][1]),x[m][1])) for x in(a,b)]
            q=np.where((l[0][1]*l[1][1]).sum(1,keepdims=True)<0,-l[1][1],l[1][1]); pp,pq=N[pm]
            N[m]=(pp+rot(pq,l[0][0]*(1-w)+l[1][0]*w),mul(pq,norm(l[0][1]*(1-w)+q*w)))
        for m,x in SIGUE.items():
            if m in G0: q=mul(N[x][1],inv(G0[x][1])); N[m]=(N[x][0]+rot(q,G0[m][0]-G0[x][0]),mul(q,G0[m][1]))
        return N
    def ik(s,N,a,b,c,meta):
        A,B,C=N[a][0],N[b][0],N[c][0]; l1=np.linalg.norm(B-A,axis=1); l2=np.linalg.norm(C-B,axis=1); D=meta-A; d=np.linalg.norm(D,axis=1); u=D/d[:,None]; d=np.minimum(d,(l1+l2)*.9995)
        x=(l1**2-l2**2+d**2)/(2*d); h=np.sqrt(np.clip(l1**2-x**2,0,None)); k=B-A; k=k-(k*u).sum(1,keepdims=True)*u
        # la rodilla o el codo, hacia donde ya apuntaba
        ref=N[a][1]; f=rot(ref,np.array([0,0,1.])); debil=np.linalg.norm(k,axis=1,keepdims=True)<.004
        k=np.where(debil,f*np.sign((f*k).sum(1,keepdims=True)+1e-9)-0,k); k=k-(k*u).sum(1,keepdims=True)*u; k/=np.linalg.norm(k,axis=1,keepdims=True)
        B2=A+u*x[:,None]+k*h[:,None]; C2=A+u*d[:,None]
        def giro(v,w):
            v=v/np.linalg.norm(v,axis=1,keepdims=True); w=w/np.linalg.norm(w,axis=1,keepdims=True); return norm(np.c_[np.cross(v,w),1+(v*w).sum(1)])
        N[a]=(A,mul(giro(B-A,B2-A),N[a][1])); N[b]=(B2,mul(giro(C-B,C2-B2),N[b][1])); N[c]=(C2,N[c][1])


# ---- el esqueleto de Jill, con los nombres de hueso que Requiem busca (armas, puertas y camara van por nombre)
DEDOS={'Thumb':('thumb',0),'Index':('index',0),'Middle':('middle',0),'Ring':('ring',1),'Pinky':('little',1)}
def de_jill(d):
    """Su cabeza, donde la ponen su modelo y todos sus movimientos: el archivo del esqueleto la tiene 1,2 cm mas arriba"""
    return base(con_medidas(esqueleto(d),{'head':np.array([0,.06659,-.00364])}))
def medidas(E,bg,bj):
    """{hueso: sitio respecto a su padre} con las medidas de RE3. Los giros de reposo siguen siendo los de Requiem, o sus movimientos saldrian torcidos"""
    A=Adaptador(bg,bj); r={}
    en=lambda pg,j,a:rot(inv(mul(bj[a][1],A.C[pg])),bj[j][0]-bj[a][0])
    # la cadera se queda a la altura de la de Grace: asi los movimientos que aun son suyos no hunden a Jill en el suelo
    hip=np.array([0,bg['Hip'][0][1],bj['l_leg_femur'][0][2]+bg['Hip'][0][2]-bg['L_Leg_Upper'][0][2]]); qh=inv(bg['Hip'][1]); r['Hip']=hip
    for h in('Spine_0','L_Leg_Upper','R_Leg_Upper'): r[h]=rot(qh,bj[PARES[h]][0]-hip)
    for n,pa,t,q in E:
        if pa<0 or n in r or n not in PARES: continue
        p=E[pa][0]
        if n[1:]=='_Leg_Foot': continue
        if p in PARES and n[1:]!='_Leg_Toes': r[n]=en(p,PARES[n],PARES[p])
        if n[1:] in('_Arm_Lower','_Arm_Hand','_Leg_Lower','_Leg_Ankle'): r[n]=t/np.linalg.norm(t)*np.linalg.norm(r[n])      # a lo largo del hueso, como en Requiem
    for g,j in LADOS:                                      # RE3 no tiene el hueso del empeine: a la altura del suelo de Jill, debajo de su tobillo
        T,P,D=bg[g+'_Leg_Toes'][0],bg[g+'_Leg_Foot'][0],bg[g+'_Leg_Ankle']; a,b=bj[j+'_leg_ankle'][0],bj[j+'_leg_ball'][0]
        pie=a+[0,b[1]-a[1]+P[1]-T[1],0]; r[g+'_Leg_Foot']=rot(inv(D[1]),pie-a); r[g+'_Leg_Toes']=rot(inv(bg[g+'_Leg_Foot'][1]),b-pie)
        w=inv(mul(bj[j+'_arm_wrist'][1],A.C[g+'_Arm_Hand']))
        for d,(x,k) in DEDOS.items():
            f=[bj['%s_hand_%s_%d'%(j,x,k+i)][0] for i in range(3)]; m=[g+'_Hand_%sF_%d'%(d,i) for i in(1,2,3)]
            for i in(0,1,2):
                e=next(e for e in E if e[0]==m[i])
                if i: r[m[i]]=e[2]/np.linalg.norm(e[2])*np.linalg.norm(f[i]-f[i-1])
                elif E[e[1]][0]==g+'_Arm_Hand': r[m[0]]=rot(w,f[0]-bj[j+'_arm_wrist'][0])
                else:                                      # cuelga de la palma, que se queda donde esta en Grace
                    c=next(x for x in E if x[0]==g+'_Hand_Palm'); r[m[0]]=rot(inv(c[3]),rot(w,f[0]-bj[j+'_arm_wrist'][0])-c[2])
    # con los giros de Requiem la pierna queda algo menos estirada: lo que le falta para pisar el suelo
    b=base(con_medidas(E,r)); falta=np.array([0,b['L_Leg_Toes'][0][1]-bj['l_leg_ball'][0][1],0])
    for h in('Spine_0','L_Leg_Upper','R_Leg_Upper'): r[h]=r[h]-rot(qh,falta)
    return r
def con_medidas(E,M): return [(n,pa,M.get(n,t),q) for n,pa,t,q in E]
def refskel(d,M):
    """El mismo archivo de Requiem con las medidas de Jill"""
    b=bytearray(d); o=U('<Q',d,16)[0]
    for i,(n,pa,t,q) in enumerate(esqueleto(d)):
        if n in M: struct.pack_into('<3f',b,o+64*i+32,*M[n])
    return bytes(b)


# ---- que movimiento de Jill va en cada uno de Grace
ANDAR={2200:197,2201:194,2202:190,2203:191,2204:197,2205:198,2206:190,2207:191,2250:190,2251:190,2252:190}
GIROS={310:170,311:171,312:172,313:173,314:174,315:175,390:165,391:167}
QUIETA=dict(GeneralM=(160,161),GeneralP=(160,161),GeneralS=(160,),GeneralD=(160,),Handgun10M=(160,))      # seguidas y en bucle
EMPIEZA={2000+i:2200+i for i in range(8)}; EMPIEZA.update({2020+i:2200+i for i in range(8)})
EMPIEZA.update({i:2202 for i in(2050,2051,2052,2055,2056,2057)}); EMPIEZA.update({i:5102 for i in(5000,5001,5002,5005,5006,5007)})
ACABA={2500+i:2200+i for i in range(8)}; ACABA.update({2520+i:2200+i for i in range(8)}); ACABA.update({5500:5102,5505:5102})
# lista de Grace: listas de Jill, la primera que tenga el movimiento
MOTS=dict(GeneralM=['cmn/base_cmn_move'],GeneralS=['cmn/cmn_move_sttension','cmn/base_cmn_move'],GeneralP=['cmn/base_cmn_move'],
          GeneralD=['cmn/cmn_move_cndanger','cmn/base_cmn_move'],Handgun10M=['hdg/base_hdg_move'])
ARRIBA=['Spine_1','Spine_2','Neck_0','Neck_1','Head_0']+[g+'_Arm_'+h for g in 'LR' for h in('Clavicle','Upper','Lower','Hand')]


def ciclos(s):
    f=np.abs(np.fft.rfft(s-s.mean())); return max(1,int(np.argmax(f)))
def fase(s,n): return np.angle((np.asarray(s)*np.exp(-2j*np.pi*n*np.arange(len(s))/len(s))).sum())
def rel(R,a,b): return rot(inv(R['root'][1]),R[a][0]-R[b][0])
def mezcla(a,b,w):
    """a + (b-a)*w para globales {hueso:(pos,rot)}"""
    w=w[:,None]; r={}
    for k in a:
        q=np.where((a[k][1]*b[k][1]).sum(1,keepdims=True)<0,-b[k][1],b[k][1]); r[k]=(a[k][0]*(1-w)+b[k][0]*w,norm(a[k][1]*(1-w)+q*w))
    return r
def sin_avance(R):
    I=inv(R['root'][1]); p=R['root'][0]; return {k:(rot(I,v[0]-p),mul(I,v[1])) for k,v in R.items()}
def vuelta(R):
    """Grados girados desde el principio, siempre creciendo"""
    f=rot(R['root'][1],np.array([0,0,1.])); y=np.degrees(np.unwrap(np.arctan2(f[:,0],f[:,2]))); return np.maximum.accumulate(np.abs(y-y[0]))+np.arange(len(y))*1e-6
def suave(x): x=np.clip(x,0,1); return x*x*(3-2*x)


class Jill:
    def __init__(s,listas): s.L=listas; s.hecho={}
    def de(s,i):
        for L in s.L:
            m=L.mot(i) if i in L.id else None
            if m: return L,m
        return None
    def bucle(s,i):
        """Un paso completo de Jill: (funcion de la fase 0..1, duracion en fotogramas, avance por segundo, senal de los pies)"""
        if i in s.hecho: return s.hecho[i]
        L,m=s.de(i); F=int(m['fr']); T=np.arange(F); R=globales(L.huesos,m,T); fin=globales(L.huesos,m,np.array([0.,F]))['root'][0]
        v=(fin[1]-fin[0])/F*60; d=v/np.linalg.norm(v); R=sin_avance(R); a=(R['l_leg_ankle'][0]-R['r_leg_ankle'][0])@d
        n=ciclos(a); D=F/n; mejor=None
        def en(t): t=np.mod(t,F); return sin_avance(globales(L.huesos,m,t))
        for k in range(n):
            x=en(np.array([k*D,(k+1)*D])); e=sum(np.linalg.norm(x[b][0][0]-x[b][0][1]) for b in('l_leg_ankle','r_leg_ankle','l_arm_wrist','r_arm_wrist','hips'))
            if mejor is None or e<mejor[0]: mejor=(e,k)
        k=mejor[1]
        def paso(f): f=np.mod(f,1.); return mezcla(en((k+f)*D),en((k+f-1)*D),suave((f-.8)/.2)*.999)
        x=paso(np.arange(64)/64); s.hecho[i]=(paso,D,v,fase((x['l_leg_ankle'][0]-x['r_leg_ankle'][0])@d,1),mejor[0]); return s.hecho[i]


class Reposo:
    """Jill quieta, viva: sus posturas de RE3 seguidas. Se repite cada s.F fotogramas y empieza y acaba en la misma postura"""
    def __init__(s,J,cuales):
        s.p=[]; s.F=0.
        for i in cuales:
            x=J.de(i)
            if x: s.p.append((x[0],x[1],s.F)); s.F+=x[1]['fr']
    def parte(s,k,t): L,m,_=s.p[k%len(s.p)]; return sin_avance(globales(L.huesos,m,np.mod(t,m['fr'])))
    def __call__(s,T):
        T=np.mod(np.asarray(T,float),s.F); r=None
        for k,(L,m,a) in enumerate(s.p):
            x=s.parte(k,T-a)
            if len(s.p)==1: return x
            w=((T>=a)&(T<a+m['fr'])).astype(float)         # cada una, en su rato; los ultimos 40 fotogramas se funden con la siguiente
            fin=(k+1)%len(s.p); y=s.parte(fin,T-a-m['fr']); f=suave((T-(a+m['fr']-40))/40)*w; x=mezcla(x,y,f)
            r=x if r is None else mezcla(r,x,w)
        return r


class Salida:
    """Copia de una lista de Grace a la que se le anaden pistas al final; los archivos usan distancias desde cada movimiento."""
    def __init__(s,L): s.L=L; s.b=bytearray(L.d); s.ya={}
    def fin(s):
        while len(s.b)%16: s.b.append(0)
        return len(s.b)
    def pista(s,o,x,T,rota):
        if len(x)>1 and np.abs(x-x[:1]).max()<1e-6: x=x[:1]
        if len(x)==1: T=T[:1]*0
        corto=T[-1]>=255; fi=s.fin()-o if len(x)>1 else 0      # con una sola clave el juego no guarda tiempos
        if fi: s.b+=np.asarray(T,'<i2' if corto else 'u1').tobytes()
        while len(s.b)%4: s.b.append(0)
        fd=len(s.b)-o; s.b+=np.asarray(x[:,:3],'<f4').tobytes()
        return struct.pack('<IiIII',(4 if corto else 2)<<20|(0xC0<<12|274 if rota else 242),len(x),fi,fd,0)
    def dura(s,m,F): struct.pack_into('<f',s.b,m['o']+96,F); struct.pack_into('<f',s.b,m['o']+108,F)
    def poner(s,m,H,N,T):
        """N: globales nuevas en los fotogramas T"""
        o=m['o']
        for b in H:
            e=m['c'].get(b['h'])
            if e is None or b['pa']<0: continue
            p,q=N[H[b['pa']]['n']]; t=rot(inv(q),N[b['n']][0]-p); r=norm(mul(inv(q),N[b['n']][1])); r=np.where(r[:,3:]<0,-r,r)
            viejo=muestrear(e['r'],T,1) if 'r' in e else np.tile(b['q'],(len(T),1)); vt=muestrear(e['t'],T,0) if 't' in e else np.tile(b['t'],(len(T),1))
            cr=1-np.abs((r*viejo).sum(1)).min()>1e-7; ct=np.abs(t-vt).max()>5e-4
            if not cr and not ct: continue
            fl=s.b[e['cab']+2]; nuevo=fl|(1 if ct else 0)|2; bl=[]; k=U('<I',s.L.d,e['cab']+8)[0]
            viejas={}
            for bit in(1,2,4):
                if fl&bit: viejas[bit]=bytes(s.L.d[o+k:o+k+20]); k+=20
            if nuevo&1: bl.append(s.pista(o,t,T,0) if ct else viejas[1])
            bl.append(s.pista(o,r,T,1) if cr or 2 not in viejas else viejas[2])
            if nuevo&4: bl.append(viejas[4])
            z=s.fin()-o; s.b+=b''.join(bl); s.b[e['cab']+2]=nuevo; struct.pack_into('<I',s.b,e['cab']+8,z)


def cuadros(F,cada=2):
    F=int(F); T=np.arange(0,F+1,cada); return (np.r_[T,F] if T[-1]!=F else T).astype(float)


def con_huesos(L,M):
    """La lista de Grace sobre el esqueleto de Jill: los movimientos solo giran brazos y piernas, el largo lo pone el esqueleto"""
    d=bytearray(L.d)
    for o in L.of:
        b=U('<Q',d,o+16)[0] if o and d[o+4:o+8]==b'mot ' else 0
        if not b or U('<Q',d,o+b+8)[0]>500: continue        # sin tabla propia: ese dato apunta al movimiento siguiente
        for i,h in enumerate(huesos(L.d,o,o+b)):
            if h['n'] in M: struct.pack_into('<3f',d,o+U('<Q',d,o+b)[0]+80*i+32,*M[h['n']])
    return Lista(bytes(d))
def convertir(nombre,dG,dJ,bg,bj,M,decir=print):
    A=Adaptador(bg,bj); LG=con_huesos(Lista(dG),M); J=Jill([Lista(d) for d in dJ]); H=LG.huesos; S=Salida(LG); pistola=nombre.startswith('Handgun'); hechos=[]; vistos=set()
    reposo=Reposo(J,QUIETA[nombre]); LI,mi=J.de(160)
    fases={}; avances={}
    def en_grace(g,T): return globales(H,g,T)
    for ident in LG.id:
        g=LG.mot(ident)
        if not g or g['o'] in vistos: continue
        T=cuadros(g['fr']); G=en_grace(g,T); N=None
        if ident==1:                                       # el de Requiem dura un fotograma: se alarga a lo que dura el reposo de Jill
            T=cuadros(reposo.F,4); G=en_grace(g,T*0); N=A.pose(H,G,reposo(T),juntas=pistola); S.dura(g,reposo.F)
            decir('  %s quieta: %.0f s'%(nombre,reposo.F/60))
        elif ident==0:                                     # otro rato de su reposo, que empieza y acaba en la postura de siempre
            F=g['fr']; t0=max(0,(mi['fr']-F)/2); x=sin_avance(globales(LI.huesos,mi,np.mod(t0+T,mi['fr'])))
            N=A.pose(H,G,mezcla(reposo(np.where(T<F/2,T,T-F)),x,suave(T/40)*suave((F-T)/40)),juntas=pistola)
        elif ident in ANDAR or ident==5102 or (ident in(5110,5115) and nombre!='Handgun10M'):
            k=ANDAR.get(ident,231)
            if not J.de(k): continue
            paso,D,v,f,salto=J.bucle(k); F=int(g['fr']); g1=sin_avance(en_grace(g,np.arange(F))); r=en_grace(g,np.array([0.,F]))['root'][0]; vg=(r[1]-r[0])/F*60; d=v/np.linalg.norm(v)
            a=(g1['L_Leg_Ankle'][0]-g1['R_Leg_Ankle'][0])@d; n=ciclos(a); fg=fase(a,n); k2=float(np.linalg.norm(vg)*(F/n)/(np.linalg.norm(v)*D)); des=(fg-f)/(2*np.pi)
            fases[ident]=lambda t,F=F,n=n,des=des:t/F*n+des; avances[ident]=(d,k2)
            N=A.pose(H,G,paso(fases[ident](T)),(d,k2),juntas=pistola); decir('  %s %d <- Jill %d: %d pasos, zancada x%.2f, costura %.3f'%(nombre,ident,k,n,k2,salto))
        if N is None: continue
        S.poner(g,H,N,T); vistos.add(g['o']); hechos.append(ident)
    # empezar, parar y girar: piernas de Grace (menos donde enlazan con el andar de Jill), espalda, cabeza y brazos de Jill
    for ident in LG.id:
        g=LG.mot(ident)
        if not g or g['o'] in vistos: continue
        bu=EMPIEZA.get(ident) or ACABA.get(ident)
        if ident not in GIROS and (not bu or bu not in fases): continue
        T=cuadros(g['fr']); G=en_grace(g,T); F=g['fr']; j=reposo(T if ident in EMPIEZA else T-F)      # al acabar enlaza con el principio del reposo
        k=GIROS.get(ident); gi=J.de(k) if k else None
        if gi:
            fj=gi[1]['fr']; giro=lambda t:sin_avance(globales(gi[0].huesos,gi[1],np.clip(t,0,fj)))
            if ident>=390: x=giro(T/F*fj); j=mezcla(x,giro(T*0),suave((T-F+15)/15))      # girar sin parar: en bucle
            else:                                          # Jill gira a la vez que los pies de Grace, y luego vuelve al reposo
                a=np.arange(int(F)+1.); yg=vuelta(en_grace(g,a)); yj=vuelta(globales(gi[0].huesos,gi[1],np.arange(int(fj)+1.))); fin=0
                if yj[-1]>10 and yg[-1]>10: fin=float(np.argmax(yg>=yg[-1]*.98)); hasta=float(np.argmax(yj>=yj[-1]*.98)); tj=np.where(T<fin,np.interp(np.interp(T,a,yg)/yg[-1]*yj[-1],yj,np.arange(len(yj))),hasta+T-fin)
                else: tj=T
                x=giro(tj); m=.5 if yj[-1]>135 else 0; j=mezcla(x,j,m+(1-m)*suave((T-fin-15)/35))      # media vuelta: Grace la da mucho mas rapido, la cabeza a medias
        if bu:
            F=g['fr']; lb=LG.mot(bu); FB=int(lb['fr']); B=sin_avance(en_grace(lb,np.arange(FB))); x=sin_avance(en_grace(g,np.array([F if ident in EMPIEZA else 0.])))
            e=sum(np.linalg.norm(B[h][0]-x[h][0],axis=1) for h in('L_Leg_Ankle','R_Leg_Ankle','L_Leg_Lower','R_Leg_Lower')); f0=float(np.argmin(e))
            paso=J.bucle(ANDAR.get(bu,231))[0]; anda=paso(fases[bu](f0+(T-F if ident in EMPIEZA else T)))
            w=suave((T-5)/(F*.6)) if ident in EMPIEZA else 1-suave(T/(F*.45)); j=mezcla(j,anda,w)
        N=A.arriba(H,G,j,juntas=pistola)
        if bu: N=A.funde(H,G,N,A.pose(H,G,anda,avances[bu],juntas=pistola),suave((T-F+45)/45) if ident in EMPIEZA else 1-suave(T/45))      # donde toca el bucle, todo el cuerpo es el del bucle
        S.poner(g,H,N,T); vistos.add(g['o']); hechos.append(ident)
    S.fin(); S.b+=bytes(16)
    return bytes(S.b),hechos


def renombrar(d,sitios,quienes):
    """Cambia ch0200 por ch0290 en rutas del archivo, solo en las listas que se han creado (mismo largo)"""
    d=bytearray(d)
    for q in sitios:
        if not q: continue
        r=ws(d,q)
        if r.lower() in quienes:
            n=quienes[r.lower()].encode('utf-16-le'); assert len(n)==2*len(r); d[q:q+len(n)]=n
    return bytes(d)


RUTA='Animation/ch/ch02/ch0200/motlist/ch0200_%s.motlist'
def nueva(r): return r.replace('ch0200','ch0290')


def cara(saca):
    """Lo que hace falta para que parpadee y hable: C:\\RE9\\jill_cara.zip"""
    import zipfile
    M='natives/stm/escape/character/player/pl2000/'; F='natives/stm/animation/ch/ch02/ch0200/facial/'; C='natives/stm/character/ch/ch02/0200/10/00/ch0200_10_00.'
    viejo=dict(saca.JUEGOS)
    saca.JUEGOS['re3']=(viejo['re3'][0],[[M+'pl2001/mesh/pl2001'+x+'.mesh.'+v for v in('2109108288','1902042334')] for x in('','_blend')]+[[M+'animation/pl2000face.motbank.3'],
        ['natives/stm/escape/character/figure/pl2000/animation/list/pl2000_face_figuremotionlist.motlist.'+v for v in('524','99')]])
    saca.JUEGOS['requiem']=(viejo['requiem'][0],[[C+'mesh.250925211'],[C+'jmap.28'],[F+'motbank/ch0200_10.motbank.4'],[F+'motlist/ch0200_10_face_emotion.motlist.1047'],[F+'motlist/ch0200_10_face_mouth_lipsync.motlist.1047'],[F+'motlist/ch0200_10_face_eyepose.motlist.1047']])
    z=os.path.join(saca.SALIDA,'jill_cara.zip'); n=0; os.makedirs(saca.SALIDA,exist_ok=True)
    with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED) as f:
        for j in saca.JUEGOS:
            for r,b in saca.sacar(j): f.writestr(r,b); n+=1
    print('ANIM: cara, %d de 10 archivos en %s (%.1f MB)'%(n,z,os.path.getsize(z)/1048576))


def main():
    import sacar_animaciones as saca
    d={}
    for juego in saca.JUEGOS:
        for r,b in saca.sacar(juego): d[r.lower()]=b
    G='requiem/'+saca.G; J='re3/'+saca.J+'list/'
    def falta(r):
        if r.lower() not in d: print('ANIM: FALLO, falta',r); sys.exit(1)
        return d[r.lower()]
    dR=falta('requiem/natives/stm/character/ch/ch02/ch02.refskel.8'); E=esqueleto(dR)
    v='524' if J+'cmn/base_cmn_move.motlist.524' in d else '99'
    if v=='99': print('ANIM: FALLO, tu RE3 es la version sin trazado de rayos y todavia no la se leer'); sys.exit(1)
    bj=de_jill(falta('re3/natives/stm/escape/character/player/common/joint/female_joint.fbxskel.4'))
    M=medidas(E,base(E),bj); bg=base(con_medidas(E,M))
    fuera={'motbank/ch0290.refskel.8':refskel(dR,M)}         # al lado de sus movimientos: se quita con ellos
    quienes={(RUTA%n).lower():nueva(RUTA%n) for n in MOTS}
    for n,lj in MOTS.items():
        b,h=convertir(n,falta(G+'motlist/ch0200_'+n+'.motlist.1047'),[falta(J+x+'.motlist.'+v) for x in lj],bg,bj,M)
        b=renombrar(b,[U('<Q',b,40)[0]],quienes); fuera['motlist/ch0290_'+n.lower()+'.motlist.1047']=b; Lista(b)
        print('ANIM: %s, %d movimientos de Jill, %.1f MB'%(n,len(h),len(b)/1048576),flush=True)
    b=falta(G+'motbank/ch0200.motbank.4'); o=U('<Q',b,16)[0]; b=renombrar(b,[U('<Q',b,o+24*i)[0] for i in range(U('<I',b,40)[0])],quienes); fuera['motbank/ch0290.motbank.4']=b
    juego=os.environ.get('JILL_DESTINO') or saca.carpeta_juego(saca.JUEGOS['requiem'][0]); marca=os.path.join(juego,'reframework','data','requiem_mp_jill_anim.txt')
    for x in(marca,os.path.join(os.path.dirname(marca),'requiem_mp_jill_huesos_probando.txt')):      # esqueleto nuevo: se vuelve a intentar
        if os.path.isfile(x): os.remove(x)
    raiz=os.path.join(juego,*nueva(saca.G).strip('/').split('/'))
    for r,b in fuera.items():
        p=os.path.join(raiz,*r.split('/')); os.makedirs(os.path.dirname(p),exist_ok=True)
        with open(p,'wb') as f: f.write(b)
    for r,b in fuera.items():
        with open(os.path.join(raiz,*r.split('/')),'rb') as f:
            if f.read()!=b: print('ANIM: FALLO, no se ha guardado bien',r); sys.exit(1)
    os.makedirs(os.path.dirname(marca),exist_ok=True)
    import json
    with open(os.path.join(os.path.dirname(marca),'requiem_mp_jill_huesos.json'),'w') as f: json.dump({n:[round(float(x),6) for x in v] for n,v in M.items() if n!='Hip'},f)
    with open(marca,'w') as f: f.write('completa huesos\n')         # el mod la busca para saber que estan todos
    print('ANIM: LISTO, %d archivos en %s'%(len(fuera),raiz),flush=True)
    try: cara(saca)
    except Exception as e: print('ANIM: AVISO, sin los archivos de la cara:',repr(e))


if __name__=='__main__': main()
