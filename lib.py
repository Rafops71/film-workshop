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
sys.path.insert(0,'.'); import json; from campath import path; B=json.load(open('beats.json')); T=B['T']

wh=mat('wh','fbfcfe',.42,coat=.25); b1=mat('b1','5b7fa3',.38,coat=.35); b2=mat('b2','a9c2da',.42,coat=.25); b3=mat('b3','d3e0ec',.45,coat=.2); co=mat('co','e08a6d',.4,coat=.3); te=mat('te','4aa3a0',.4,coat=.3); dk=mat('dk','34495c',.4,coat=.3); acc=[b1,te,co]
# endless powder floor that curves up into the wall
bm=bmesh.new(); pr=[(-14,0),(3,0)]+[(3+4*math.sin(a/12*math.pi/2),4-4*math.cos(a/12*math.pi/2)) for a in range(1,13)]+[(7,16)]; g=[[bm.verts.new((x,y,z)) for y,z in pr] for x in(-40,160)]; [bm.faces.new((g[0][i],g[1][i],g[1][i+1],g[0][i+1])) for i in range(len(pr)-1)]; me=bpy.data.meshes.new('cyc'); bm.to_mesh(me); bm.free(); add(me,mat('cyc','bccfe2',.85))
def card(p,w,h,par=None,rim=wh,th=.09,m=.09):
    o=empty(par=par); box(rim,w+m,th,h+m,.13,par=o,axis=1,r2=.03); mm,x=pic(p); quad(mm,w,h,(0,-th/2-.004,0),par=o); return o,x
def env(c,s=1.):
    o=empty(); o.scale=(s,)*3; box(wh,1.5,.13,1.,.10,par=o,axis=1,r2=.035)
    bm=bmesh.new(); a=[(-.70,.46),(.70,.46),(.06,-.08),(-.06,-.08)]; v0=[bm.verts.new((x,-.068,z)) for x,z in a]; v1=[bm.verts.new((x*.985,-.105,z*.97+.004)) for x,z in a]; bm.faces.new(v1); [bm.faces.new((v0[i],v0[(i+1)%4],v1[(i+1)%4],v1[i])) for i in range(4)]; bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new('fl'); bm.to_mesh(me); bm.free(); add(me,b3,o,smooth=False)
    lathe(c,[(0,0),(.12,0),(.135,.012),(.135,.03),(.12,.042),(0,.042)],(0,-.10,-.06),(math.pi/2,0,0),o); return o
