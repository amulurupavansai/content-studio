# blender -b --factory-startup --python scene.py -- <folder with can.npz> still <samples> <percent> <t> [<t> ...]      test frames at the given seconds
# blender -b --factory-startup --python scene.py -- <folder with can.npz> frames <samples> <percent> <first> <last> [seconds]   numbered frames into <folder>/fr/
# blender -b --factory-startup --python scene.py -- <folder with can.npz> track                                       writes track.json for post.py
# can.npz comes from can.py (a cloth simulation of a sealed can crushed from outside).
# WORK IN PROGRESS: on-screen text and sound are not built yet.
# Five hand-sized objects on one frame sink from the surface to the Challenger Deep. 1 unit = 10 cm; the five objects are at true size.
import bpy, math, sys, numpy as np
from mathutils import Vector, Euler, noise
HERE,MODE,*ARGS=sys.argv[sys.argv.index('--')+1:]
FPS=30; DUR=21.0; NF=round(DUR*FPS); TAU=2*math.pi
sc=bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc.render.fps=FPS; sc.frame_start=0; sc.frame_end=NF-1
rng=np.random.default_rng(5)
# ---------- facts ----------
CAN_M=10            # an empty sealed can faces 1 extra atmosphere by 10 m; one atmosphere is enough to crush it (chemed.chem.purdue.edu/genchem/demosheets/4.8.html)
BULB_M=80           # A19 bulbs imploded at 6.29-11.98 atm in a tank, about 53-110 m of sea (doi.org/10.1007/s00348-015-1913-y)
SUB_M=1027          # deepest combat submarine (guinnessworldrecords.com/world-records/103445-deepest-operational-combat-submarine)
CUP_M,CUP_S=5000,6.5/13.5   # foam cup 13.5 cm -> 6.5 cm at 5,000 m (archive.oceanexplorer.noaa.gov/explorations/18ccz/logs/june9/june9.html)
BOTTOM=10935        # oceanservice.noaa.gov/facts/oceandepth.html
BALL_D=8.9; BALL_T=1.27     # cm, mm: hollow ceramic spheres on Nereus, Challenger Deep, 31 May 2009 (whoi.edu/oceanus/feature/floating-without-imploding)
# ---------- time -> depth (log-ish: every beat gets its own stretch of sea) ----------
T_LAND=16.0; T_OPEN=18.0
KEYS=[(0,4),(.55,CAN_M),(2.2,25),(4.3,BULB_M),(5.5,86),(8.7,SUB_M),(10.6,2900),(12.6,CUP_M),(T_LAND,BOTTOM),(DUR,BOTTOM)]
def depth(t):
    for (a,x),(b,y) in zip(KEYS,KEYS[1:]):
        if t<=b: u=(t-a)/(b-a); return math.exp(math.log(x)+(math.log(y)-math.log(x))*u) if y>x else y
    return KEYS[-1][1]
atm=lambda d:1+d*.0979      # about 1,071 at the bottom
ss=lambda x:(lambda v:v*v*(3-2*v))(min(1,max(0,x)))
# ---------- helpers ----------
def N(n,kind,**k):
    x=n.nodes.new('ShaderNode'+kind)
    for a,b in k.items(): setattr(x,a,b)
    return x
def math_(n,op,a,b=None,c=None):
    m=N(n,'Math',operation=op)
    for i,v in enumerate((a,b,c)):
        if v is None: continue
        if isinstance(v,(int,float)): m.inputs[i].default_value=v
        else: n.links.new(v,m.inputs[i])
    return m.outputs[0]
def mat(name,col,rough=.4,metal=0,**k):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    for a,v in k.items(): b.inputs[a.replace('_',' ')].default_value=v
    return m,m.node_tree,b
def obj(name,v,f,m=None,smooth=True,parent=None):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,p)) for p in v],[],[tuple(int(i) for i in dict.fromkeys(map(int,q))) for q in f]); me.update()
    if smooth: me.shade_smooth()
    if m: me.materials.append(m)
    o=bpy.data.objects.new(name,me); sc.collection.objects.link(o)
    if parent: o.parent=parent
    return o
def empty(name,parent=None): o=bpy.data.objects.new(name,None); sc.collection.objects.link(o); o.parent=parent; return o
def lathe(prof,n=64):
    v=[(r*math.cos(TAU*j/n),r*math.sin(TAU*j/n),z) for r,z in prof for j in range(n)]
    return v,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(prof)-1) for j in range(n)]
def tube(pts,r,m,name='tube',parent=None,n=14):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=4; s=c.splines.new('POLY'); s.points.add(len(pts)-1)
    for q,p in zip(s.points,pts): q.co=(*p,1)
    c.use_fill_caps=True; c.materials.append(m); o=bpy.data.objects.new(name,c); sc.collection.objects.link(o); o.parent=parent; return o
def key(o,path,t,v,i=-1,interp='LINEAR'):
    if i<0: setattr(o,path,v)
    else: getattr(o,path)[i]=v
    o.keyframe_insert(path,index=i,frame=t*FPS)
def bake(sock,fn,step=2):
    for f in range(0,NF+step,step): sock.default_value=fn(f/FPS); sock.keyframe_insert('default_value',frame=f)
light=lambda t:math.exp(-depth(t)/160)          # how much daylight is left (artistic: compressed)
# ---------- water ----------
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; n=w.node_tree; bg=n.nodes['Background']; tc=N(n,'TexCoord'); sp=N(n,'SeparateXYZ'); n.links.new(tc.outputs['Generated'],sp.inputs[0])
r=N(n,'ValToRGB'); e=r.color_ramp.elements; r.color_ramp.interpolation='EASE'
for p,c in [(.30,(.002,.022,.050)),(.47,(.006,.100,.175)),(.56,(.020,.250,.360)),(.72,(.10,.62,.74)),(.95,(.75,1.0,1.0))]: x=e.new(p); x.color=(*c,1)
e.remove(e[0]); e.remove(e[-1]) if e[-1].position==1 else None
n.links.new(math_(n,'ADD',math_(n,'MULTIPLY',sp.outputs[2],.5),.5),r.inputs[0]); n.links.new(r.outputs[0],bg.inputs[0]); bake(bg.inputs[1],lambda t:.010+1.05*light(t))
def glow(name,col,gain):                         # additive light, brighter in the middle, fading down its length
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree; n.nodes.clear(); o=N(n,'OutputMaterial'); tr=N(n,'BsdfTransparent'); em=N(n,'Emission'); ad=N(n,'AddShader'); em.inputs[0].default_value=(*col,1)
    lw=N(n,'LayerWeight'); lw.inputs[0].default_value=.5; s=N(n,'SeparateXYZ'); t=N(n,'TexCoord'); n.links.new(t.outputs['Object'],s.inputs[0]); mr=N(n,'MapRange'); mr.inputs[1].default_value=-16; mr.inputs[2].default_value=0; n.links.new(s.outputs[2],mr.inputs[0])
    g=N(n,'Value'); bake(g.outputs[0],lambda t:gain*light(t)**1.5); v=math_(n,'MULTIPLY',math_(n,'MULTIPLY',math_(n,'POWER',math_(n,'SUBTRACT',1,lw.outputs['Facing']),2.4),math_(n,'POWER',mr.outputs[0],1.6)),g.outputs[0])
    n.links.new(v,em.inputs[1]); n.links.new(tr.outputs[0],ad.inputs[0]); n.links.new(em.outputs[0],ad.inputs[1]); n.links.new(ad.outputs[0],o.inputs[0]); return m
G=glow('shaft',(.40,.90,1),.20)
for x,y,a,b_,lean in [(-3.4,9,.25,1.1,.24),(-1.5,12,.3,1.5,.16),(.7,10,.16,.7,.09),(2.2,13,.35,1.7,.02),(4.0,9,.2,1.0,-.06)]:
    v,f=lathe([(b_,-16),(a,0)],40); o=obj('shaft',v,f,G); o.location=(x,y,8.5); o.rotation_euler=(0,lean,0); o.visible_shadow=False; o.visible_glossy=False; o.visible_diffuse=False
# ---------- light ----------
def halo(name,loc,size,col,gain,parent=None):      # soft round glow on a card, seen by the camera only
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree; n.nodes.clear(); o=N(n,'OutputMaterial'); tr=N(n,'BsdfTransparent'); em=N(n,'Emission'); ad=N(n,'AddShader'); em.inputs[0].default_value=(*col,1); t=N(n,'TexCoord'); g_=N(n,'TexGradient',gradient_type='SPHERICAL'); n.links.new(t.outputs['Object'],g_.inputs[0]); g=N(n,'Value'); bake(g.outputs[0],gain)
    n.links.new(math_(n,'MULTIPLY',math_(n,'POWER',g_.outputs[0],2.0),g.outputs[0]),em.inputs[1]); n.links.new(tr.outputs[0],ad.inputs[0]); n.links.new(em.outputs[0],ad.inputs[1]); n.links.new(ad.outputs[0],o.inputs[0])
    q=obj(name,[(-1,0,-1),(1,0,-1),(1,0,1),(-1,0,1)],[(0,1,2,3)],m,False,parent); q.location=loc; q.scale=(size[0],1,size[1]); q.visible_shadow=q.visible_glossy=q.visible_diffuse=q.visible_transmission=False; return q
lamp=lambda t:ss((depth(t)-35)/110)          # how far the frame's own lamps have taken over
def area(name,loc,look,size,col,en,sy=None):
    l=bpy.data.lights.new(name,'AREA'); l.color=col; l.size=size; l.shape='RECTANGLE' if sy else 'SQUARE'
    if sy: l.size_y=sy
    o=bpy.data.objects.new(name,l); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False
    for f in range(0,NF+3,3): l.energy=en(f/FPS); l.keyframe_insert('energy',frame=f)
    return o
sun=bpy.data.lights.new('sun','SPOT'); so=bpy.data.objects.new('sun',sun); sc.collection.objects.link(so); so.location=(-3,-5,13); so.rotation_euler=(Vector((0,0,0))-so.location).to_track_quat('-Z','Y').to_euler(); sun.spot_size=.75; sun.spot_blend=.6; sun.shadow_soft_size=.25; sun.color=(.86,1,.98); sun.use_nodes=True
for f in range(0,NF+3,3): sun.energy=15000*light(f/FPS); sun.keyframe_insert('energy',frame=f)
n=sun.node_tree; em=n.nodes['Emission']; tc=N(n,'TexCoord'); mp=N(n,'Mapping'); mp.inputs['Scale'].default_value=(16,16,16); vo=N(n,'TexVoronoi',voronoi_dimensions='4D',feature='SMOOTH_F1'); vo.inputs['Smoothness'].default_value=.6; n.links.new(tc.outputs['Normal'],mp.inputs[0]); n.links.new(mp.outputs[0],vo.inputs['Vector']); bake(vo.inputs['W'],lambda t:t*1.3,15)
n.links.new(math_(n,'ADD',.25,math_(n,'MULTIPLY',math_(n,'POWER',vo.outputs['Distance'],3.0),7)),em.inputs[1])      # rippling caustics
area('sky',(0,-1,9),(0,0,0),7,(.55,.93,1),lambda t:900*light(t)); area('back',(3.5,6,3),(0,0,0),4,(.35,.85,1),lambda t:420*light(t)+520*lamp(t)*(1-.35*ss((t-6.5)/6)))
area('front',(-1.5,-9,-1),(0,0,0),5,(.6,.9,1),lambda t:120*light(t)+75*lamp(t))
# ---------- rack ----------
halo('haze',(0,3.2,.1),(6.2,7.4),(.045,.30,.42),lambda t:.30*lamp(t)*(1-.62*ss((t-6.5)/6))); RACK=empty('rack'); STEEL=mat('steel',(.10,.115,.125),.42,.9)[0]; CORD=mat('cord',(.80,.42,.10),.7)[0]; BLACK=mat('black',(.018,.02,.022),.45)[0]
W,H=1.62,2.35
for a,b in [((-W,0,-H),(-W,0,H)),((W,0,-H),(W,0,H)),((-W,0,H),(W,0,H)),((-W,0,-H),(W,0,-H))]: tube([a,b],.055,STEEL,'bar',RACK)
for x in(-W,W):
    for z in(-H,H): v,f=lathe([(0,-.10),(.075,-.085),(.10,-.03),(.10,.03),(.075,.085),(0,.10)],24); o=obj('knuckle',v,f,BLACK,parent=RACK); o.location=(x,0,z); o.rotation_euler=(math.pi/2,0,0)
tube([(-W,0,H),(0,0,H+1.5),(W,0,H)],.022,CORD,'bridle',RACK); tube([(0,0,H+1.5),(0,0,H+30)],.030,CORD,'line',RACK)
LED=mat('led',(1,.9,.75),.3)[0]; b=LED.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(1,.90,.74,1); bake(b.inputs['Emission Strength'],lambda t:.4+26*lamp(t))
for x,z,s in [(-W,.05,1),(W,.05,-1)]:            # two side lamps, on as the daylight goes
    v,f=lathe([(0,-.17),(.12,-.17),(.12,.13),(.15,.17),(.13,.17),(.105,.12),(0,.12)],32); o=obj('lamp',v,f,BLACK,parent=RACK); o.location=(x,-.55,z); o.rotation_euler=(0,s*math.pi/2,0); o.rotation_euler=(Vector((0,.15,0))-Vector((x,-.55,0))).to_track_quat('Z','Y').to_euler()
    v,f=lathe([(0,.125),(.104,.125)],32); g=obj('led',v,f,LED,parent=RACK); g.location=o.location; g.rotation_euler=o.rotation_euler
    tube([(x,0,z),(x,-.55,z)],.03,STEEL,'arm',RACK)
def spot(loc,look,en,size=.10,ang=2.1,col=(1,.91,.78)):
    l=bpy.data.lights.new('lampl','SPOT'); l.color=col; l.spot_size=ang; l.spot_blend=.8; l.shadow_soft_size=size; o=bpy.data.objects.new('lampl',l); sc.collection.objects.link(o); o.parent=RACK; o.location=loc; o.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    for f in range(0,NF+3,3): l.energy=en*lamp(f/FPS)*(1-.52*ss((f/FPS-T_LAND-.9)/.6)); l.keyframe_insert('energy',frame=f)
spot((-W+.16,-.62,.05),(0,.1,0),230); spot((W-.16,-.62,.05),(0,.1,0),230); spot((0,-3.6,3.2),(0,0,-.2),260,.3,1.2)
# ---------- can ----------
D=np.load(HERE+'/can.npz'); CV=D['v'].copy(); top=np.argsort(-CV[0][:,2])[:60]; CV-=(CV[:,top].mean(1)-CV[0,top].mean(0))[:,None]   # hangs from its lid
CP=(-.88,0,1.28); CANR=mat('can',(.72,.045,.03),.24,.85); n,b=CANR[1],CANR[2]
at=N(n,'Attribute',attribute_name='rest'); s=N(n,'SeparateXYZ'); n.links.new(at.outputs['Vector'],s.inputs[0]); r=N(n,'ValToRGB'); r.color_ramp.interpolation='CONSTANT'; e=r.color_ramp.elements
for p,c in [(.085,(.70,.035,.025)),(.40,(.92,.90,.84)),(.47,(.70,.035,.025)),(.53,(.92,.90,.84)),(.60,(.70,.035,.025)),(.905,(.80,.81,.82))]: x=e.new(p); x.color=(*c,1)
e[0].color=(.80,.81,.82,1); e.remove(e[-1]); n.links.new(math_(n,'ADD',math_(n,'DIVIDE',s.outputs[2],1.22),.5),r.inputs[0]); n.links.new(r.outputs[0],b.inputs['Base Color'])
CAN=obj('can',CV[0],D['f'],CANR[0],parent=RACK); CAN.location=CP; a=CAN.data.attributes.new('rest','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',CV[0].astype(np.float32).ravel())
CAN.shape_key_add(name='k0'); CAN.data.shape_keys.use_relative=False
for i in range(1,len(CV)): k=CAN.shape_key_add(name=f'k{i}'); k.data.foreach_set('co',CV[i].astype(np.float32).ravel())
K=CAN.data.shape_keys; fr=[k.frame for k in K.key_blocks]
def cank(t):                                      # simulated frame shown at time t: dents by the first frame, folds by 0.75 s
    return np.interp(t,[0,.30,.42,.80,1.3],[3.5,8,10.5,20,len(CV)-1])
for f in range(0,60): K.eval_time=float(np.interp(cank(f/FPS),range(len(fr)),fr)); K.keyframe_insert('eval_time',frame=f)
m=CAN.modifiers.new('s','SUBSURF'); m.levels=m.render_levels=2
tube([(CP[0],0,CP[2]+.60),(CP[0],0,H)],.014,CORD,'cord',RACK)
v,f=lathe([(.03,0),(.05,.012),(.07,0),(.05,-.012),(.03,0)],20); o=obj('tab',v,f,STEEL,parent=RACK); o.location=(CP[0],0,CP[2]+.60); o.rotation_euler=(math.pi/2,0,0)
# ---------- bulb ----------
BP=(.86,0,1.16); GL=mat('glass',(1,1,1),.03,0,Transmission_Weight=1.0,IOR=1.30,Alpha=1)[0]
prof=[(0,-.55),(.10,-.542),(.19,-.51),(.262,-.45),(.298,-.36),(.30,-.27),(.283,-.18),(.245,-.08),(.20,.02),(.165,.10),(.145,.17),(.135,.22)]
v,f=lathe(prof,64); BULB=obj('bulb',v,f,GL,parent=RACK); BULB.location=BP; so_=BULB.modifiers.new('t','SOLIDIFY'); so_.thickness=.012; m=BULB.modifiers.new('s','SUBSURF'); m.render_levels=2
BR=mat('brass',(.80,.62,.32),.28,1)[0]; v,f=lathe([(.135,.20)]+[(.135+.012*math.cos(i*math.pi),.22+i*.022) for i in range(12)]+[(.10,.50),(.05,.54),(0,.545)],48); o=obj('cap',v,f,BR,parent=RACK); o.location=BP
FIL=mat('fil',(1,.6,.2),.5)[0]; b=FIL.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(1,.50,.14,1); T_BULB=next(t/300 for t in range(9000) if depth(t/300)>=BULB_M); bake(b.inputs['Emission Strength'],lambda t:90 if t<T_BULB else 0,1)
FILO=tube([(-.13+.26*i/40,.02*math.sin(i*1.9),-.24+.018*math.cos(i*1.9)) for i in range(41)],.006,FIL,'filament',RACK); FILO.location=BP
for x in(-.13,.13): o=tube([(x,0,-.24),(x*.35,0,.10),(x*.3,0,.24)],.005,BR,'post',RACK); o.location=BP
bl=bpy.data.lights.new('bl','POINT'); bl.color=(1,.62,.28); bl.shadow_soft_size=.06; bo=bpy.data.objects.new('bl',bl); sc.collection.objects.link(bo); bo.parent=RACK; bo.location=(BP[0],-.02,BP[2]-.24)
for f in range(0,NF,1): 
    if abs(f/FPS-T_BULB)<.2 or f%60==0: bl.energy=14 if f/FPS<T_BULB else 70*math.exp(-(f/FPS-T_BULB)*16) if f/FPS<T_BULB+.19 else 0; bl.keyframe_insert('energy',frame=f)
tube([(BP[0],0,BP[2]+.54),(BP[0],0,H)],.014,CORD,'cord',RACK)
# ---------- balloon ----------
LP=(-.90,0,-1.30); LA,n,b=mat('latex',(.98,.62,.02),.18,0,Subsurface_Weight=.25,Coat_Weight=.5)
b.inputs['Subsurface Radius'].default_value=(.3,.12,.03); prof=[(max(.0,.60*math.sin(math.pi*u)**.80*(1+.16*(1-u)-.10)),.72*math.cos(math.pi*u)) for u in np.linspace(0,.94,40)]+[(.05,-.74),(.075,-.80),(.045,-.80)]
v,f=lathe(prof,64); BAL=obj('balloon',v,f,LA,parent=RACK); BAL.rotation_euler=(math.pi,0,0); m=BAL.modifiers.new('s','SUBSURF'); m.render_levels=1
def balr(t): p=atm(depth(t)); return max(p**(-1/3),.12)      # Boyle's law; the floor stands in for air that stops behaving ideally
for f in range(0,NF+2,2): t=f/FPS; q=balr(t)/balr(0); BAL.scale=(q,q,q); BAL.location=(LP[0],0,LP[2]+.80-.80*q); BAL.keyframe_insert('scale',frame=f); BAL.keyframe_insert('location',frame=f)
tube([(LP[0],0,LP[2]+.79),(LP[0],0,.0),(-W,0,.0)],.014,CORD,'cord',RACK)
# ---------- foam cup ----------
UP=(.88,0,-1.32); FO,n,b=mat('foam',(.93,.93,.90),.75,0,Subsurface_Weight=.15); tc=N(n,'TexCoord'); vo=N(n,'TexVoronoi'); vo.inputs['Scale'].default_value=30; n.links.new(tc.outputs['Object'],vo.inputs['Vector']); bp=N(n,'Bump'); bp.inputs['Strength'].default_value=.20; bp.inputs['Distance'].default_value=.02; n.links.new(vo.outputs[0],bp.inputs['Height']); n.links.new(bp.outputs[0],b.inputs['Normal'])
prof=[(0,0),(.28,0),(.30,.02),(.315,.10),(.43,1.24),(.455,1.27),(.465,1.31),(.45,1.35),(.42,1.34),(.405,1.26),(.29,.10),(0,.09)]; v,f=lathe(prof,72); CUP=obj('cup',v,f,FO,parent=RACK); m=CUP.modifiers.new('b','BEVEL'); m.width=.01; m.segments=2
def cups(t): d=depth(t); return 1+(CUP_S-1)*min(1.12,math.log(1+d/60)/math.log(1+CUP_M/60)) if d>12 else 1
for f in range(0,NF+2,2): q=cups(f/FPS); CUP.scale=(q,q,q); CUP.location=(UP[0],0,UP[2]-.68+.0*q); CUP.keyframe_insert('scale',frame=f); CUP.keyframe_insert('location',frame=f)
v,f=lathe([(.0,-.02),(.40,-.02),(.40,.0),(0,.0)],48); o=obj('tray',v,f,STEEL,parent=RACK); o.location=(UP[0],0,UP[2]-.685); tube([(UP[0],0,UP[2]-.70),(UP[0],0,-H)],.03,STEEL,'stem',RACK)
# ---------- hollow ceramic ball ----------
CE,n,b=mat('ceramic',(.90,.885,.84),.13,0,Coat_Weight=.6,Subsurface_Weight=.08); v=[];R=BALL_D/20
import bmesh; bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=128,v_segments=64,radius=R); me=bpy.data.meshes.new('ball'); bm.to_mesh(me); bm.free()
def shell(name,keep):                              # faces whose centre passes keep(), given the true 1.27 mm wall
    b_=bmesh.new(); b_.from_mesh(me); bmesh.ops.delete(b_,geom=[f for f in b_.faces if not keep(f.calc_center_median())],context='FACES'); q=bpy.data.meshes.new(name); b_.to_mesh(q); b_.free(); q.shade_smooth(); q.materials.append(CE); o=bpy.data.objects.new(name,q); sc.collection.objects.link(o); o.parent=RACK; o.location=(0,-.02,-.02); m=o.modifiers.new('t','SOLIDIFY'); m.thickness=BALL_T/100; m.offset=-1; m.use_even_offset=True; m=o.modifiers.new('e','EDGE_SPLIT'); m.split_angle=.9; return o
BALL=shell('ball',lambda c:c.z<0); LID=shell('lid',lambda c:c.z>=0); LIFT=empty('lift',RACK); LID.parent=LIFT
for t,z,a_ in [(T_OPEN,0,0),(T_OPEN+.10,.02,0),(T_OPEN+.75,.50,0)]: LIFT.location=(0,0,z); LIFT.rotation_euler=(a_*.9,a_*.5,0); LIFT.keyframe_insert('location',frame=t*FPS); LIFT.keyframe_insert('rotation_euler',frame=t*FPS)
inl=bpy.data.lights.new('inside','AREA'); inl.size=.5; inl.color=(1,.9,.76); io=bpy.data.objects.new('inside',inl); sc.collection.objects.link(io); io.parent=RACK; io.location=(.75,-1.1,1.35); io.rotation_euler=(Vector((-.05,.1,-.2))-io.location).to_track_quat('-Z','Y').to_euler(); io.visible_camera=False
for t,e_ in [(T_OPEN-.1,0),(T_OPEN+.6,5)]: inl.energy=e_; inl.keyframe_insert('energy',frame=t*FPS)
SEAM=mat('seam',(.30,.28,.25),.4)[0]; o=tube([(R*1.001*math.cos(TAU*i/96),R*1.001*math.sin(TAU*i/96),0) for i in range(97)],.004,SEAM,'seam',RACK); o.location=(0,-.02,-.02)
for z,p in [(R,LIFT),(-R,RACK)]:                 # rubber caps where the cord holds the ball
    g_=1 if z>0 else -1; v,f=lathe([(0,.10*g_),(.045,.09*g_),(.06,.03*g_),(.105,.0),(.12,-.035*g_)],32); o=obj('cap',v,f,BLACK,parent=p); o.location=(0,-.02,-.02+z)
tube([(0,-.02,R+.05),(0,0,H)],.014,CORD,'cord',RACK); tube([(0,-.02,-R-.09),(0,0,-H)],.014,CORD,'cord',RACK)
# ---------- drifting specks (they stream up past the falling frame) ----------
SN=mat('snow',(.85,.95,1),.9)[0]; b=SN.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(.6,.9,1,1); bake(b.inputs['Emission Strength'],lambda t:.06+.32*lamp(t))
slow=lambda t:1-.86*ss((t-T_BULB+.12)/.12)*(1-ss((t-T_BULB-1.15)/.35))       # slow motion while the bulb goes
speed=lambda t:(5+9*ss(t/3)+8*ss((t-5.5)/3)+16*ss((t-12.8)/1.5))*slow(t) if t<T_LAND else .25
pos=np.cumsum([speed(f/FPS)/FPS for f in range(NF+1)])
def specks(name,count,box,size):
    L=36; c=rng.uniform([b[0] for b in box]+[-L/2],[b[1] for b in box]+[L/2],(count,3)); s=rng.uniform(*size,count); d=np.array([(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]); v=(c[:,None]+d[None]*s[:,None,None]).reshape(-1,3); f=np.array([(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)]); q=(f[None]+6*np.arange(count)[:,None,None]).reshape(-1,3)
    for k in(0,1):
        o=obj(name,v,q,SN); o.visible_shadow=False
        for fr in range(0,NF+1): o.location=(0,0,(pos[fr]+k*L)%(2*L)-L); o.keyframe_insert('location',frame=fr)
        for fc in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
            for kp in fc.keyframe_points: kp.interpolation='LINEAR'
specks('far',2600,((-7,7),(1.5,11)),(.008,.018)); specks('near',150,((-2.6,2.6),(-5.5,-1)),(.004,.009))
# ---------- bubbles from the crushed can ----------
BU=mat('bubble',(1,1,1),.0,0,Transmission_Weight=1.0,IOR=.80)[0]; bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1); bme=bpy.data.meshes.new('bub'); bm.to_mesh(bme); bme.shade_smooth(); bme.materials.append(BU)
def burst(at_,t0,count,spread,size,up):
    for i in range(count):
        o=bpy.data.objects.new('bub',bme); sc.collection.objects.link(o); d=Vector(rng.normal(size=3)); d.normalize(); r=float(rng.uniform(*size))*(2.0 if rng.random()<.12 else 1); sp=float(rng.uniform(.4,1)); dl=float(rng.uniform(0,.22)); ph=rng.uniform(0,6.3,2)
        for k in range(0,34,1):
            t=k/FPS; u=max(0,t-dl); e=1-math.exp(-u*7); p=Vector(at_)+d*(spread*sp*e+.18)+Vector((.10*math.sin(u*9+ph[0])*u,.08*math.sin(u*8+ph[1])*u,up*(.6+.4*sp)*(u**1.5)*2.2))
            q=r*min(1,u*14)*(1 if u>0 else 0); o.location=p; o.scale=(q*1.12,q*1.12,q*.88); fr=(t0+t)*FPS; o.keyframe_insert('location',frame=fr); o.keyframe_insert('scale',frame=fr)
        o.hide_render=True; o.keyframe_insert('hide_render',frame=(t0*FPS)-1); o.hide_render=False; o.keyframe_insert('hide_render',frame=t0*FPS); o.hide_render=True; o.keyframe_insert('hide_render',frame=t0*FPS+34)
burst(CP,.26,130,.75,(.012,.045),3.2)
# ---------- the dark half: lamp beams, a submarine, sparks of living light, the sea floor ----------
def cone(loc,look,length,r0,r1,gain):              # a lamp beam: additive light, strongest at the lamp
    m=bpy.data.materials.new('beam'); m.use_nodes=True; n=m.node_tree; n.nodes.clear(); o=N(n,'OutputMaterial'); tr=N(n,'BsdfTransparent'); em=N(n,'Emission'); ad=N(n,'AddShader'); em.inputs[0].default_value=(1,.86,.66,1)
    lw=N(n,'LayerWeight'); lw.inputs[0].default_value=.5; sp=N(n,'SeparateXYZ'); t=N(n,'TexCoord'); n.links.new(t.outputs['Object'],sp.inputs[0]); fall=math_(n,'EXPONENT',math_(n,'MULTIPLY',sp.outputs[2],-1.5)); g=N(n,'Value'); bake(g.outputs[0],lambda t:gain*lamp(t)*(1-ss((t-T_LAND-.9)/.5))); n.links.new(math_(n,'MULTIPLY',math_(n,'MULTIPLY',math_(n,'POWER',math_(n,'SUBTRACT',1,lw.outputs['Facing']),1.8),fall),g.outputs[0]),em.inputs[1])
    n.links.new(tr.outputs[0],ad.inputs[0]); n.links.new(em.outputs[0],ad.inputs[1]); n.links.new(ad.outputs[0],o.inputs[0]); v,f=lathe([(r0,0),(r1,length)],40); q=obj('beam',v,f,m,parent=RACK); q.location=loc; q.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('Z','Y').to_euler(); q.visible_shadow=False; q.visible_glossy=False; q.visible_diffuse=False; q.visible_transmission=False
cone((-W+.15,-.53,.05),(0,.1,0),1.5,.10,.42,.16); cone((W-.15,-.53,.05),(0,.1,0),1.5,.10,.42,.16)
HULL,n,b=mat('hull',(.05,.075,.09),.55,.3); tsub=next(t/60 for t in range(1700) if depth(t/60)>=SUB_M); SUB=empty('sub')
prof=[(0,-9.4),(.35,-9.2),(.75,-8.6),(1.05,-7.4),(1.2,-6),(1.25,-3),(1.25,4),(1.12,6.0),(.75,8.0),(.3,9.4),(.12,9.9),(0,9.9)]; v,f=lathe(prof,48); o=obj('hull',v,f,HULL,parent=SUB); o.rotation_euler=(0,math.pi/2,0)
def slab(x0,x1,x2,x3,z0,z1,th):                    # tapered fin or sail in the x-z plane
    v=[(x,y*th*(1 if z==z0 else .6),z) for y in(-1,1) for x,z in((x0,z0),(x1,z0),(x2,z1),(x3,z1))]; o=obj('fin',v,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],HULL,False,SUB); m=o.modifiers.new('b','BEVEL'); m.width=.09; m.segments=3; return o
slab(-4.6,-.6,-1.1,-4.2,1.0,2.35,.34); slab(7.4,9.3,9.3,8.3,.2,2.2,.09); slab(7.4,9.3,9.3,8.3,-.2,-2.0,.09)
for x,z,c in [(-9.25,.25,(1,.95,.8)),(-2.4,2.48,(1,.95,.8)),(9.2,2.25,(1,.2,.1))]:
    m=mat('nav',(0,0,0),.5)[0]; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=60; v,f=lathe([(0,-.05),(.05,0),(0,.05)],12); o=obj('nav',v,f,m,parent=SUB); o.location=(x,-.15,z)
SUB.rotation_euler=(0,.03,.30); SUB.scale=(.80,)*3; halo('subglow',(0,6,1.5),(15,7.5),(.05,.42,.60),lambda t:.62*math.exp(-((t-tsub)/.75)**2),SUB)
for i in range(0,97): t=tsub-1.6+i/30; SUB.location=(1.4-(t-tsub)*2.2,27,(t-tsub)*7.5+3.2); SUB.keyframe_insert('location',frame=t*FPS)
for k,on in [(tsub-1.6,True),(tsub+1.6,False)]:
    for o in SUB.children: o.hide_render=on; o.keyframe_insert('hide_render',frame=round(k*FPS)-1); o.hide_render=not on; o.keyframe_insert('hide_render',frame=round(k*FPS))
l=bpy.data.lights.new('subrim','AREA'); l.size=16; l.color=(.25,.7,1); o=bpy.data.objects.new('subrim',l); sc.collection.objects.link(o); o.location=(3,40,17); o.rotation_euler=(Vector((0,33,3))-o.location).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False
for t,e_ in [(tsub-2,0),(tsub-1.2,22000),(tsub+1.2,22000),(tsub+1.7,0)]: l.energy=e_; l.keyframe_insert('energy',frame=t*FPS)
BIO=mat('bio',(0,0,0),.5)[0]; b=BIO.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(.10,.75,1,1); bake(b.inputs['Emission Strength'],lambda t:9*ss((t-6.6)/1.5)*(1-ss((t-T_LAND+1)/1)))
c=rng.uniform((-7,2,-60),(7,12,60),(240,3)); d=np.array([(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]); v=(c[:,None]+d[None]*rng.uniform(.012,.03,240)[:,None,None]).reshape(-1,3); f=(np.array([(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)])[None]+6*np.arange(240)[:,None,None]).reshape(-1,3); o=obj('bio',v,f,BIO)
for fr in range(0,NF+1,2): t=fr/FPS; o.location=(0,0,-55+max(0,t-6.6)*9.5); o.keyframe_insert('location',frame=fr)
MUD,n,b=mat('mud',(.30,.235,.16),.95); tc=N(n,'TexCoord'); t_=N(n,'TexNoise'); t_.inputs['Scale'].default_value=1.6; t_.inputs['Detail'].default_value=9; n.links.new(tc.outputs['Object'],t_.inputs['Vector']); bp=N(n,'Bump'); bp.inputs['Strength'].default_value=.6; bp.inputs['Distance'].default_value=.12; n.links.new(t_.outputs[0],bp.inputs['Height']); n.links.new(bp.outputs[0],b.inputs['Normal'])
g=np.linspace(-1,1,140); X,Y=np.meshgrid(g*11,g*11+4); Z=np.array([.35*noise.fractal(Vector((x*.35,y*.35,3)),1,2,5)-.30*math.exp(-((x/1.9)**2+(y/.7)**2)) for x,y in zip(X.ravel(),Y.ravel())]); v=np.c_[X.ravel(),Y.ravel(),Z]; i=np.arange(139*140).reshape(139,140)[:,:-1].ravel(); FLOOR=obj('floor',v,np.c_[i,i+1,i+141,i+140],MUD)
for fr in range(round((T_LAND-1.2)*FPS),NF+1): t=fr/FPS; u=max(0,T_LAND-t); FLOOR.location=(0,0,-H-.02-11*u*min(1,u/.35)); FLOOR.keyframe_insert('location',frame=fr)
FLOOR.hide_render=True; FLOOR.keyframe_insert('hide_render',frame=0); FLOOR.hide_render=False; FLOOR.keyframe_insert('hide_render',frame=round((T_LAND-1.2)*FPS))
PUFF=bpy.data.materials.new('puff'); PUFF.use_nodes=True; n=PUFF.node_tree; n.nodes.clear(); o_=N(n,'OutputMaterial'); vs=N(n,'VolumePrincipled'); vs.inputs['Color'].default_value=(.62,.50,.36,1); tc=N(n,'TexCoord'); t_=N(n,'TexNoise'); t_.inputs['Scale'].default_value=1.5; t_.inputs['Detail'].default_value=5; n.links.new(tc.outputs['Object'],t_.inputs['Vector']); g_=N(n,'TexGradient',gradient_type='SPHERICAL'); n.links.new(tc.outputs['Object'],g_.inputs[0]); GA=N(n,'Value'); bake(GA.outputs[0],lambda t:0 if t<T_LAND else 5.5*math.exp(-(t-T_LAND)*.55),1)
n.links.new(math_(n,'MULTIPLY',math_(n,'MULTIPLY',math_(n,'MAXIMUM',math_(n,'SUBTRACT',t_.outputs[0],.42),0),math_(n,'MULTIPLY',g_.outputs[0],5)),GA.outputs[0]),vs.inputs['Density']); n.links.new(vs.outputs[0],o_.inputs['Volume'])
bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=4,radius=1); me=bpy.data.meshes.new('puff'); bm.to_mesh(me); me.materials.append(PUFF); PF=bpy.data.objects.new('puff',me); sc.collection.objects.link(PF)
for fr in range(round(T_LAND*FPS),NF+1,2): t=fr/FPS-T_LAND; e=1-math.exp(-t*1.7); PF.scale=(1.6+2.3*e,.8+1.6*e,.35+1.15*e); PF.location=(0,0,-H-.1+.35*e); PF.keyframe_insert('scale',frame=fr); PF.keyframe_insert('location',frame=fr)
PF.hide_render=True; PF.keyframe_insert('hide_render',frame=0); PF.hide_render=False; PF.keyframe_insert('hide_render',frame=round(T_LAND*FPS))
fl=bpy.data.lights.new('floorlamp','SPOT'); fl.color=(1,.90,.74); fl.spot_size=1.9; fl.spot_blend=.9; fl.shadow_soft_size=.25; o=bpy.data.objects.new('floorlamp',fl); sc.collection.objects.link(o); o.parent=RACK; o.location=(0,-1.6,1.9); o.rotation_euler=(Vector((0,1.6,-2.4))-o.location).to_track_quat('-Z','Y').to_euler()
for t,e_ in [(T_LAND-1.1,0),(T_LAND-.5,900),(T_LAND+.9,900),(T_LAND+1.6,420)]: fl.energy=e_; fl.keyframe_insert('energy',frame=t*FPS)
T_JEL=13.9; JEL=empty('jelly'); JM=bpy.data.materials.new('jelly'); JM.use_nodes=True; n=JM.node_tree; n.nodes.clear(); o_=N(n,'OutputMaterial'); tr=N(n,'BsdfTransparent'); em=N(n,'Emission'); ad=N(n,'AddShader'); lw=N(n,'LayerWeight'); lw.inputs[0].default_value=.35; em.inputs[0].default_value=(.16,.62,1,1); n.links.new(math_(n,'ADD',.10,math_(n,'MULTIPLY',math_(n,'POWER',lw.outputs['Facing'],2.2),3.2)),em.inputs[1]); n.links.new(tr.outputs[0],ad.inputs[0]); n.links.new(em.outputs[0],ad.inputs[1]); n.links.new(ad.outputs[0],o_.inputs[0]); JC=mat('jcore',(0,0,0),.5)[0]; b=JC.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(1,.30,.62,1); b.inputs['Emission Strength'].default_value=5
def smooth(p,k=8):                                # a rounded curve through the points, so no flat edges show up close
    p=np.array(p,float); q=np.vstack([p[0]*[-1,1] if p[0][0]==0 else 2*p[0]-p[1],p,p[-1]*[-1,1] if p[-1][0]==0 else 2*p[-1]-p[-2]]); q[0]=p[1]*[-1,1] if p[0][0]==0 else q[0]; q[-1]=p[-2]*[-1,1] if p[-1][0]==0 else q[-1]; o=[]
    for i in range(1,len(q)-2):
        a,b,c,d=q[i-1:i+3]
        for u in np.arange(k)/k: o.append(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    o.append(p[-1]); return [(max(0,float(x)),float(z)) for x,z in o]
v,f=lathe(smooth([(0,.62),(.22,.59),(.42,.49),(.56,.33),(.62,.12),(.60,-.04),(.54,-.10),(.50,-.04)]),128); v=[(x*(1+.05*math.cos(8*math.atan2(y,x))*ss((.30-z)/.30)),y*(1+.05*math.cos(8*math.atan2(y,x))*ss((.30-z)/.30)),z) for x,y,z in v]; BELL=obj('bell',v,f,JM,parent=JEL); v,f=lathe(smooth([(0,.34),(.10,.30),(.13,.18),(.06,.02),(0,0)]),64); obj('core',v,f,JC,parent=JEL)
for i in range(14):
    a=TAU*i/14; r_=.50 if i%2 else .16; L=float(rng.uniform(1.5,2.6)); ph=float(rng.uniform(0,6)); tube([(r_*math.cos(a)*(1-.25*u)+.10*u*math.sin(5*u+ph),r_*math.sin(a)*(1-.25*u)+.08*u*math.cos(4*u+ph),-.05-L*u) for u in np.linspace(0,1,60)],.010 if i%2 else .022,JM,'arm',JEL,12)
for fr in range(round((T_JEL-1.2)*FPS),round((T_JEL+1.2)*FPS)+1): t=fr/FPS-T_JEL; JEL.location=(.86-.25*t,-1.5,.35+4.6*t); JEL.rotation_euler=(.22,-.30+.1*t,.4*t); q=1+.10*math.sin(t*7.5); BELL.scale=(q,q,1.12-.12*q); [o.keyframe_insert(p,frame=fr) for o,p in((JEL,'location'),(JEL,'rotation_euler'),(BELL,'scale'))]
for o in JEL.children:
    for t,h in [(0,True),(T_JEL-1.2,False),(T_JEL+1.2,True)]: o.hide_render=h; o.keyframe_insert('hide_render',frame=round(t*FPS))
# ---------- the bulb implodes: about 115 glass pieces rush in, meet, and scatter ----------
BULB.hide_render=False; BULB.keyframe_insert('hide_render',frame=round(T_BULB*FPS)-1); BULB.hide_render=True; BULB.keyframe_insert('hide_render',frame=round(T_BULB*FPS)); FILO.keyframe_insert('hide_render',frame=round(T_BULB*FPS)+2); FILO.hide_render=True; FILO.keyframe_insert('hide_render',frame=round(T_BULB*FPS)+3)
prof=[(0,-.55),(.06,-.546),(.10,-.542),(.15,-.53),(.19,-.51),(.23,-.48),(.262,-.45),(.285,-.405),(.298,-.36),(.301,-.315),(.30,-.27),(.293,-.225),(.283,-.18),(.265,-.13),(.245,-.08),(.222,-.03),(.20,.02),(.18,.06),(.165,.10)]
v,f=lathe(prof,56); v=np.array(v); f=np.array(f); fc=v[f].mean(1); near=np.exp(-np.linalg.norm(fc-np.array([.12,-.27,-.32]),axis=1)*3.2); cen=fc[rng.choice(len(fc),115,replace=False,p=near/near.sum())]+rng.normal(0,.006,(115,3))
base=bmesh.new(); bv=[base.verts.new(tuple(map(float,p))) for p in v]; bmesh.ops.triangulate(base,faces=[base.faces.new([bv[int(i)] for i in q]) for q in f if len(set(map(int,q)))==4]); gm=bpy.data.meshes.new('glass'); base.to_mesh(gm); base.free()
def piece(i):
    b_=bmesh.new(); b_.from_mesh(gm); c=cen[i]
    for j in np.argsort(np.linalg.norm(cen-c,axis=1))[1:22]: bmesh.ops.bisect_plane(b_,geom=b_.verts[:]+b_.edges[:]+b_.faces[:],plane_co=tuple((c+cen[j])/2),plane_no=tuple(cen[j]-c),clear_outer=True)
    b_.verts.index_update(); p=np.array([q.co[:] for q in b_.verts]); q=[[w_.index for w_ in x_.verts] for x_ in b_.faces]; b_.free(); return p,q
SH=mat('shard',(.93,1,1),.02,0,Transmission_Weight=1.0,IOR=1.42)[0]; HIT=Vector((BP[0],0,BP[2]-.26)); f0=round(T_BULB*FPS)
for i in range(len(cen)):
    p,q=piece(i)
    if len(q)<2: continue
    c=p.mean(0); o=obj('shard',p-c,q,SH,True,RACK); m=o.modifiers.new('t','SOLIDIFY'); m.thickness=.011; m=o.modifiers.new('e','EDGE_SPLIT'); m.split_angle=.6; P0=Vector(c)+Vector(BP); d=(P0-HIT).normalized(); d=(d+Vector(rng.normal(0,.35,3))).normalized(); far=float(rng.uniform(.35,1.35)); spin=Vector(rng.normal(0,1,3)); rise=float(rng.uniform(.10,.55))
    for k in range(0,66):
        t=k/FPS; u=min(1,t/.17); P=P0.lerp(HIT+d*.07,u**2.4)
        if t>.17: w_=t-.17; e=1-math.exp(-w_*5.5); P=HIT+d*(.07+far*e)+Vector((0,0,rise*w_*w_+(1.6*w_ if False else 0)))
        o.location=P; o.rotation_euler=spin*(.15*u+(2.6*(1-math.exp(-max(0,t-.17)*2.2)))); o.keyframe_insert('location',frame=f0+k); o.keyframe_insert('rotation_euler',frame=f0+k)
    o.hide_render=True; o.keyframe_insert('hide_render',frame=f0-1); o.hide_render=False; o.keyframe_insert('hide_render',frame=f0); o.hide_render=True; o.keyframe_insert('hide_render',frame=f0+66)
burst(HIT,T_BULB+.17,170,.62,(.006,.030),.9)
SW=bpy.data.materials.new('shock'); SW.use_nodes=True; n=SW.node_tree; n.nodes.clear(); o_=N(n,'OutputMaterial'); tr=N(n,'BsdfTransparent'); em=N(n,'Emission'); ad=N(n,'AddShader'); em.inputs[0].default_value=(.55,.90,1,1); lw=N(n,'LayerWeight'); lw.inputs[0].default_value=.5; SG=N(n,'Value')      # clear, with a bright rim that fades as it grows
n.links.new(math_(n,'MULTIPLY',math_(n,'POWER',lw.outputs['Facing'],5.0),SG.outputs[0]),em.inputs[1]); n.links.new(tr.outputs[0],ad.inputs[0]); n.links.new(em.outputs[0],ad.inputs[1]); n.links.new(ad.outputs[0],o_.inputs[0]); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=5,radius=1); me=bpy.data.meshes.new('shock'); bm.to_mesh(me); me.shade_smooth(); me.materials.append(SW); o=bpy.data.objects.new('shock',me); sc.collection.objects.link(o); o.location=HIT; o.visible_shadow=o.visible_glossy=o.visible_diffuse=False
for k in range(0,15):
    SG.outputs[0].default_value=.75*max(0,1-k/13)**1.5; SG.outputs[0].keyframe_insert('default_value',frame=f0+5+k); q=.05+k*.17; o.scale=(q,q,q); o.keyframe_insert('scale',frame=f0+5+k)
o.hide_render=True; o.keyframe_insert('hide_render',frame=f0+4); o.hide_render=False; o.keyframe_insert('hide_render',frame=f0+5); o.hide_render=True; o.keyframe_insert('hide_render',frame=f0+19)
# ---------- sway and camera ----------
for f in range(0,NF+3,3): t=f/FPS; k=1-ss((t-T_LAND+.4)/.5); RACK.rotation_euler=(.025*math.sin(t*.9)*k,.030*math.sin(t*1.25+.6)*k,.10*math.sin(t*.55)*k); RACK.keyframe_insert('rotation_euler',frame=f)
cam=bpy.data.cameras.new('cam'); C=bpy.data.objects.new('cam',cam); sc.collection.objects.link(C); sc.camera=C; cam.sensor_fit='VERTICAL'; cam.sensor_height=36; cam.lens=58; cam.dof.use_dof=True; cam.dof.aperture_fstop=1.1
SHOTS=[(0,(CP[0]+.10,0,CP[2]-.05),4.3,.05),(.95,(CP[0]+.12,0,CP[2]-.10),4.7,.05),(1.5,(0,0,.18),11.4,.05),(3.3,(0,0,.15),11.0,.05),(3.8,(BP[0]-.05,0,BP[2]-.15),4.6,.05),(5.4,(BP[0]-.05,0,BP[2]-.15),4.4,.05),
    (5.9,(LP[0]+.05,0,LP[2]+.36),4.3,.03),(7.2,(LP[0]+.05,0,LP[2]+.42),3.7,.03),(7.8,(0,0,.25),11.2,-.02),(9.5,(0,0,.20),10.8,.0),(10.0,(UP[0]-.10,0,UP[2]+.14),5.3,.10),(12.3,(UP[0]-.06,0,UP[2]+.12),4.9,.10),(12.8,(0,0,.1),11.0,.04),(T_LAND,(0,0,-.05),10.6,.03),(16.7,(0,0,-.1),10.4,.05),(17.4,(0,0,.0),4.3,.12),(T_OPEN+.1,(0,0,-.03),4.3,.22),(T_OPEN+.9,(0,0,-.10),4.7,.44),(DUR+.1,(0,0,-.10),4.3,.52)]
for f in range(0,NF+1):
    t=f/FPS
    for (a,p,q,g0),(b_,p2,q2,g1) in zip(SHOTS,SHOTS[1:]):
        if t<=b_: u=ss((t-a)/(b_-a)); break
    L=Vector(p).lerp(Vector(p2),u); d=q+(q2-q)*u; g_=g0+(g1-g0)*u; sh=sum(k*math.exp(-(t-t0)*7) for t0,k in((.30,.05),(T_BULB+.17,.035),(T_LAND,.11)) if t>=t0)
    C.location=L+Vector((.10*d*math.sin(t*.3)+sh*math.sin(t*95),-d*math.cos(g_),d*math.sin(g_)+sh*math.sin(t*83+1))); C.rotation_euler=(L-C.location).to_track_quat('-Z','Y').to_euler(); cam.dof.focus_distance=(L-C.location).length-.25
    C.keyframe_insert('location',frame=f); C.keyframe_insert('rotation_euler',frame=f); cam.dof.keyframe_insert('focus_distance',frame=f)
# ---------- render ----------
R=sc.render; R.engine='CYCLES'; cy=sc.cycles; cy.use_denoising=True; cy.max_bounces=8; cy.transmission_bounces=8; cy.transparent_max_bounces=12; cy.caustics_reflective=False; cy.caustics_refractive=False; cy.sample_clamp_indirect=6; R.resolution_x=1080; R.resolution_y=1920; R.use_motion_blur=True; R.motion_blur_shutter=.32
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; R.use_persistent_data=True
GPU=''                                            # use the graphics card when there is one
for kind in('OPTIX','CUDA'):
    try:
        pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type=kind; pr.get_devices(); gp=[d for d in pr.devices if d.type==kind]
        if gp:
            for d in pr.devices: d.use=d.type==kind
            cy.device='GPU'; GPU=kind; cy.denoiser='OPTIX' if kind=='OPTIX' else 'OPENIMAGEDENOISE'; break
    except Exception as x_: pass
print('device',GPU or 'CPU')
if MODE=='still':
    cy.samples=int(ARGS[0]); R.resolution_percentage=int(ARGS[1])
    for t in ARGS[2:]: sc.frame_set(round(float(t)*FPS)); R.filepath=f'{HERE}/s_{float(t):05.2f}.png'; bpy.ops.render.render(write_still=True)
elif MODE=='track':                               # screen positions (0-1, from the top left) for the text layer
    import json; from bpy_extras.object_utils import world_to_camera_view as wc; out=[]
    P={'can':(CP[0],0,CP[2]-.62),'bulb':(BP[0],0,BP[2]-.26),'balloon':None,'cup':None,'cupfull':(UP[0],0,UP[2]-.68+1.35),'cupbase':(UP[0],0,UP[2]-.68),'cupL':(UP[0]-.46,0,UP[2]-.68+1.35),'cupR':(UP[0]+.46,0,UP[2]-.68+1.35),'cupl':(UP[0]-.28,0,UP[2]-.68),'cupr':(UP[0]+.28,0,UP[2]-.68),'ball':(0,-.02,-.02),'rim':(BALL_D/20,-.02,-.02),'under':(0,-.02,-.02-BALL_D/20)}
    for f in range(NF):
        sc.frame_set(f); t=f/FPS; q=balr(t)/balr(0); P['balloon']=(LP[0],0,LP[2]+.80-.80*q); P['balloon0']=(LP[0],0,LP[2]); P['cup']=(UP[0],0,UP[2]-.68+1.35*cups(t)); row={'t':t,'depth':depth(t),'atm':atm(depth(t)),'balloon_r':q,'cup_s':cups(t)}
        for k,p in P.items(): c=wc(sc,C,RACK.matrix_world@Vector(p)); row[k]=[round(c.x,4),round(1-c.y,4)]
        a=wc(sc,C,RACK.matrix_world@Vector((LP[0]-.60,0,LP[2]))); row['balloon_px']=round(abs(row['balloon0'][0]-a.x),4); out.append(row)
    json.dump({'fps':FPS,'dur':DUR,'t_bulb':T_BULB,'t_sub':tsub,'t_land':T_LAND,'t_open':T_OPEN,'rows':out},open(HERE+'/track.json','w'))
elif MODE=='frames':                              # stops by itself after [seconds]; run it again to carry on
    import os,time; cy.samples=int(ARGS[0]); R.resolution_percentage=int(ARGS[1]); a_,b_=int(ARGS[2]),int(ARGS[3]); lim=float(ARGS[4]) if len(ARGS)>4 else 1e9; t0=time.time(); done=0; os.makedirs(HERE+'/fr',exist_ok=True)
    for f in range(a_,b_+1):
        p=f'{HERE}/fr/{f:04d}.png'
        if os.path.exists(p): continue
        if time.time()-t0>lim: break
        sc.frame_set(f); R.filepath=HERE+'/part.png'; bpy.ops.render.render(write_still=True); os.replace(HERE+'/part.png',p); done+=1
    left=sum(not os.path.exists(f'{HERE}/fr/{f:04d}.png') for f in range(a_,b_+1)); print(f'RENDERED {done} in {time.time()-t0:.0f} s, LEFT {left}')
