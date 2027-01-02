from forge import *
# Poing droit fermé, repère de l'épée : poignée = axe Z, poignet vers +Y, dos de la main vers -X, pouce vers la lame
K=.92
DOIGT=[(-.034*K,-.014*K),(-.010*K,-.036*K),(.024*K,-.026*K),(.031*K,.004*K)]
def coque(nom,p0,p1,dehors,r0,r1,mat,ang=205,ep=.0022,n=18,k=8,bombe=.0012):
    p0,p1,dehors=V(p0),V(p1),V(dehors); a=(p1-p0).normalized(); d=(dehors-a*dehors.dot(a)).normalized(); s=a.cross(d); vs=[];fs=[]
    for i in range(k):
        t=i/(k-1); c=p0.lerp(p1,t); r=r0+(r1-r0)*t+bombe*sin(pi*t)
        for j in range(n):
            q=math.radians(-ang/2+ang*j/(n-1)); vs.append(c+(d*cos(q)+s*sin(q))*r)
    for i in range(k-1):
        for j in range(n-1): fs.append((i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j))
    o=objet(nom,vs,fs,mat); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); f=bm.faces[len(bm.faces)//2]
    if f.normal.dot(d)<0: bmesh.ops.reverse_faces(bm,faces=bm.faces)
    bm.to_mesh(o.data); bm.free(); m=o.modifiers.new('e','SOLIDIFY'); m.thickness=ep; m.offset=1; b=o.modifiers.new('b','BEVEL'); b.width=.0006; b.segments=2; return o
def boule(nom,c,r,mat,ech=(1,1,1),seg=24):
    vs=[];fs=[];n=seg;k=seg//2
    for i in range(k+1):
        for j in range(n): a=pi*i/k; q=tau*j/n; vs.append((c[0]+r*ech[0]*sin(a)*cos(q),c[1]+r*ech[1]*sin(a)*sin(q),c[2]+r*ech[2]*cos(a)))
    for i in range(k):
        for j in range(n): fs.append((i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n))
    return objet(nom,vs,fs,mat)
def poing(mats,centre=-.0205):
    acier,or_,email,cuir,gemme=mats; O=[]; pas=.0212; R=.0098
    for i in range(4):
        z=centre+pas*(1.5-i); e=(1.0,1.04,1.0,.90)[i]; P=[(x*(.96+.04*e),y*e,z) for x,y in DOIGT]
        O.append(tube('g_gant',[V(P[0])+V((-.0,.012,0))]+[V(p) for p in P],R*.90*e,cuir,res=5))
        for q in range(4): O.append(boule('g_art',P[q],R*(.98 if q else 1.05)*e,cuir))
        for q in range(3):
            a,b=V(P[q]),V(P[q+1]); m=(a+b)/2; O.append(coque('g_plate',a.lerp(b,.04),a.lerp(b,.90),(m.x,m.y,0),R*1.16*e,R*1.02*e,acier))
        a,b=V(P[2]),V(P[3]); O.append(boule('g_bout',b,R*1.12*e,acier))
        O.append(boule('g_jointure',(P[0][0]-.0035,P[0][1]-.001,z),R*.80*e,or_,(1,1,.95)))
    # paume et dos de la main
    zc=centre; vs=[];fs=[];n=36;k=14
    for i in range(k):
        t=i/(k-1); y=-.012+.100*t; ax=.0135-.001*t; az=.0445-.010*t; cx=-.0255-.0065*t; cz=zc+.012*t
        for j in range(n):
            q=tau*j/n; c_,s_=cos(q),sin(q); vs.append((cx+ax*math.copysign(abs(c_)**.7,c_),y,cz+az*math.copysign(abs(s_)**.7,s_)))
    for i in range(k-1):
        for j in range(n): fs.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    fs+=[tuple(range(n-1,-1,-1)),tuple(range((k-1)*n,k*n))]; O.append(objet('g_paume',vs,fs,cuir))
    for q,(y0,y1,h) in enumerate([(-.004,.030,.0),(.022,.056,.0012),(.048,.086,.0024)]):   # trois lames qui se recouvrent
        vs=[];fs=[];nn=26;kk=8
        for i in range(kk):
            t=i/(kk-1); y=y0+(y1-y0)*t; tt=(y+.012)/.1; az=.0480-.010*tt; cx=-.0262-.0065*tt; cz=zc+.012*tt
            for j in range(nn):
                a=math.radians(-104+208*j/(nn-1)); vs.append((cx-(.0172+h+.0018*sin(pi*t))*max(cos(a),-.3)**1 if cos(a)>0 else cx-(.0172+h)*cos(a),y,cz+az*sin(a)))
        for i in range(kk-1):
            for j in range(nn-1): fs.append((i*nn+j,(i+1)*nn+j,(i+1)*nn+j+1,i*nn+j+1))
        o=objet('g_dos',vs,fs,acier); m=o.modifiers.new('e','SOLIDIFY'); m.thickness=.0022; m.offset=0; b=o.modifiers.new('b','BEVEL'); b.width=.0006; b.segments=2; O.append(o)
        O.append(tube('g_lisere',[vs[j] for j in range(nn)],.0016,or_,res=2))
    # pouce replié par-dessus l'index
    T=[(-.012,.050,zc+.028),(.012,.034,zc+.040),(.032,.012,zc+.036),(.036,-.012,zc+.026)]
    O.append(tube('g_pouce',[V(p) for p in T],.0098,cuir,res=5)); 
    for p in T: O.append(boule('g_art',p,.0102,cuir))
    for q in range(3):
        a,b=V(T[q]),V(T[q+1]); m=(a+b)/2; O.append(coque('g_plate',a.lerp(b,.05),a.lerp(b,.92),(m.x+.004,m.y,.012),.0118,.0106,acier))
    O.append(boule('g_bout',T[3],.0114,acier)); return O
def manchette(mats,poignet,coude):   # évasée, du poignet vers le coude (repère monde)
    acier,or_,*_r,=mats; cuir=mats[3]; a=(coude-poignet).normalized(); q=a.to_track_quat('Y','Z').to_matrix().to_4x4(); O=[]
    prof=[(.0365,-.030),(.0375,-.018),(.0400,.0),(.0460,.030),(.0540,.062),(.0580,.078),(.0565,.0785),(.0520,.062),(.0440,.030),(.0380,.0)]
    O.append(tour('m_corps',prof,acier,64)); O.append(tour('m_bord',[(.0560,.074),(.0595,.0745),(.0612,.078),(.0595,.0815),(.0560,.0818)],or_,64)); O.append(tour('m_filet',[(.0372,-.006),(.0412,-.005),(.0424,-.001),(.0412,.003),(.0372,.004)],or_,64)); O.append(tour('m_fond',[(.0005,-.026),(.036,-.026),(.0365,.0),(.043,.040)],cuir,48))
    Mx=M.Translation(poignet)@q
    for o in O: o.matrix_world=Mx
    return O
def lie(O,arm,os_):
    bpy.context.view_layer.update()
    for o in O:
        mw=o.matrix_world.copy(); o.parent=arm; o.parent_type='BONE'; o.parent_bone=os_; bpy.context.view_layer.update(); o.matrix_world=mw
def coupe_mains(co,arm):
    me=co.data; g={v.index:v.name for v in co.vertex_groups}; F=('pouce','index','majeur','annulaire','auriculaire'); sup=set()
    for v in me.vertices:
        w=sum(x.weight for x in v.groups if g[x.group].startswith(F) or g[x.group] in('RightHand','LeftHand')); 
        if w>.22: sup.add(v.index); continue
        for c in('Left','Right'):   # restes de poignet au-delà de la manchette
            H=arm.data.bones[c+'Hand'].head_local; E=arm.data.bones[c+'LowerArm'].head_local; a=(H-E); q=(co.matrix_world@v.co-arm.matrix_world@E); u=q.dot(a)/a.length
            if q.length<a.length*1.9 and u>a.length-.074 and (q-a.normalized()*u).length<.13 and abs(v.co.x)>.40: sup.add(v.index)
    bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.verts[i] for i in sup],context='VERTS'); bm.to_mesh(me); bm.free(); print('mains retirées',len(sup),'points')
def gantelets(arm,co,mats,Mep,Mbo):
    W_=arm.matrix_world; P=lambda n:(W_@arm.pose.bones[n].head).copy()
    O=poing(mats); 
    for o in O: o.matrix_world=Mep@o.matrix_world
    lie(O,arm,'RightHand'); 
    wd=Mep@V((-.031,.088,-.008)); lie(manchette(mats,wd,P('RightLowerArm')),arm,'RightLowerArm' if False else 'RightHand')
    # main gauche : miroir, sur une poignée derrière le bouclier
    w=P('LeftHand'); f=(w-P('LeftLowerArm')).normalized(); n=(Mbo.to_3x3()@V((0,1,0))).normalized(); n=(n-f*n.dot(f)).normalized(); up=n.cross(f).normalized(); print('GAUCHE pouce vers',[round(x,2) for x in up],'poignet',[round(x,3) for x in w],'dans bouclier',[round(x,3) for x in Mbo.inverted()@w])
    R3=M((n,-f,up)).transposed().to_4x4(); Mg=M.Translation(w+f*.088-n*(-.031)*0+n*.031)@R3; O=poing(mats)+[tube('b_poignee',[(0,0,z) for z in np.linspace(-.085,.055,12)],.0115,mats[3])]
    for o in O:
        o.matrix_world=Mg@o.matrix_world
    Mi=Mbo.inverted()
    for z in(-.078,.048):
        a=Mi@(Mg@V((0,0,z))); r=(a.x**2+a.z**2)**.5; k=min(1,.205/r); b=V((a.x*k,-.012,a.z*k)); t=tube('b_patte',[a.lerp(b,q/7)+V((0,0,0)) for q in range(8)],.0085,mats[1],res=3); t.matrix_world=Mbo; O.append(t); s_=boule('b_rivet',a,.0135,mats[1]); s_.matrix_world=Mbo; O.append(s_)
    lie(O,arm,'LeftHand'); lie(manchette(mats,w,P('LeftLowerArm')),arm,'LeftHand')
