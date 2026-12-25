"""world.py A|B out frames...   A = laptop on a bright desk, B = toy world. Metres; every pose is a plain function of time."""
import bpy,bmesh,sys,os,math,random
from mathutils import Vector as V,Matrix
W,OUT=sys.argv[1:3]; FR=[int(x) for x in sys.argv[3:]]; FPS=24; T=[0,4.6,9,16,21.2,28]
W_,H_,SPP=[int(x) for x in os.environ.get('SIZE','640,360,8').split(',')]; os.makedirs(OUT,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; R=S.render
R.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.samples=SPP; S.cycles.use_denoising=True; S.cycles.max_bounces=4; S.cycles.diffuse_bounces=2; S.cycles.glossy_bounces=2; S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=.05; S.cycles.caustics_reflective=S.cycles.caustics_refractive=False
R.use_persistent_data=True; R.resolution_x,R.resolution_y=W_,H_; R.image_settings.file_format='JPEG'; R.image_settings.quality=94; S.view_settings.view_transform='AgX' if W=='A' else 'Standard'
S.view_settings.exposure=.42 if W=='A' else .17
if W=='A': S.view_settings.look='AgX - Medium High Contrast'
cl=lambda x:min(1,max(0,x)); E=lambda x:(lambda x:x*x*x*(x*(6*x-15)+10))(cl(x)); r=lambda t,a,d:E((t-a)/d); L=lambda a,b,u:a+(b-a)*u
def back(x): x=cl(x); return 1+2.2*(x-1)**3+1.2*(x-1)**2   # small overshoot
def hexc(h): return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 if int(h[i:i+2],16)>10 else int(h[i:i+2],16)/255/12.92 for i in(0,2,4))+(1,)
def mat(n,c,rough=.5,metal=0,coat=0,sss=0,emit=0,noise=0,sc=40):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; c=hexc(c) if isinstance(c,str) else c
    b.inputs['Base Color'].default_value=c; b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Coat Weight'].default_value=coat
    if sss: b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(.1,.1,.1)
    if emit: b.inputs['Emission Color'].default_value=c; b.inputs['Emission Strength'].default_value=emit
    if noise:
        x=t.nodes.new('ShaderNodeTexNoise'); x.inputs['Scale'].default_value=sc; x.inputs['Detail'].default_value=6; u=t.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value=noise; u.inputs['Distance'].default_value=.002; t.links.new(x.outputs[0],u.inputs['Height']); t.links.new(u.outputs[0],b.inputs['Normal'])
    return m
def add(me,m=None,par=None,loc=(0,0,0),rot=(0,0,0),smooth=True):
    o=bpy.data.objects.new('o',me); S.collection.objects.link(o); o.location=loc; o.rotation_euler=rot; o.parent=par
    if m: me.materials.append(m)
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    return o
def empty(loc=(0,0,0),rot=(0,0,0),par=None): o=bpy.data.objects.new('e',None); S.collection.objects.link(o); o.location=loc; o.rotation_euler=rot; o.parent=par; return o
def box(m,sx,sy,sz,r=.02,loc=(0,0,0),rot=(0,0,0),par=None,axis=None,seg=5,r2=None):
    """rounded box. axis: edges along this axis get the big radius r, the others r2"""
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=(sx,sy,sz),verts=bm.verts)
    if axis is not None: bmesh.ops.bevel(bm,geom=[e for e in bm.edges if abs((e.verts[0].co-e.verts[1].co)[axis])>1e-6],offset=r,segments=8,affect='EDGES',profile=.5); r=r2 or .01
    es=[e for e in bm.edges if len(e.link_faces)==2 and e.calc_face_angle()>.7]; bmesh.ops.bevel(bm,geom=es,offset=r,segments=seg if axis is None else 3,affect='EDGES',profile=.5)
    me=bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free(); return add(me,m,par,loc,rot)
def lathe(m,pr,loc=(0,0,0),rot=(0,0,0),par=None,n=64):
    bm=bmesh.new(); g=[[bm.verts.new((q*math.cos(i/n*math.tau),q*math.sin(i/n*math.tau),z)) for q,z in pr] for i in range(n)]
    for i in range(n):
        for j in range(len(pr)-1): bm.faces.new((g[i][j],g[(i+1)%n][j],g[(i+1)%n][j+1],g[i][j+1]))
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new('l'); bm.to_mesh(me); bm.free(); return add(me,m,par,loc,rot)
def torus(m,R0,r0,loc=(0,0,0),rot=(0,0,0),par=None): return lathe(m,[(R0+r0*math.cos(a/16*math.tau),r0*math.sin(a/16*math.tau)) for a in range(17)],loc,rot,par)
def quad(m,w,h,loc=(0,0,0),rot=(0,0,0),par=None):
    """picture facing -Y"""
    bm=bmesh.new(); uv=bm.loops.layers.uv.new('u'); f=bm.faces.new([bm.verts.new(c) for c in((-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2))])
    for l,c in zip(f.loops,((0,0),(1,0),(1,1),(0,1))): l[uv].uv=c
    me=bpy.data.meshes.new('q'); bm.to_mesh(me); bm.free(); return add(me,m,par,loc,rot,False)
IM={}
def img(p):
    if p not in IM: IM[p]=bpy.data.images.load(os.path.abspath(p))
    return IM[p]
def pic(p,emit=0,rough=.55,coat=0):
    m=bpy.data.materials.new('pic'); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; x=t.nodes.new('ShaderNodeTexImage'); x.image=img(p); x.extension='EXTEND'; b.inputs['Roughness'].default_value=rough; b.inputs['Coat Weight'].default_value=coat
    if emit: b.inputs['Base Color'].default_value=(.004,.004,.005,1); t.links.new(x.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=emit
    else: t.links.new(x.outputs[0],b.inputs['Base Color'])
    return m,x
def area(loc,to,sx,sy,e,c=(1,1,1)):
    l=bpy.data.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=e; l.color=c; o=bpy.data.objects.new('a',l); S.collection.objects.link(o); o.location=loc; o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False; return o
def world(c,s): w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=c if len(c)==4 else (*c,1); b.inputs[1].default_value=s
cd=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',cd); S.collection.objects.link(cam); S.camera=cam; cd.clip_start=.01
def look(p,to,lens,fs=None): cam.location=p; cam.rotation_euler=(V(to)-V(p)).to_track_quat('-Z','Y').to_euler(); cd.lens=lens; cd.dof.use_dof=bool(fs); cd.dof.focus_distance=(V(to)-V(p)).length; cd.dof.aperture_fstop=fs or 8
sys.path.insert(0,'.'); import campath; path=campath.path

if W=='A':
    alu=mat('alu',(.62,.64,.67,1),.32,1); dark=mat('dark',(.012,.012,.014,1),.35); keym=mat('key',(.022,.023,.026,1),.5); white=mat('cer','f4f6f8',.18,coat=.4); blue=mat('blue','6f93b5',.45); pap=mat('pap','f2efe8',.8); green=mat('leaf','5d8f63',.5); pot=mat('pot','c9d8e6',.6); wall=mat('wall','e6eef5',.9,noise=.15,sc=60); soil=mat('soil','3a2a20',.95); cof=mat('cof',(.035,.014,.006,1),.06)
    wood=bpy.data.materials.new('wood'); wood.use_nodes=True; t=wood.node_tree; b=t.nodes['Principled BSDF']; tc=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.2,16,16); no=t.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=2.2; no.inputs['Detail'].default_value=9; no.inputs['Distortion'].default_value=.6; rp=t.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].position=.3; rp.color_ramp.elements[1].position=.72; rp.color_ramp.elements[0].color=hexc('b98f62'); rp.color_ramp.elements[1].color=hexc('dcbd92')
    t.links.new(tc.outputs['Object'],mp.inputs[0]); t.links.new(mp.outputs[0],no.inputs['Vector']); t.links.new(no.outputs[0],rp.inputs[0]); t.links.new(rp.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.42
    box(wood,2.4,1.0,.04,.006,(0,.12,-.02)); box(wall,6,.1,4,.01,(0,1.35,.8)); box(mat('fl','a9b7c4',.7),6,5,.05,.01,(0,-.6,-.8))
    # laptop
    LW,LD=.330,.228; box(alu,LW,LD,.013,.012,(0,0,.0075),axis=2,r2=.0025); box(dark,LW*.9,.104,.001,.004,(0,.024,.0142),axis=2,r2=.0003); box(mat('pad',(.55,.57,.6,1),.35,1),.12,.072,.0008,.005,(0,-.068,.0142),axis=2,r2=.0003)
    for ri,(n,ex) in enumerate([(14,0),(14,.6),(14,.6),(13,.9),(12,1.4),(9,4.3)]):
        ws=[1.]*n
        if ri==5: ws[4]+=ex
        elif ex: ws[-1]+=ex
        w0=LW*.875; u=(w0-.003*(n-1))/sum(ws); x=-w0/2
        for q in ws: box(keym,u*q,.0145,.0018,.0008,(x+u*q/2,.068-ri*.0176,.0153),seg=2); x+=u*q+.003
    lid=empty((0,LD/2-.004,.013),(-math.radians(16),0,0)); box(alu,LW,.005,.214,.012,(0,.0026,.107),par=lid,axis=1,r2=.0018); box(dark,LW-.004,.0012,.210,.010,(0,-.0002,.107),par=lid,axis=1,r2=.0004)
    quad(mat('glass',(.004,.004,.005,1),.12),.312,.195,(0,-.0011,.1085),par=lid)
    # mug, plant, notebook, pencil
    c=(.29,.06,0); lathe(blue,[(0,0),(.034,0),(.040,.004),(.042,.02),(.042,.088),(.0405,.090),(.039,.088),(.038,.02),(.034,.008),(0,.007)],c); lathe(cof,[(0,.074),(.0385,.074)],c); torus(blue,.024,.0055,(c[0]+.046,c[1],.048),(math.pi/2,0,0))
    pl=(-.36,.27,0); lathe(pot,[(0,0),(.05,0),(.066,.10),(.068,.105),(.062,.105),(.058,.09),(0,.09)],pl); lathe(soil,[(0,.093),(.06,.093)],pl); random.seed(4)
    for i in range(26):
        a=i*2.4; ln=random.uniform(.13,.24); tilt=random.uniform(.25,.95); bm=bmesh.new(); prev=None
        for s in range(9):
            u=s/8; w=.021*math.sin(math.pi*min(1,u*.93+.07))**.8; z=ln*(u-.25*u*u*tilt); y=ln*tilt*u*u*.75; q=[bm.verts.new((-w,y,z+.004)),bm.verts.new((0,y,z)),bm.verts.new((w,y,z+.004))]
            if prev: bm.faces.new((prev[0],prev[1],q[1],q[0])); bm.faces.new((prev[1],prev[2],q[2],q[1]))
            prev=q
        me=bpy.data.meshes.new('lf'); bm.to_mesh(me); bm.free(); add(me,green,None,(pl[0],pl[1],.09),(0,0,a))
    nb=empty((-.30,-.06,0),(0,0,.22)); box(blue,.15,.21,.003,.006,(0,0,.002),par=nb,axis=2,r2=.001); box(pap,.144,.204,.010,.004,(0,0,.0088),par=nb,axis=2,r2=.0005); box(mat('nbt','eef3f8',.6),.15,.21,.003,.006,(0,0,.0155),par=nb,axis=2,r2=.001); lathe(mat('pc','e08a6d',.4),[(0,0),(.0038,0),(.0038,.12),(.001,.135),(0,.135)],(.0,-.06,.021),(-math.pi/2,0,.5),nb,8)
    # window light with the bars' shadow, soft room light
    fr=mat('fr','ffffff',.6); wx=-1.7; [box(fr,.05,.05,2.2,.004,(wx,y,1.0)) for y in(-.95,-.25,.45,1.15)]; [box(fr,.05,2.4,.05,.004,(wx,.1,z)) for z in(.35,1.0,1.65)]
    l=bpy.data.lights.new('sun','SUN'); l.energy=3.4; l.angle=.03; l.color=(1,.90,.76); o=bpy.data.objects.new('sun',l); S.collection.objects.link(o); o.rotation_euler=V((.86,.20,-.60)).to_track_quat('-Z','Y').to_euler(); area((-1.5,.1,1.1),(0,0,.1),2,1.4,16,(.86,.93,1)); area((1.2,-1.4,1.6),(0,.2,0),2,2,12,(1,.96,.9)); world((.80,.88,1),.35)
    def pose(t): p,q,l=path(campath.KA,t); look(p,q,l,4)
    def clean(): pass
else:
    wh=mat('wh','fbfcfe',.42,coat=.25); b1=mat('b1','5b7fa3',.38,coat=.35); b2=mat('b2','a9c2da',.42,coat=.25); b3=mat('b3','d3e0ec',.45,coat=.2); co=mat('co','e08a6d',.4,coat=.3); te=mat('te','4aa3a0',.4,coat=.3); dk=mat('dk','34495c',.4,coat=.3); acc=[b1,te,co]
    # endless powder floor that curves up into the wall
    bm=bmesh.new(); pr=[(-14,0),(3,0)]+[(3+4*math.sin(a/12*math.pi/2),4-4*math.cos(a/12*math.pi/2)) for a in range(1,13)]+[(7,16)]; g=[[bm.verts.new((x,y,z)) for y,z in pr] for x in(-30,80)]; [bm.faces.new((g[0][i],g[1][i],g[1][i+1],g[0][i+1])) for i in range(len(pr)-1)]; me=bpy.data.meshes.new('cyc'); bm.to_mesh(me); bm.free(); add(me,mat('cyc','bccfe2',.85))
    def card(p,w,h,par=None,rim=wh,th=.09,m=.09):
        o=empty(par=par); box(rim,w+m,th,h+m,.13,par=o,axis=1,r2=.03); mm,x=pic(p); quad(mm,w,h,(0,-th/2-.004,0),par=o); return o,x
    def env(c,s=1.):
        o=empty(); o.scale=(s,)*3; box(wh,1.5,.13,1.,.10,par=o,axis=1,r2=.035)
        bm=bmesh.new(); a=[(-.70,.46),(.70,.46),(.06,-.08),(-.06,-.08)]; v0=[bm.verts.new((x,-.068,z)) for x,z in a]; v1=[bm.verts.new((x*.985,-.105,z*.97+.004)) for x,z in a]; bm.faces.new(v1); [bm.faces.new((v0[i],v0[(i+1)%4],v1[(i+1)%4],v1[i])) for i in range(4)]; bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new('fl'); bm.to_mesh(me); bm.free(); add(me,b3,o,smooth=False)
        lathe(c,[(0,0),(.12,0),(.135,.012),(.135,.03),(.12,.042),(0,.042)],(0,-.10,-.06),(math.pi/2,0,0),o); return o
    X=[0,11,22,33,44]
    # 1 tray
    tr=empty((0,0,0)); box(b1,4.0,2.3,.16,.12,(0,0,.10),par=tr,axis=2,r2=.05); box(b1,4.0,.16,1.05,.07,(0,1.08,.55),par=tr); box(b2,4.0,.16,.62,.07,(0,-1.08,.34),par=tr); box(b1,.16,2.3,.85,.07,(-1.95,0,.45),par=tr); box(b1,.16,2.3,.85,.07,(1.95,0,.45),par=tr)
    random.seed(7); EN=[(env(acc[i%3],1.15),random.uniform(-.75,.75),random.uniform(-.25,.25),random.uniform(-.35,.35)) for i in range(9)]
    # 2 search wall
    MC=[]
    for i in range(9): c,_=card(f'cards/m{i}.png',1.9,.95); MC.append((c,X[1]+(i%3-1)*2.35,2.95-(i//3)*1.28))
    qc,qx=card('cards/q0.png',5.4,.844); mg=empty(); torus(b1,.62,.10,rot=(math.pi/2,0,0),par=mg); box(dk,.2,.2,1.15,.09,(.79,0,-.92),(0,-.62,0),mg)
    gl=bpy.data.materials.new('gl'); gl.use_nodes=True; nt=gl.node_tree; ou=nt.nodes['Material Output']; tr_=nt.nodes.new('ShaderNodeBsdfTransparent'); gs=nt.nodes.new('ShaderNodeBsdfGlossy'); gs.inputs['Roughness'].default_value=.05; mx=nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.10; nt.links.new(tr_.outputs[0],mx.inputs[1]); nt.links.new(gs.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],ou.inputs[0]); lathe(gl,[(0,0),(.6,0)],rot=(math.pi/2,0,0),par=mg)
    # 3 long conversation -> summary
    PI_=[card(f'cards/m{[7,2,1,7,2,7,1,2][i]}.png',2.3,1.15)[0] for i in range(8)]; su,sux=card('cards/s0.png',3.3,2.64); ca=empty(); box(co,1.62,.34,1.62,.18,par=ca,axis=1,r2=.05); mm,_=pic('cards/c0.png'); quad(mm,1.36,1.36,(0,-.175,-.02),par=ca); [box(dk,.1,.12,.32,.045,(x,-.05,.82),par=ca) for x in(-.4,.4)]
    # 4 microphone and letter
    mi=empty((X[3]-1.9,0,0)); lathe(b1,[(0,0),(.62,0),(.70,.05),(.70,.12),(.60,.19),(0,.20)],par=mi); lathe(dk,[(0,.1),(.07,.1),(.07,1.1),(0,1.1)],par=mi); torus(dk,.56,.06,(0,0,1.72),(math.pi/2,0,0),mi); hd=empty((0,0,1.95),par=mi); lathe(wh,[(0,-.62)]+[(.42*math.sin(a/10*math.pi/2),-.20-.42*math.cos(a/10*math.pi/2)) for a in range(1,11)]+[(.42,.42)]+[(.42*math.cos(a/10*math.pi/2),.42+.42*math.sin(a/10*math.pi/2)) for a in range(1,11)],par=hd); [torus(b2,.425,.022,(0,0,z),par=hd) for z in(.08,.2,.32,.44,.56)]; torus(co,.43,.045,(0,0,-.10),par=hd)
    RG=[torus(b2,1,.030,rot=(math.pi/2,0,0)) for _ in range(4)]; le,lex=card('cards/d0.png',2.35,2.79)
    # 5 send
    l2,_=card(f'cards/d{max(int(f[1:-4]) for f in os.listdir("cards") if f[0]=="d")}.png',2.1,2.494); bu=empty(); box(dk,2.5,.7,1.08,.3,(0,.12,0),par=bu,axis=1,r2=.08); cap=empty(par=bu); box(b1,2.2,.5,.85,.26,par=cap,axis=1,r2=.08); mm,_=pic('cards/b0.png',rough=.38,coat=.35); quad(mm,1.6,.615,(0,-.256,0),par=cap)
    e5=env(co,1.35)
    # a big friendly pointer
    bm=bmesh.new(); a=[(0,0),(1.02,-.72),(.55,-.80),(.82,-1.36),(.58,-1.47),(.32,-.92),(0,-1.22)]; f0=[bm.verts.new((x,0,z)) for x,z in a]; f=bm.faces.new(f0); ex=bmesh.ops.extrude_face_region(bm,geom=[f]); bmesh.ops.translate(bm,vec=(0,.2,0),verts=[v for v in ex['geom'] if isinstance(v,bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bmesh.ops.bevel(bm,geom=bm.edges[:],offset=.045,segments=3,affect='EDGES',profile=.5); me=bpy.data.meshes.new('ar'); bm.to_mesh(me); bm.free(); ar=add(me,wh,None,smooth=True)
    kl=[area((-5,-6,8),(0,0,1.5),5,5,760,(1,.97,.93)),area((6,-5,4),(0,0,1.5),4,4,170,(.85,.93,1)),area((2,5,8),(0,0,1.5),5,3,200)]; base=[o.location.copy() for o in kl]; world((.90,.94,.98),.42)
    K=[(0,(-2.2,-9.6,3.6),(0,0,1.35),42),(3.9,(.6,-8.6,3.0),(0,0,1.2),42),(5.5,(X[1]-.6,-11.4,2.7),(X[1],0,2.35),42),(8.5,(X[1]+.6,-10.8,2.6),(X[1],0,2.35),42),(9.9,(X[2]-.6,-9.8,2.7),(X[2]+.1,0,2.0),42),(15.4,(X[2]+.9,-9.2,2.5),(X[2]+.35,0,1.85),42),(16.8,(X[3]-.5,-9.4,2.4),(X[3],0,1.75),42),(20.7,(X[3]+.7,-8.9,2.2),(X[3]+.1,0,1.75),42),(22,(X[4]-.6,-9.4,2.5),(X[4],0,1.75),42),(25.4,(X[4]+.1,-8.9,2.2),(X[4],0,1.75),42),(28.6,(X[4]+1.0,-10.2,2.5),(X[4]+1.0,0,3.0),42)]
    HIDE=1e-4
    def pose(t):
        fl=lambda i,s=1.: math.sin(t*1.5*s+i*1.9)
        for i,(o,x,y,a) in enumerate(EN):   # envelopes tumble in and lie down in the tray
            u=cl((t+.75-i*.42)/1.15); v=E(u); z=.30+i*.10; sd=-1 if i%2 else 1
            o.location=(L(sd*5.2+x,x,v),L(-1.2,y,v),L(3.4,z,v)+math.sin(math.pi*v)*1.1); f=E(u); o.rotation_euler=(L(.2,-math.pi/2,f),(1-f)*sd*1.7,L(sd*.9,a,f)); o.scale=(1.15*min(1,u*6+HIDE),)*3
        t1=T[1]; n=int(cl((t-t1-.45)/2.0)*29); qx.image=img(f'cards/q{n}.png'); s=back((t-t1+.1)/.7); qc.scale=(max(HIDE,s),)*3; qc.location=(X[1],-.1,4.02+.03*fl(1))
        h=r(t,t1+2.5,.8)
        for i,(o,x,z) in enumerate(MC):
            s=back((t-t1+.35-i*.05)/.7); hit=i in(0,5); x1,z1=(X[1]+(-1.65 if i==0 else 1.65),2.25) if hit else (x,z)
            o.location=(L(x,x1,h if hit else 0),(-1.5*h if hit else 1.6*h)+.03*fl(i),L(z,z1,h if hit else 0)-(0 if hit else .5*h)); o.scale=(max(HIDE,s*(1+.32*h if hit else 1-.45*h)),)*3; o.rotation_euler=(0,0,.03*fl(i,.7))
        a=cl((t-t1-.7)/2.0); mg.location=(X[1]+2.1*math.sin(a*2*math.pi*1.1-1.2),-.85-1.6*h,2.0+1.1*math.cos(a*2*math.pi*.9)-3.4*h+.3); mg.scale=(max(HIDE,back((t-t1-.3)/.5)*(1-r(t,t1+2.6,.5))),)*3
        t2=T[2]; k=r(t,t2+1.5,.9); sm=back((t-t2-2.15)/.7)
        for i,o in enumerate(PI_):   # the pile runs back into the distance, then folds together
            s=back((t-t2+.3-i*.12)/.6); o.location=(X[2]+(i-3.5)*.48*(1-k),i*.55*(1-k)+.02*fl(i),1.0+i*.36*(1-k)+.9*k); o.rotation_euler=(-.10*(1-k),0,.22*(1-k)+k*1.6); o.scale=(max(HIDE,s*(1-r(t,t2+2.1,.35))),)*3
        su.scale=(max(HIDE,sm),)*3; mt=r(t,t2+4.1,.9); su.location=(X[2]-1.05*mt,-.4,1.95+.03*fl(2)); su.rotation_euler=(0,0,(1-cl(sm))*-1.6+.05*fl(3,.6)-.10*mt); sux.image=img(f'cards/s{int(cl((t-t2-2.6)/1.3)*3)}.png')
        ca.scale=(max(HIDE,1.12*back((t-t2-4.2)/.7)),)*3; ca.location=(X[2]+1.95,-.7,1.75+.05*fl(4)); ca.rotation_euler=(0,.05*fl(5),-.28+.06*fl(1,.8)+(1-E((t-t2-4.2)/.9))*2.5)
        t3=T[3]; talk=r(t,t3+.5,.4)*(1-r(t,t3+3.4,.5)); hd.scale=(1+.035*talk*abs(math.sin(t*11)),1+.035*talk*abs(math.sin(t*11)),1+.05*talk*abs(math.sin(t*8.3))); hd.rotation_euler=(0,.05*fl(2),.1*fl(3,.7))
        for i,o in enumerate(RG): q=((t-t3)*.75+i/4)%1; o.location=(X[3]-1.9,.25,1.95); s=(.55+q*1.9)*(talk>.02); th=max(HIDE,s); o.scale=(th,th,max(HIDE,talk*math.sin(math.pi*q)*1.3))
        s=back((t-t3+.2)/.7); le.scale=(max(HIDE,s),)*3; le.location=(X[3]+1.35,-.2,1.85+.03*fl(6)); le.rotation_euler=(0,0,-.16+.04*fl(1,.6)); dn=[int(f[1:-4]) for f in DF]; j=int(cl((t-t3-1.3)/3.2)*(len(dn)-1)); lex.image=img(f'cards/d{dn[j]}.png')
        t4=T[4]; pr=t4+4.15; fo=r(t,pr+.15,.55); pd=.17*(r(t,pr-.12,.12)-r(t,pr+.12,.25))
        l2.scale=(max(HIDE,back((t-t4+.3)/.7)*(1-fo)),)*3; l2.location=(X[4]-1.35,0,1.95+.03*fl(1)-.0*fo); l2.rotation_euler=(0,0,.12+fo*1.5); bu.scale=(max(HIDE,back((t-t4-.1)/.7)),)*3; bu.location=(X[4]+1.5,-.3,1.35+.02*fl(2)); bu.rotation_euler=(0,0,-.14); cap.location=(0,-.22+pd,0)
        fly=E((t-pr-.55)/3.4); s=back((t-pr-.3)/.5); e5.scale=(max(HIDE,1.35*s),)*3; e5.location=(X[4]-1.35+fly*3.6,-.3-fly*.8,1.95+fly*2.6+.25*math.sin(fly*math.pi)); e5.rotation_euler=(.1*fly,-.45*math.sin(fly*math.pi)-.15*fly,-.3*fly)
        ap=E((t-t4-1.6)/1.9); aw=r(t,pr+.7,.9); ar.location=(X[4]+L(4.6,1.75,ap)+aw*3,-1.15+pd-.25*(1-ap),L(-.6,1.42,ap)-aw*1.6+.04*fl(7)*(1-ap)); ar.scale=(max(HIDE,.72*min(1,ap*5)),)*3; ar.rotation_euler=(0,.0,-.14)
        p,q,l=path(K,t); look(p,q,l); [setattr(o,'location',b+V((q[0],0,0))) for o,b in zip(kl,base)]
    DF=sorted((f for f in os.listdir('cards') if f[0]=='d'),key=lambda f:int(f[1:-4]))
    def clean(): pass
import time
for f in FR:
    s=time.time(); pose(f/FPS); R.filepath=os.path.abspath(f'{OUT}/{f:04d}.jpg'); bpy.ops.render.render(write_still=True); clean(); print('FRAME',f,round(time.time()-s,1),flush=True)
