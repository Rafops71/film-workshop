"""world2.py B out frames...   the toy world, nine scenes, on the film's clock (beats.json)"""
exec(open('lib.py').read())
X=[13*i for i in range(9)]; SETS=[]; HIDE=1e-4; b=B
def begin(): SETS.append(len(bpy.data.objects)); ORDER.append(set(bpy.data.objects))
ORDER=[]
sc=lambda o,s: setattr(o,'scale',(max(HIDE,s),)*3)
pop=lambda t,a,d=.7: back((t-a)/d); out=lambda t,a,d=.45: 1-r(t,a,d)
bc=mat('lil','8a7fb5',.4,coat=.3)
def tray(col,back_,s,x=0,label=None):
    o=empty((x,0,0)); box(col,4.0,2.3,.16,.12,(0,0,.10),par=o,axis=2,r2=.05); box(col,4.0,.16,1.05,.07,(0,1.08,.55),par=o); box(back_,4.0,.16,.62,.07,(0,-1.08,.34),par=o); box(col,.16,2.3,.85,.07,(-1.95,0,.45),par=o); box(col,.16,2.3,.85,.07,(1.95,0,.45),par=o); o.scale=(s,)*3
    if label: m,_=pic(label); box(wh,2.7,.08,.86,.12,(0,-1.22,.42),par=o,axis=1,r2=.02); quad(m,2.5,.706,(0,-1.268,.42),par=o)
    return o
def button(p,col=b1):
    bu=empty(); box(dk,2.5,.7,1.08,.3,(0,.12,0),par=bu,axis=1,r2=.08); cap=empty(par=bu); box(col,2.2,.5,.85,.26,par=cap,axis=1,r2=.08); m,_=pic(p,rough=.38,coat=.35); quad(m,1.6,.615,(0,-.256,0),par=cap); return bu,cap
def pointer():
    bm=bmesh.new(); a=[(0,0),(1.02,-.72),(.55,-.80),(.82,-1.36),(.58,-1.47),(.32,-.92),(0,-1.22)]; f=bm.faces.new([bm.verts.new((x,0,z)) for x,z in a]); ex=bmesh.ops.extrude_face_region(bm,geom=[f]); bmesh.ops.translate(bm,vec=(0,.2,0),verts=[v for v in ex['geom'] if isinstance(v,bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bmesh.ops.bevel(bm,geom=bm.edges[:],offset=.045,segments=3,affect='EDGES',profile=.5); me=bpy.data.meshes.new('ar'); bm.to_mesh(me); bm.free(); return add(me,dk)
def magnifier():
    g=empty(); torus(b1,.62,.10,rot=(math.pi/2,0,0),par=g); box(dk,.2,.2,1.15,.09,(.79,0,-.92),(0,-.62,0),g)
    m=bpy.data.materials.new('gl'); m.use_nodes=True; nt=m.node_tree; ou=nt.nodes['Material Output']; a=nt.nodes.new('ShaderNodeBsdfTransparent'); c=nt.nodes.new('ShaderNodeBsdfGlossy'); c.inputs['Roughness'].default_value=.05; mx=nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.10; nt.links.new(a.outputs[0],mx.inputs[1]); nt.links.new(c.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],ou.inputs[0]); lathe(m,[(0,0),(.6,0)],rot=(math.pi/2,0,0),par=g); return g
def swap(node,p): node.image=img(f'cards/{p}.png')
def press(t,a): return r(t,a-.12,.12)*(1-r(t,a+.12,.25))
# ---- 0 four places become one
begin(); cols=[b1,te,bc,co]; tr4=[tray(cols[i],b3,.50,label=f'cards/l{i}.png') for i in range(4)]; big=tray(b1,b2,1.0); random.seed(7)
EN=[(env(cols[i%4],1.0),i%4,i//4,random.uniform(-.7,.7),random.uniform(-.25,.25),random.uniform(-.35,.35)) for i in range(8)]
def s0(t):
    X4=[-3.75,-1.25,1.25,3.75]; at=[b['work'],b['family'],b['bills'],b['hol']]; g=r(t,b['now']-.1,1.0)
    for i,o in enumerate(tr4): sc(o,.50*pop(t,-.3+i*.12)*(1-r(t,b['now']+.5,.6))); o.location=(X4[i],-.2-.0*g,.75*math.sin(math.pi*min(1,max(0,0)))+.03*math.sin(t*1.4+i*1.7)+.35)
    sc(big,pop(t,b['now']+.25,.9)); 
    for n,(o,i,j,x,y,a) in enumerate(EN):
        u=cl((t-at[i]+.75-j*.55)/.8); v=E(u); q=cl((t-b['now']-.25-n*.12)/1.25); w=E(q); z0=.62+j*.10; p=V((X4[i],-.2,L(5.2,z0,v))); e=V((x,y,.32+n*.105)); m=p.lerp(e,w); m.z+=math.sin(math.pi*w)*2.6; o.location=m; o.rotation_euler=(L(L(.3,-math.pi/2,v),-math.pi/2,w)+math.sin(math.pi*w)*1.2,0,L(.12,a,w)+(1-v)*1.0); sc(o,L(.92,1.15,w)*min(1,u*6))
# ---- 1 ask
begin(); MC=[(card(f'cards/m{i}.png',1.9,.95)[0],X[1]+(i%3-1)*2.35,2.95-(i//3)*1.28) for i in range(9)]; qc,qx=card('cards/q0.png',5.4,.844); mg=magnifier()
def s1(t):
    t1=T[1]; fl=lambda i,s=1.:math.sin(t*1.5*s+i*1.9); ql=29; n=int(cl((t-b['ask'])/(b['askend']-b['ask']))*ql); swap(qx,f'q{n}'); sc(qc,pop(t,t1+.1)); qc.location=(X[1],-.1,4.02+.03*fl(1)); h=r(t,b['enter']+.2,.9)
    for i,(o,x,z) in enumerate(MC):
        s=pop(t,t1-.1+i*.07); hit=i in(0,5); x1=X[1]+(-1.65 if i==0 else 1.65); hh=h if hit else 0
        o.location=(L(x,x1,hh),(-1.5*h if hit else 1.6*h)+.03*fl(i),L(z,2.25,hh)-(0 if hit else .5*h)); sc(o,s*(1+.32*h if hit else 1-.45*h)); o.rotation_euler=(0,0,.03*fl(i,.7))
    a=(t-t1-1.)*.52; mg.location=(X[1]+2.1*math.sin(a*2.1-1.2),-.85-1.4*h,2.1+1.1*math.cos(a*1.7)-1.2*h+.3); sc(mg,pop(t,t1+.9)*(1-r(t,b['enter']+.2,.5)))
# ---- 2 long conversation
begin(); PI_=[card(f'cards/m{[7,2,1,7,2,7,1,2][i]}.png',2.3,1.15)[0] for i in range(8)]; su,sux=card('cards/s0.png',3.3,2.64); ca=empty(); box(co,1.62,.34,1.62,.18,par=ca,axis=1,r2=.05); quad(pic('cards/c0.png')[0],1.36,1.36,(0,-.175,-.02),par=ca); [box(dk,.1,.12,.32,.045,(x,-.05,.82),par=ca) for x in(-.4,.4)]
tk=empty(); lathe(te,[(0,0),(.36,0),(.42,.05),(.42,.11),(.36,.16),(0,.16)],rot=(math.pi/2,0,0),par=tk); box(wh,.11,.1,.30,.04,(-.12,-.18,-.06),(0,-.75,0),tk); box(wh,.11,.1,.50,.04,(.08,-.18,.03),(0,.62,0),tk)
def s2(t):
    t2=T[2]; fl=lambda i,s=1.:math.sin(t*1.5*s+i*1.9); f=b['sum']+.5; k=r(t,f,.9); sm=pop(t,f+.7)
    for i,o in enumerate(PI_): w=.10*math.sin(t*1.6-i*.55)*(1-k); o.location=(X[2]+(i-3.5)*.48*(1-k),i*.55*(1-k),1.0+i*.36*(1-k)+.9*k+w); o.rotation_euler=(-.10*(1-k),0,.22*(1-k)+k*1.6); sc(o,pop(t,t2+.0+i*.16,.6)*(1-r(t,f+.6,.35)))
    sc(su,sm); mt=r(t,b['meet']-.4,.9); su.location=(X[2]-1.05*mt,-.4,1.95+.03*fl(2)); su.rotation_euler=(0,0,(1-cl(sm))*-1.6+.05*fl(3,.6)-.10*mt); swap(sux,f's{int(cl((t-b["lines"]+.3)/1.7)*3)}')
    sc(ca,1.12*pop(t,b['meet'])); ca.location=(X[2]+1.95,-.7,1.75+.05*fl(4)); ca.rotation_euler=(0,.05*fl(5),-.28+.06*fl(1,.8)+(1-r(t,b['meet'],.9))*2.5); sc(tk,pop(t,b['save']+.1,.5)); tk.location=(X[2]+2.72,-1.15,2.55+.05*fl(4)); tk.rotation_euler=(0,0,-.2)
# ---- 3 another language: the page turns round
begin(); fr0,_=card('cards/f0.png',2.9,2.985); fr1=empty(par=fr0,rot=(0,0,math.pi)); quad(pic('cards/f1.png')[0],2.9,2.985,(0,-.05,0),par=fr1); gb=empty(); 
def ball(m,R_,par,loc=(0,0,0)): return lathe(m,[(R_*math.sin(a/24*math.pi),-R_*math.cos(a/24*math.pi)) for a in range(25)],loc,par=par)
ball(b2,.95,gb); [torus(wh,.955,.028,rot=(math.pi/2,0,a),par=gb) for a in(0,math.pi/3,2*math.pi/3)]; [torus(wh,.955*math.cos(a),.028,(0,0,.955*math.sin(a)),par=gb) for a in(-.6,0,.6)]; gs=empty(); torus(dk,1.18,.055,rot=(math.pi/2,0,0),par=gs); lathe(b1,[(0,0),(.62,0),(.68,.05),(.68,.12),(.5,.2),(0,.22)],(0,0,-1.55),par=gs); lathe(dk,[(0,0),(.08,0),(.08,.3),(0,.3)],(0,0,-1.42),par=gs)
def s3(t):
    t3=T[3]; fl=lambda i,s=1.:math.sin(t*1.5*s+i*1.9); f=r(t,b['tr']+.2,1.1); sc(fr0,pop(t,t3+.1)); fr0.location=(X[3]+1.1,-.3-.6*math.sin(math.pi*f),1.95+.03*fl(1)+.25*math.sin(math.pi*f)); fr0.rotation_euler=(0,0,-.14+math.pi*f+.04*fl(2,.6))
    s=pop(t,t3+.25); sc(gb,s); sc(gs,s); gb.location=(X[3]-2.1,0,1.62); gs.location=(X[3]-2.1,0,1.62); gb.rotation_euler=(.38,0,t*.7+f*4)
# ---- 4 speak
begin(); mi=empty((X[4]-1.9,0,0)); lathe(b1,[(0,0),(.62,0),(.70,.05),(.70,.12),(.60,.19),(0,.20)],par=mi); lathe(dk,[(0,.1),(.07,.1),(.07,1.1),(0,1.1)],par=mi); torus(dk,.56,.06,(0,0,1.72),(math.pi/2,0,0),mi); hd=empty((0,0,1.95),par=mi); lathe(wh,[(0,-.62)]+[(.42*math.sin(a/10*math.pi/2),-.20-.42*math.cos(a/10*math.pi/2)) for a in range(1,11)]+[(.42,.42)]+[(.42*math.cos(a/10*math.pi/2),.42+.42*math.sin(a/10*math.pi/2)) for a in range(1,11)],par=hd); [torus(b2,.425,.022,(0,0,z),par=hd) for z in(.08,.2,.32,.44,.56)]; torus(co,.43,.045,(0,0,-.10),par=hd)
RG=[torus(b2,1,.030,rot=(math.pi/2,0,0)) for _ in range(4)]; le,lex=card('cards/d0.png',2.35,2.79); DN=sorted(int(f[1:-4]) for f in os.listdir('cards') if f[0]=='d')
def s4(t):
    t4=T[4]; fl=lambda i,s=1.:math.sin(t*1.5*s+i*1.9); talk=r(t,b['say']+.2,.4)*(1-r(t,b['wr']+.1,.5)); k=1+.035*talk*abs(math.sin(t*11)); hd.scale=(k,k,1+.05*talk*abs(math.sin(t*8.3))); hd.rotation_euler=(0,.05*fl(2),.1*fl(3,.7)); sc(mi,pop(t,t4))
    for i,o in enumerate(RG): q=(t*.75+i/4)%1; s=(.55+q*1.9)*(talk>.02); o.location=(X[4]-1.9,.25,1.95); o.scale=(max(HIDE,s),max(HIDE,s),max(HIDE,talk*math.sin(math.pi*q)*1.3))
    sc(le,pop(t,t4+.2)); le.location=(X[4]+1.35,-.2,1.85+.03*fl(6)); le.rotation_euler=(0,0,-.16+.04*fl(1,.6)); swap(lex,f"d{DN[int(cl((t-b['words'])/(b['wre']-b['words']))*(len(DN)-1))]}")
# ---- 5 the tone
begin(); rl,rx=card('cards/r0.png',2.9,2.985); CH=[]
for i in range(3): o,x=card(f'cards/g{2*i}.png',2.05,.668); CH.append((o,x))
ar5=pointer(); e5=env(co,1.35)
def s5(t):
    t5=T[5]; fl=lambda i,s=1.:math.sin(t*1.5*s+i*1.9); ts=[b['t1'],b['t2'],b['t3']]; k=sum(t>=x for x in ts)-1; go=b['send']+.1; fo=r(t,go,.5)
    swap(rx,'r'+str(3 if t>b['chg']+.3 else max(0,k))); sc(rl,pop(t,b['sug']-.1)*(1-fo)); tw=sum(math.exp(-((t-x-.05)/.11)**2) for x in ts[1:]); rl.location=(X[5]-1.45,-.2,1.95+.03*fl(1)); rl.rotation_euler=(0,0,.12+.05*fl(2,.6)+fo*1.5+.55*tw)
    for i,(o,x) in enumerate(CH): on=i==k; pr=press(t,ts[i]); swap(x,f'g{2*i+int(on)}'); sc(o,pop(t,t5+.3+i*.18)*(1+.10*(on*r(t,ts[i],.2))-.10*pr)); o.location=(X[5]+1.9,-.2+.16*pr,3.0-i*1.02+.02*fl(i)); o.rotation_euler=(0,0,-.16)
    zs=[2.95,1.93,.91]; a=E((t-ts[0]+1.1)/1.0); z=L(L(-.9,zs[0],a),zs[1],E((t-ts[0]-.12)/.5)); z=L(z,zs[2],E((t-ts[1]-.2)/.65)); aw=r(t,b['chg'],.8); ar5.location=(X[5]+L(4.6,2.35,a)+aw*3,-1.0+.16*sum(press(t,x) for x in ts),z-.05-aw); sc(ar5,.62*min(1,a*5)); ar5.rotation_euler=(0,0,-.14)
    fly=E((t-go-.4)/2.2); sc(e5,1.35*pop(t,go+.2,.5)); e5.location=(X[5]-1.45+fly*4.5,-.3-fly,1.95+fly*4.2+.25*math.sin(fly*math.pi)); e5.rotation_euler=(.1*fly,-.45*math.sin(fly*math.pi)-.15*fly,-.3*fly)
# ---- 6 the scanned invoice
begin(); ST=[box(mat(f'pp{i}',['f6f2e6','ffffff','eef3f8','fbf8f0','f3efe4','ffffff'][i],.7),2.55,.05,3.1,.05) for i in range(6)]; iv,_=card('cards/i0.png',2.6,3.194,m=.02,th=.06); aq,aqx=card('cards/a0.png',4.4,.6875); m6=magnifier(); hl=empty(); [box(co,.92,.06,.055,.02,(0,0,z),par=hl) for z in(-.19,.19)]; [box(co,.055,.06,.43,.02,(x,0,0),par=hl) for x in(-.46,.46)]
def s6(t):
    t6=T[6]; fl=lambda i,s=1.:math.sin(t*1.5*s+i*1.9); f=r(t,b['look']-.4,1.1); random.seed(3)
    for i,o in enumerate(ST): a=random.uniform(-.22,.22); s=pop(t,t6+i*.13); sc(o,s); o.location=(X[6]-.2+a*1.5+(i-2.5)*.16+(i-2.5)*.5*f,.35+i*.18+.6*f,1.62+.02*fl(i)); o.rotation_euler=(0,a*.8,.05*fl(i,.5))
    s=pop(t,t6+.75); sc(iv,s*(1+.12*f)); iv.location=(X[6]+.05*(1-f),-.0-1.1*f,1.7+.03*fl(1)); iv.rotation_euler=(0,.10*(1-f)-.02,.04*fl(2,.6)-.05*f)
    sc(aq,pop(t,b['amt']-.7)); aq.location=(X[6],-.6,4.05+.03*fl(3)); swap(aqx,f"a{int(cl((t-b['amt'])/.9)*6)}")
    g=r(t,b['look'],2.6); hx,hz=X[6]+.86,1.46; m6.location=(L(X[6]-1.6,hx-.02,g)+.7*math.sin(g*9)*(1-g),-1.75,L(3.2,hz,g)); w=r(t,b['scan']-.1,.6); sc(m6,1.05*pop(t,b['look']-.3)*(1-r(t,b['scan']+.05,.5))); sc(hl,1.12*pop(t,b['scan']+.15)*(1+.03*math.sin(t*6))); hl.location=(hx,-1.27,hz+.03*fl(1)); hl.rotation_euler=(0,-.02,.04*fl(2,.6)-.05)
# ---- 7 snooze, later, reminder, undo
begin(); ck=empty((X[7]-1.9,0,2.05)); lathe(b1,[(0,0),(1.22,0),(1.36,.08),(1.36,.30),(1.24,.38),(1.18,.30),(0,.30)],rot=(math.pi/2,0,0),par=ck); lathe(wh,[(0,.31),(1.17,.31)],rot=(math.pi/2,0,0),par=ck); [box(dk,.07,.04,.20 if i%3==0 else .11,.02,(1.0*math.sin(i*math.pi/6),-.33,1.0*math.cos(i*math.pi/6)),(0,i*math.pi/6,0),ck) for i in range(12)]; hh=empty((0,-.37,0),par=ck); box(dk,.11,.05,.62,.04,(0,0,.25),par=hh); mh=empty((0,-.43,0),par=ck); box(b1,.08,.05,.92,.03,(0,0,.38),par=mh); lathe(co,[(0,0),(.09,0),(.09,.12),(0,.12)],(0,-.36,0),(math.pi/2,0,0),ck); [lathe(b2,[(0,0),(.30,0),(.24,.18),(.10,.27),(0,.28)],(x,-.15,1.28),(0,a,0),ck) for x,a in((-.72,-.5),(.72,.5))]
z7=env(te,1.45); l7,_=card('cards/w0.png',2.0,.565); be=empty(); lathe(mat('gold','f0b95b',.3,coat=.5),[(0,.95),(.10,.95),(.16,.88),(.36,.72),(.44,.40),(.52,.10),(.68,-.06),(.70,-.14),(.62,-.16),(0,-.10)],par=be); ball(co,.15,be,(0,0,-.22)); torus(dk,.12,.04,(0,0,1.05),(math.pi/2,0,0),be); n7,_=card('cards/w1.png',2.0,.565); u7,uc=button('cards/u0.png'); ar7=pointer()
def s7(t):
    t7=T[7]; fl=lambda i,s=1.:math.sin(t*1.5*s+i*1.9); fast=r(t,b['snz'],1.6)*9+r(t,b['later']-.4,1.2)*7; sc(ck,pop(t,t7)); an=t*.35+fast; mh.rotation_euler=(0,an,0); hh.rotation_euler=(0,an/12+1,0); ck.rotation_euler=(0,.03*fl(1),.12)
    aw=r(t,b['snz'],1.0)*(1-r(t,b['back'],.9)); go=r(t,b['soon']-.35,1.5); un=r(t,b['undo']+.1,1.1); g=go*(1-un); sc(z7,1.45*pop(t,t7+.35)*(1-.78*aw)); z7.location=(X[7]+1.6-3.5*aw+g*2.6,-.4+1.5*aw,1.95+.04*fl(2)+1.3*math.sin(math.pi*aw)+g*2.7); z7.rotation_euler=(0,-.35*g+.15*math.sin(aw*math.pi),-.12+aw*2*math.pi)
    a=pop(t,b['later']-.2)*out(t,b['rem']+.1); sc(l7,a); l7.location=(X[7]+1.6,-1.0,.72); l7.rotation_euler=(0,0,-.12)
    v=pop(t,b['rem']-.1)*out(t,b['soon']-.7); sw=math.exp(-max(0,t-b['rem']-.2)*.7); sc(be,1.05*v); be.location=(X[7]+3.35,-1.1,3.15); be.rotation_euler=(0,.5*math.sin((t-b['rem'])*13)*sw,0); sc(n7,v); n7.location=(X[7]+1.6,-1.0,.72); n7.rotation_euler=(0,0,-.12)
    sc(u7,pop(t,b['soon']-.1)); u7.location=(X[7]+1.6,-.9,.85); u7.rotation_euler=(0,0,-.12); pr=press(t,b['undo']); uc.location=(0,-.22+.17*pr,0); ap=E((t-b['undo']+1.15)/1.0); q=r(t,b['undo']+.5,.8); ar7.location=(X[7]+L(4.8,1.9,ap)+3*q,-1.75+.17*pr,L(-.7,.92,ap)-q); sc(ar7,.66*min(1,ap*5)); ar7.rotation_euler=(0,0,-.14)
# ---- 8 on your own computer
begin(); lp=empty((X[8],0,0)); box(mat('alu','c9d6e2',.35,.3),4.6,3.0,.20,.22,(0,-.5,.12),par=lp,axis=2,r2=.06); box(dk,3.9,1.35,.03,.10,(0,-.25,.225),par=lp,axis=2,r2=.01); [box(b3,.30,.20,.05,.05,(-1.71+i*.38,.20-j*.29,.255),par=lp,seg=2) for i in range(10) for j in range(4)]; box(b2,1.1,.62,.02,.08,(0,-1.42,.228),par=lp,axis=2,r2=.006); ld=empty((0,.95,.22),(-.22,0,0),lp); box(b1,4.6,.16,2.95,.20,(0,.05,1.48),par=ld,axis=1,r2=.05); sm8,_=pic('scr8.jpg',rough=.35); box(dk,4.35,.04,2.72,.14,(0,-.05,1.48),par=ld,axis=1,r2=.012); quad(sm8,4.1,2.5625,(0,-.078,1.48),par=ld)
E8=[(env(cols[i%4],.85),random.uniform(-1.4,1.4)) for i in range(7)]
def arc(m,R0,r0,par,loc):
    bm=bmesh.new(); g=[]; N_=20
    for i in range(N_+1):
        a=math.pi/4+math.pi/2*i/N_; g.append([bm.verts.new(((R0+r0*math.cos(q/10*math.tau))*math.cos(a),r0*math.sin(q/10*math.tau),(R0+r0*math.cos(q/10*math.tau))*math.sin(a))) for q in range(10)])
    for i in range(N_):
        for q in range(10): bm.faces.new((g[i][q],g[i+1][q],g[i+1][(q+1)%10],g[i][(q+1)%10]))
    bm.faces.new(g[0]); bm.faces.new(g[-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new('arc'); bm.to_mesh(me); bm.free(); return add(me,m,par,loc)
wf=empty(); ball(b1,.11,wf); [arc(b1,q,.075,wf,(0,0,0)) for q in(.36,.64,.92)]; bar=box(co,.13,.16,1.5,.06,(0,-.16,.42),(0,-.72,0),wf); wl,_=card('cards/w2.png',1.75,.4946); en,_=card('cards/e0.png',6.6,1.168)
def s8(t):
    t8=T[8]; fl=lambda i,s=1.:math.sin(t*1.5*s+i*1.9); sc(lp,.98*pop(t,t8+.0,.9)); ld.rotation_euler=(L(1.35,-.22,r(t,t8+.35,1.0)),0,0); f=r(t,b['simple']-.35,.9)
    for i,(o,x) in enumerate(E8): u=cl((t-b['own']+1.1-i*.26)/1.1); v=E(u); o.location=(X[8]+x*(1-v),L(-2.6,-.15,v),L(5.6,1.5,v)); o.rotation_euler=(-.2*v,(1-v)*x,x*(1-v)); sc(o,.85*min(1,u*6)*(1-r(t,b['own']-1.1+i*.26+.85,.25)))
    s=pop(t,b['net']-.3)*(1-f); sc(wf,.95*s); wf.location=(X[8]+3.0,-.4,2.55+.04*fl(1)); bar.scale=(1,1,max(HIDE,r(t,b['net']+.25,.35))); sc(wl,s); wl.location=(X[8]+3.0,-.5,1.95+.04*fl(1)); wl.rotation_euler=(0,0,-.14)
    sc(en,pop(t,b['simple']-.1,.8)); en.location=(X[8],-1.2,4.25+.03*fl(2)); en.rotation_euler=(-.05,0,0)
ORDER.append(set(bpy.data.objects)); OBJ=[ORDER[i+1]-ORDER[i] for i in range(9)]
kl=[area((-5,-6,8),(0,0,1.5),5,5,760,(1,.97,.93)),area((6,-5,4),(0,0,1.5),4,4,170,(.85,.93,1)),area((2,5,8),(0,0,1.5),5,3,200)]; base=[o.location.copy() for o in kl]; world((.90,.94,.98),.42)
VIEW=[(9.7,1.45),(11.6,2.35),(9.9,1.95),(9.6,1.8),(9.4,1.75),(10.2,1.95),(10.6,2.2),(10.4,2.0),(10.8,2.0)]; K=[]
for i,(d,z) in enumerate(VIEW):
    a,e=T[i]+(0 if i==0 else .75),T[i+1]-(.45 if i<8 else 0); m=(a+e)/2; K+=[(a,(X[i]-.9,-d,2.9),(X[i],0,z),42),(m,(X[i]+.1,-d+.75,2.55),(X[i],0,z-.03),42)]+([(e,(X[i]+.9,-d+.2,2.6),(X[i]+.05,0,z),42)] if i<8 else [(b['simple'],(X[i]+.6,-d+.3,2.6),(X[i],0,2.1),42),(e+.5,(X[i],-12.6,2.9),(X[i],0,2.55),42)])
def path(K,t):
    # smooth, but it can never swing past a framing (monotone cubic)
    import numpy as np
    ts=[k[0] for k in K]; Y=np.array([[*k[1],*k[2],k[3]] for k in K],float); i=max(0,min(len(K)-2,sum(x<=t for x in ts)-1))
    def slope(j): return (Y[j+1]-Y[j])/(ts[j+1]-ts[j])
    def tan(j):
        if j==0: return slope(0)
        if j==len(K)-1: return slope(j-1)
        a,c=slope(j-1),slope(j); return np.where(a*c>0,2*a*c/np.where(a*c>0,a+c,1),0)
    h=ts[i+1]-ts[i]; u=cl((t-ts[i])/h); v=(2*u**3-3*u*u+1)*Y[i]+(u**3-2*u*u+u)*h*tan(i)+(3*u*u-2*u**3)*Y[i+1]+(u**3-u*u)*h*tan(i+1)
    return v[:3],v[3:6],float(v[6])
SC=[s0,s1,s2,s3,s4,s5,s6,s7,s8]; SHOWN=[None]*9
def pose(t):
    p,q,l=path(K,t); look(p,q,l); [setattr(o,'location',c+V((q[0],0,0))) for o,c in zip(kl,base)]
    for i in range(9):
        on=abs(X[i]-q[0])<11.5
        if on: SC[i](t)
        if on!=SHOWN[i]:
            for o in OBJ[i]: o.hide_render=not on
            SHOWN[i]=on
import time
for f in FR:
    s=time.time(); pose(f/FPS); R.filepath=os.path.abspath(f'{OUT}/{f:04d}.jpg'); bpy.ops.render.render(write_still=True); print('FRAME',f,round(time.time()-s,1),flush=True)
