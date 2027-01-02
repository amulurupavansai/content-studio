# blender -b --factory-startup --python scene.py -- <folder> still <samples> <percent> <t> [<t> ...]                test frames at the given seconds
# blender -b --factory-startup --python scene.py -- <folder> frames <samples> <percent> <first> <last> [seconds]   numbered frames into <folder>/fr/, carries on where it stopped
# blender -b --factory-startup --python scene.py -- <folder> redo <samples> <first> <last> [seconds] [names]              only the areas around what melts (and the cloud frames in full), into <folder>/redo/ (post.py lays them over fr/)
# blender -b --factory-startup --python scene.py -- <folder> track                                                 writes track.json for post.py
# <folder> holds melt_choc.npz, melt_duck.npz, melt_tin.npz, melt_lead.npz from melt.py.
# Five things on one rack fall through the air of Venus. 1 unit = 10 cm.
import bpy, bmesh, math, sys, numpy as np
from mathutils import Vector, noise
HERE,MODE,*ARGS=sys.argv[sys.argv.index('--')+1:]
FPS=30; DUR=20.4; NF=round(DUR*FPS); TAU=2*math.pi
sc=bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc.render.fps=FPS; sc.frame_start=0; sc.frame_end=NF-1
rng=np.random.default_rng(11)
# ---------- facts ----------
TABLE=[(0,462,92.1),(5,424,66.65),(10,385,47.39),(15,348,33.04),(20,306,22.52),(25,264,14.93),(30,222,9.851),(35,180,5.917),(40,143,3.501),(45,110,1.979),(50,75,1.066),(55,27,.5314),(60,-10,.2357)]   # km, C, atm: standard Venus atmosphere (en.wikipedia.org/wiki/Atmosphere_of_Venus)
def air(km):
    for (a,p,q),(b,p2,q2) in zip(TABLE,TABLE[1:]):
        if km<=b: u=(km-a)/(b-a); return p+(p2-p)*u, math.exp(math.log(q)+(math.log(q2)-math.log(q))*u)
MELT=dict(choc=34,duck=130,tin=232,lead=327.5)       # C: cocoa butter 34, high-density polyethylene about 130, tin 231.9, lead 327.5. Window glass only softens near 560
def km_at(c): return next(k/1000 for k in range(60000,0,-1) if air(k/1000)[0]>=c)
KM={k:km_at(c) for k,c in MELT.items()}
T0=dict(choc=.10,duck=4.55,tin=7.95,lead=9.75); T_LAND=13.3; T_SHIP=16.6
KEYS=[(0,KM['choc']+.05),(.6,KM['choc']-.2),(3.5,50),(T0['duck'],KM['duck']),(6.6,38),(T0['tin'],KM['tin']),(9.0,24.8),(T0['lead'],KM['lead']),(11.2,11.5),(T_LAND,0),(DUR+1,0)]
def alt(t):
    for (a,x),(b,y) in zip(KEYS,KEYS[1:]):
        if t<=b: return x+(y-x)*(t-a)/(b-a)
    return 0
ss=lambda x:(lambda v:v*v*(3-2*v))(min(1,max(0,x))); low=lambda t:ss((t-2.6)/1.6); deep=lambda t:ss((52-alt(t))/52)     # below the clouds; how far down
lerp=lambda a,b,u:tuple(x+(y-x)*u for x,y in zip(a,b))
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
def tube(pts,r,m,name='tube',parent=None):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=4; s=c.splines.new('POLY'); s.points.add(len(pts)-1)
    for q,p in zip(s.points,pts): q.co=(*p,1)
    c.use_fill_caps=True; c.materials.append(m); o=bpy.data.objects.new(name,c); sc.collection.objects.link(o); o.parent=parent; return o
def bake(sock,fn,step=2):
    for f in range(0,NF+step,step): sock.default_value=fn(f/FPS); sock.keyframe_insert('default_value',frame=f)
def show(o,a,b):                                         # visible from frame a up to, not including, frame b
    for f,h in((0,a>0),(a,False),(b,True)):
        if f<=NF: o.hide_render=h; o.keyframe_insert('hide_render',frame=f)
# ---------- sky: bright haze in the clouds, orange gloom below ----------
HZ=lambda t:lerp(lerp((1.0,.56,.10),(1.0,.40,.055),low(t)),(.86,.255,.028),deep(t)*low(t))          # colour of the haze
HG=lambda t:.80-.05*low(t)-.12*deep(t)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; n=w.node_tree; bg=n.nodes['Background']; tc=N(n,'TexCoord'); sp=N(n,'SeparateXYZ'); n.links.new(tc.outputs['Generated'],sp.inputs[0]); up=math_(n,'ADD',math_(n,'MULTIPLY',sp.outputs[2],.5),.5)
r=N(n,'ValToRGB'); r.color_ramp.interpolation='EASE'; e=r.color_ramp.elements; e[0].position=.10; e[0].color=(.10,.085,.075,1); e[1].position=.95; e[1].color=(1.55,1.5,1.4,1)
for p,c in((.40,(.42,.38,.35)),(.52,(.86,.84,.82)),(.66,(1.12,1.10,1.06))): x=e.new(p); x.color=(*c,1)
n.links.new(up,r.inputs[0]); hz=N(n,'RGB'); mx=N(n,'Mix',data_type='RGBA',blend_type='MULTIPLY'); mx.inputs['Factor'].default_value=1; n.links.new(r.outputs[0],mx.inputs[6]); n.links.new(hz.outputs[0],mx.inputs[7]); n.links.new(mx.outputs[2],bg.inputs[0]); bake(hz.outputs[0],lambda t:(*HZ(t),1)); bake(bg.inputs[1],HG)
def hazed(m,k,full=1.0):                                 # fades a far-away material into the haze with distance
    n=m.node_tree; b=n.nodes['Principled BSDF']; o=n.nodes['Material Output']; cd=N(n,'CameraData'); em=N(n,'Emission'); bake(em.inputs[0],lambda t:(*[c*.86 for c in HZ(t)],1)); bake(em.inputs[1],HG); mi=N(n,'MixShader'); f=N(n,'Value'); bake(f.outputs[0],k if callable(k) else lambda t:k)
    n.links.new(math_(n,'MULTIPLY',math_(n,'SUBTRACT',1,math_(n,'EXPONENT',math_(n,'MULTIPLY',math_(n,'MULTIPLY',cd.outputs['View Distance'],-1),f.outputs[0]))),full),mi.inputs[0]); n.links.new(b.outputs[0],mi.inputs[1]); n.links.new(em.outputs[0],mi.inputs[2]); n.links.new(mi.outputs[0],o.inputs[0])
# clouds: soft noisy cards that stream upwards and thin out to nothing as we drop below them
CLR=(156,208); thin=lambda t:1-ss((t*FPS-CLR[0])/(CLR[1]-CLR[0]))
def cloud(col,gain,seed):
    m=bpy.data.materials.new('cloud'); m.use_nodes=True; n=m.node_tree; n.nodes.clear(); o=N(n,'OutputMaterial'); tr=N(n,'BsdfTransparent'); em=N(n,'Emission'); mi=N(n,'MixShader'); t=N(n,'TexCoord'); g=N(n,'TexGradient',gradient_type='SPHERICAL'); n.links.new(t.outputs['Object'],g.inputs[0]); q=N(n,'TexNoise',noise_dimensions='4D'); q.inputs['W'].default_value=seed; q.inputs['Scale'].default_value=1.7; q.inputs['Detail'].default_value=7; q.inputs['Roughness'].default_value=.55; n.links.new(t.outputs['Object'],q.inputs['Vector'])
    a=math_(n,'MULTIPLY',math_(n,'MULTIPLY',math_(n,'POWER',g.outputs[0],1.3),math_(n,'MAXIMUM',math_(n,'SUBTRACT',q.outputs[0],.36),0)),gain); v=N(n,'Value'); bake(v.outputs[0],thin); n.links.new(math_(n,'MULTIPLY',math_(n,'MINIMUM',a,.9),v.outputs[0]),mi.inputs[0]); em.inputs[0].default_value=(*col,1); n.links.new(math_(n,'ADD',.42,math_(n,'MULTIPLY',q.outputs[0],.85)),em.inputs[1]); n.links.new(tr.outputs[0],mi.inputs[1]); n.links.new(em.outputs[0],mi.inputs[2]); n.links.new(mi.outputs[0],o.inputs[0]); return m
CL=[cloud(c,4.6,i*3.1) for i,c in enumerate([(1.0,.62,.16),(1.0,.52,.10),(1.0,.76,.32)])]
speed=lambda t:(7+6*ss(t/3)+5*ss((t-11.4)/1.3))*(1-.55*sum(ss((t-a+.2)/.3)*(1-ss((t-a-1.9)/.4)) for a in T0.values())) if t<T_LAND else 0
pos=np.concatenate([[0],np.cumsum([speed(f/FPS)/FPS for f in range(NF+1)])])
for i in range(46):
    far=i%6!=0; y=float(rng.uniform(4,26)) if far else float(rng.uniform(-4.5,-2.5)); s=float(rng.uniform(3,7)) if far else float(rng.uniform(1.2,2.2)); z0=float(rng.uniform(-46,6)); x=float(rng.uniform(-9,9))*(1 if far else .35)
    if not far: x=math.copysign(1.9+abs(x)*.4,x); s*=.8            # the ones in front stay at the sides, off the objects
    o=obj('cloud',[(-1,0,-1),(1,0,-1),(1,0,1),(-1,0,1)],[(0,1,2,3)],CL[i%3],False); o.scale=(s*1.5,1,s); o.visible_shadow=o.visible_diffuse=False; k=.55 if y>14 else 1
    for f in range(0,CLR[1]+1): o.location=(x,y,z0+pos[f]*1.15*k); o.keyframe_insert('location',frame=f)
    show(o,0,CLR[1])
# ---------- light: a soft glow from above, never a sharp sun ----------
def area(name,loc,look,size,col,en,sy=None,parent=None):
    l=bpy.data.lights.new(name,'AREA'); l.size=size; l.shape='RECTANGLE' if sy else 'SQUARE'
    if sy: l.size_y=sy
    o=bpy.data.objects.new(name,l); sc.collection.objects.link(o); o.parent=parent; o.location=loc; o.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False
    for f in range(0,NF+3,3): l.energy=en(f/FPS); l.color=col(f/FPS); l.keyframe_insert('energy',frame=f); l.keyframe_insert('color',frame=f)
    return o
SUNC=lambda t:lerp((1,.90,.70),(1,.60,.28),low(t)); COOL=lambda t:lerp((1,.95,.88),(.92,.95,1.0),low(t))          # a neutral fill, so metal still reads as metal
area('top',(-2.2,-3.6,7.5),(0,0,0),4.5,SUNC,lambda t:950-150*deep(t)); area('rim',(3.8,5.2,3.5),(0,0,0),3.2,SUNC,lambda t:760-100*deep(t)); area('rim2',(-4.6,4.4,.5),(0,0,0),2.6,SUNC,lambda t:260)
area('front',(1.6,-9.5,1.0),(0,0,-.2),3.4,COOL,lambda t:260+170*low(t))
# ---------- rack ----------
RACK=empty('rack'); STEEL=mat('steel',(.115,.115,.12),.36,.95)[0]; DISH=mat('dish',(.30,.30,.31),.30,.95)[0]; BLACK=mat('black',(.018,.018,.02),.45)[0]; CORD=mat('cord',(.05,.05,.055),.5,.6)[0]
W,H=1.66,2.62; POS=dict(choc=(-.84,0,-.70),duck=(.84,0,-.70),tin=(-.84,0,-2.50),lead=(.84,0,-2.50),glass=(0,0,.98)); SCL=dict(choc=1,duck=1,tin=.90,lead=1)
for a,b in [((-W,.0,-H),(-W,.0,H)),((W,.0,-H),(W,.0,H)),((-W,.0,H),(W,.0,H)),((-W,.0,-H),(W,.0,-H)),((-W,0,-.80),(W,0,-.80)),((-W,0,.88),(W,0,.88))]: tube([a,b],.052,STEEL,'bar',RACK)
for x in(-W,W):
    for z in(-H,-.80,.88,H): v,f=lathe([(0,-.09),(.07,-.075),(.09,-.03),(.09,.03),(.07,.075),(0,.09)],24); o=obj('knuckle',v,f,BLACK,parent=RACK); o.location=(x,0,z); o.rotation_euler=(math.pi/2,0,0)
tube([(-W,0,H),(0,0,H+1.5),(W,0,H)],.020,CORD,'bridle',RACK); tube([(0,0,H+1.5),(0,0,H+40)],.028,CORD,'line',RACK)
for k,(x,y,z) in POS.items():
    s=.52 if k=='glass' else SCL.get(k,1); v,f=lathe([(0,-.05),(.60,-.05),(.64,-.03),(.66,.035),(.635,.04),(.61,.0),(0,0)],72); o=obj('dish',[(a*s,b*s,c) for a,b,c in v],f,DISH,parent=RACK); o.location=(x,y,z); m=o.modifiers.new('e','EDGE_SPLIT'); m.split_angle=.9
# ---------- the four that melt: one mesh per simulated frame ----------
MAT=dict(choc=mat('choc',(.085,.026,.011),.30,0,Coat_Weight=.25,Subsurface_Weight=.05),duck=mat('duck',(1.0,.66,.004),.26,0,Coat_Weight=.4),tin=mat('tin',(.52,.72,1.0),.30,1),lead=mat('lead',(.13,.19,.30),.36,1))
def patch(k,scale,bump,rv):                              # a little unevenness, so metal and chocolate do not look like plastic
    m,n,b=MAT[k]; g=N(n,'NewGeometry'); t=N(n,'TexNoise'); t.inputs['Scale'].default_value=scale; t.inputs['Detail'].default_value=6; n.links.new(g.outputs['Position'],t.inputs['Vector']); bp=N(n,'Bump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.01; n.links.new(t.outputs[0],bp.inputs['Height']); n.links.new(bp.outputs[0],b.inputs['Normal']); r0=b.inputs['Roughness'].default_value; mr=N(n,'MapRange'); mr.inputs[1].default_value=.3; mr.inputs[2].default_value=.7; mr.inputs[3].default_value=r0-rv; mr.inputs[4].default_value=r0+rv; n.links.new(t.outputs[0],mr.inputs[0]); n.links.new(mr.outputs[0],b.inputs['Roughness'])
patch('choc',9,.10,.08); patch('tin',7,.10,.07); patch('lead',12,.30,.12)
def silver(k,share,more=.10,dry=(.52,.72,1.0),molten=(.30,.42,.58),rough=(.23,.37),gloss=.08):                                     # in an all-orange sky polished tin mirrors only orange and looks like clear glass: add a neutral studio reflection of its own
    n,b=MAT[k][1:]; o=n.nodes['Material Output']; g=N(n,'NewGeometry'); nb=b.inputs['Normal'].links[0].from_socket; v=N(n,'VectorMath',operation='REFLECT'); v2=N(n,'VectorMath',operation='SCALE'); v2.inputs['Scale'].default_value=-1; n.links.new(g.outputs['Incoming'],v2.inputs[0]); n.links.new(v2.outputs[0],v.inputs[0]); n.links.new(nb,v.inputs[1]); sp=N(n,'SeparateXYZ'); n.links.new(v.outputs[0],sp.inputs[0])
    up=math_(n,'ADD',math_(n,'MULTIPLY',sp.outputs[2],.5),.5); wet=lambda t:ss((t-T0[k])/.6); C_=[]      # liquid: darker, with sharper highlights
    for hi,cs in((.17,(.035,.10,.26,.74,.30)),(.17,(.02,.05,.12,.34,.12))):
        r=N(n,'ValToRGB'); r.color_ramp.interpolation='EASE'; e=r.color_ramp.elements; e[0].position=.05; e[0].color=(.05,.055,.065,1); e[1].position=.97; e[1].color=(hi-.01,hi,hi+.01,1); n.links.new(up,r.inputs[0]); C_.append(r.outputs[0])
        for p,c in zip((.44,.53,.63,.76,.87),cs): x=e.new(p); x.color=(c*.97,c*.98,c*1.02,1)
    mx=N(n,'Mix',data_type='RGBA'); bake(mx.inputs['Factor'],wet); n.links.new(C_[0],mx.inputs[6]); n.links.new(C_[1],mx.inputs[7]); em=N(n,'Emission'); n.links.new(mx.outputs[2],em.inputs[0]); bake(b.inputs['Base Color'],lambda t:(*lerp(dry,molten,wet(t)),1)); mr=b.inputs['Roughness'].links[0].from_node; bake(mr.inputs[3],lambda t:rough[0]-gloss*wet(t)); bake(mr.inputs[4],lambda t:rough[1]-gloss*wet(t))
    mi=N(n,'MixShader'); bake(mi.inputs[0],lambda t:share+more*wet(t)); n.links.new(b.outputs[0],mi.inputs[1]); n.links.new(em.outputs[0],mi.inputs[2]); n.links.new(mi.outputs[0],o.inputs[0])
silver('tin',.62); silver('lead',0,.46,(.13,.19,.30),(.15,.20,.28),(.24,.48),.13); bake(MAT['lead'][2].inputs['Normal'].links[0].from_node.inputs['Strength'],lambda t:.30-.24*ss((t-T0['lead'])/.6))      # dull lead turns to bright liquid metal
SIM={}; END={}; PLAY=dict(choc=(64,1.45),duck=(84,1.45),tin=(52,1.25),lead=(48,1.25))      # frames each melt takes, and how gently it starts (1: evenly)
SIT=dict(duck=(.11,6),lead=(.075,12),tin=(.03,4))                      # the first mesh hovers a little: press it flat onto its dish, and let go as the melt takes over
flat=lambda k,i: 1-.28*ss((i/PLAY[k][0]-.3)/.7) if k=='lead' else 1      # molten lead is heavy: it lies a little flatter than the thick liquid that was simulated
sit=lambda k,i: SIT[k][0]*(1-ss((i-2)/(SIT[k][1]-2))) if k in SIT else 0
def fr(k,i): z=SIM[k]; return z[f'v{i}'].astype('f4')/8192,z[f't{i}'].astype('i4'),z[f'l{i}']
for k in MAT:
    SIM[k]=np.load(f'{HERE}/melt_{k}.npz'); a=round(T0[k]*FPS); IDX=[round((int(SIM[k]['n'])-1)*(j/PLAY[k][0])**PLAY[k][1]) for j in range(PLAY[k][0]+1)]; n_=len(IDX); END[k]=(a,n_,IDX)
    for i in range(n_):
        v,lt,li=fr(k,IDX[i]); s_=sit(k,IDX[i]); v[:,2]=np.maximum(v[:,2]-s_,np.minimum(v[:,2],.002)) if s_ else v[:,2]; v[:,2]*=flat(k,i); me=bpy.data.meshes.new(k); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel()); me.loops.add(len(li)); me.loops.foreach_set('vertex_index',li); me.polygons.add(len(lt)); me.polygons.foreach_set('loop_start',np.r_[0,np.cumsum(lt)[:-1]].astype('i4')); me.update(calc_edges=True); me.shade_smooth(); me.materials.append(MAT[k][0])
        o=bpy.data.objects.new(k,me); sc.collection.objects.link(o); o.parent=RACK; o.location=(POS[k][0],0,POS[k][2]-({0:.062,1:.066,2:.030}.get(IDX[i],0) if k=='choc' else 0)); o.scale=(SCL[k],)*3      # the bar's first meshes hover: seat them on the dish, and never let the top rise
        if k=='choc' and i==0: m=o.modifiers.new('e','EDGE_SPLIT'); m.split_angle=.7
        if k=='lead' and i: m=o.modifiers.new('s','SMOOTH'); m.factor=.5; m.iterations=5      # the liquid's mesh has tiny pits that glint on shiny metal
        show(o,0 if i==0 else a+i,a+i+1 if i<n_-1 else NF+9)
from mathutils.bvhtree import BVHTree
def ride(k,o,p0,d,off,tilt=0,sink=0,ax=1):                           # a hard part that rides on the melting surface: keeps its share of the height, pressed on along d
    a,n_,IDX=END[k]; v0=fr(k,0)[0]; top0=v0[:,2].max(); P=[]
    for i in range(n_):
        v,lt,li=fr(k,IDX[i]); v[:,2]*=flat(k,i); s=np.r_[0,np.cumsum(lt)]; tr=BVHTree.FromPolygons(v.tolist(),[li[s[j]:s[j+1]].tolist() for j in range(len(lt))]); body=v[v[:,2]>-.02]; q=np.sort(body[:,2])[-max(3,len(body)//200)]/np.sort(v0[:,2])[-max(3,len(v0)//200)]; z=max(.05,p0[2]*q); D=Vector(d).normalized(); c=Vector((p0[0]*(.55+.45*q) if d[0]==0 else 0,p0[1] if d[1]==0 else 0,z)); h=tr.ray_cast(c-D*2.2,D)
        if h[0] is None: h=tr.find_nearest(Vector((p0[0],p0[1],z)))
        P.append((h[0]-D*off,1-q))
    for i in range(n_):
        w_=[P[j] for j in range(max(0,i-3),min(n_,i+4))]; c=sum((x[0] for x in w_),Vector())/len(w_); q=sum(x[1] for x in w_)/len(w_); c.z-=sit(k,IDX[i])+sink*q; o.location=c; o.rotation_euler[ax]=tilt*q; f=a+i; o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_euler',frame=f)
DK=empty('duckparts',RACK); DK.location=POS['duck']; OR=mat('beak',(.86,.16,.012),.3,0,Coat_Weight=.4)[0]; EYE=mat('eye',(.006,.006,.008),.08)[0]; WHT=mat('white',(.9,.9,.88),.2)[0]
bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=40,v_segments=24,radius=1); sph=bpy.data.meshes.new('sph'); bm.to_mesh(sph); bm.free(); sph.shade_smooth()
def blob(m,s,parent): me=sph.copy(); me.materials.append(m); o=bpy.data.objects.new('blob',me); sc.collection.objects.link(o); o.parent=parent; o.scale=s; return o
BK=empty('beak',DK); b1=blob(OR,(.155,.15,.046),BK); b1.location=(-.03,0,.03); b1.rotation_euler=(0,.10,0); b2=blob(OR,(.125,.125,.037),BK); b2.location=(0,0,-.045); b2.rotation_euler=(0,-.12,0)
DK.scale=(1,1,1); ride('duck',BK,(-.49,0,.82),(1,0,0),.02,-.9)
for sx in(-1,1): e_=empty('eye',DK); blob(WHT,(.073,.027,.082),e_); q=blob(EYE,(.047,.028,.054),e_); q.location=(-.012,.012*sx,-.004); ride('duck',e_,(-.34,.21*sx,.93),(0,-sx,0),-.004,-.3,.16*(sx>0))      # the far eye goes under
LP=empty('loop',RACK); LP.location=POS['lead']; BR=mat('brass',(.62,.40,.13),.25,1)[0]; q=tube([(.095*math.cos(TAU*i/40),0,.095*math.sin(TAU*i/40)) for i in range(41)],.022,BR,'ring',empty('ringp',LP)); ride('lead',q.parent,(0,0,1.19),(0,0,-1),.055,1.45,.07,0)
# ---------- the one that does not: a thin wine glass ----------
GL,n,b=mat('glass',(1,1,1),.0,0,Transmission_Weight=1.0,IOR=1.50); G0=POS['glass']
def smooth(p,k=8):
    p=np.array(p,float); q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); o=[]
    for i in range(1,len(q)-2):
        a,b,c,d=q[i-1:i+3]
        for u in np.arange(k)/k: o.append(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    o.append(p[-1]); return [(max(0,float(x)),float(z)) for x,z in o]
outer=smooth([(.31,.012),(.30,.022),(.17,.040),(.06,.075),(.034,.15),(.030,.36),(.034,.52),(.075,.60),(.21,.70),(.315,.86),(.335,1.03),(.305,1.22),(.262,1.40)]); inner=smooth([(.252,1.40),(.294,1.22),(.323,1.03),(.303,.865),(.20,.715),(.07,.635),(0,.622)])
v,f=lathe([(0,.0),(.30,.0)]+outer+[(.257,1.408)]+inner,96); GLASS=obj('glass',v,f,GL,parent=RACK); GLASS.location=(G0[0],G0[1],G0[2]+.004)
# it rocks on its foot when the rack lands, then settles
for f in range(round(T_LAND*FPS)-1,round((T_LAND+1.7)*FPS)):
    t=max(0,f/FPS-T_LAND); a_=.20*math.exp(-t*2.6)*math.sin(t*(11+7*t)); foot=math.copysign(.30,a_); GLASS.rotation_euler=(0,a_,0); GLASS.location=(G0[0]+foot*(1-math.cos(a_)),G0[1],G0[2]+.004+.30*abs(math.sin(a_))); GLASS.keyframe_insert('rotation_euler',frame=f); GLASS.keyframe_insert('location',frame=f)
# ---------- fine acid mist streaming past ----------
MI=mat('mist',(1,.86,.6),.9)[0]; b=MI.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(1,.72,.38,1); bake(b.inputs['Emission Strength'],lambda t:.75-.35*deep(t))
def specks(name,count,box,size):
    L=36; c=rng.uniform([b[0] for b in box]+[-L/2],[b[1] for b in box]+[L/2],(count,3)); s=rng.uniform(*size,count); d=np.array([(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]); v=(c[:,None]+d[None]*s[:,None,None]).reshape(-1,3); q=(np.array([(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)])[None]+6*np.arange(count)[:,None,None]).reshape(-1,3)
    for k in(0,1):
        o=obj(name,v,q,MI); o.visible_shadow=False
        for f in range(0,NF+1): o.location=(0,0,(pos[f]+k*L)%(2*L)-L); o.keyframe_insert('location',frame=f)
specks('far',1500,((-7,7),(1.5,11)),(.006,.014)); specks('near',110,((-2.6,2.6),(-5.5,-1)),(.003,.007))
# ---------- the ground: cracked flat slabs, like the ones Venera 13 photographed ----------
ROCK,n,b=mat('rock',(.115,.070,.042),.88); tc=N(n,'TexCoord'); t_=N(n,'TexNoise'); t_.inputs['Scale'].default_value=2.2; t_.inputs['Detail'].default_value=10; n.links.new(tc.outputs['Object'],t_.inputs['Vector']); bp=N(n,'Bump'); bp.inputs['Strength'].default_value=.75; bp.inputs['Distance'].default_value=.10; n.links.new(t_.outputs[0],bp.inputs['Height']); n.links.new(bp.outputs[0],b.inputs['Normal']); cr=N(n,'ValToRGB'); e=cr.color_ramp.elements; e[0].position=.32; e[0].color=(.055,.032,.020,1); e[1].position=.70; e[1].color=(.185,.110,.062,1); n.links.new(t_.outputs[0],cr.inputs[0]); n.links.new(cr.outputs[0],b.inputs['Base Color'])
nx,ny=300,420; X,Y=np.meshgrid(np.linspace(-26,26,nx),-9+np.linspace(0,1,ny)**1.9*92); P=np.c_[X.ravel(),Y.ravel()]; seeds=np.c_[rng.uniform(-28,28,620),-10+rng.uniform(0,1,620)**1.6*96]; sh=rng.uniform(-.16,.26,620); tl=rng.normal(0,.035,(620,2)); Z=np.empty(len(P))
wob=np.array([(noise.noise(Vector((x*.8,y*.8,1))),noise.noise(Vector((x*.8,y*.8,7)))) for x,y in P])*.45
for i in range(0,len(P),6000):
    q=P[i:i+6000]+wob[i:i+6000]; d=np.linalg.norm(q[:,None]-seeds[None],axis=2); o_=np.argsort(d,axis=1)[:,:2]; d1,d2=np.take_along_axis(d,o_,1).T; k=o_[:,0]; edge=np.clip((d2-d1)/.26,0,1); Z[i:i+6000]=-.42+(.42+sh[k]+((q-seeds[k])*tl[k]).sum(1))*(edge*edge*(3-2*edge))
Z+=np.array([.05*noise.noise(Vector((x*2.1,y*2.1,3))) for x,y in P]); Z*=1-.85*np.exp(-((P[:,0]/2.3)**2+(P[:,1]/1.0)**2)); i=np.arange((ny-1)*nx).reshape(ny-1,nx)[:,:-1].ravel(); FLOOR=obj('floor',np.c_[P,Z],np.c_[i,i+1,i+nx+1,i+nx],ROCK); hazed(ROCK,lambda t:.018+.030*(1-ss((t-T_LAND-1.0)/1.8)))
# the lander, 2.7 m tall, waiting in the haze
SHIP=empty('ship',FLOOR); SHIP.location=(8.2,78,0); SHIP.rotation_euler=(0,.02,.35)
ALU=mat('alu',(.74,.74,.74),.42,.6)[0]; DARK=mat('dark',(.10,.085,.075),.6,.4)[0]; CREAM=mat('cream',(.86,.84,.80),.6)[0]
for m in(ALU,DARK,CREAM): hazed(m,lambda t:.0042+.060*(1-ss((t-T_SHIP+1.4)/1.6)))
def part(prof,m,n_=72,at_=(0,0,0)): v,f=lathe(prof,n_); o=obj('part',v,f,m,parent=SHIP); o.location=at_; q=o.modifiers.new('e','EDGE_SPLIT'); q.split_angle=.6; return o
part([(5.2,.0),(7.6,.0),(8.1,.5),(8.1,1.5),(7.7,2.0),(5.4,2.0),(5.0,1.4),(5.0,.4),(5.2,0)],DARK)                       # landing ring
for i in range(30): a=TAU*i/30; o=obj('tooth',[(x,y,z) for x in(-.22,.22) for y in(0,.75) for z in(0,1.1)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],ALU,False,SHIP); o.location=(8.0*math.cos(a),8.0*math.sin(a),.3); o.rotation_euler=(0,0,a-math.pi/2)
part([(5.0*math.sin(math.pi*i/40),8.6-5.0*math.cos(math.pi*i/40)) for i in range(41)],CREAM)                           # pressure sphere
part([(0,13.4),(3.2,13.4),(3.2,15.2),(10.4,15.2),(10.7,15.5),(10.4,15.9),(3.0,15.9),(3.0,16.6),(0,16.6)],ALU,96)       # braking disc
part([(0,16.6),(3.6,16.6),(3.6,22.4),(3.3,22.7),(0,22.7)],CREAM); [part([(3.62,16.9+k*.95),(3.86,17.0+k*.95),(3.62,17.1+k*.95)],DARK) for k in range(6)]; part([(0,22.7),(1.2,22.7),(1.2,24.2),(0,24.2)],DARK)
for i in range(12): a=TAU*i/12; b_=a+TAU/24; tube([(6.6*math.cos(a),6.6*math.sin(a),1.9),(4.6*math.cos(b_),4.6*math.sin(b_),6.6)],.20,ALU,'strut',SHIP); tube([(6.6*math.cos(a+TAU/12),6.6*math.sin(a+TAU/12),1.9),(4.6*math.cos(b_),4.6*math.sin(b_),6.6)],.20,ALU,'strut',SHIP)
for a in(-1.9,-1.2): part([(0,0),(.75,0),(.75,1.1),(.55,1.3),(0,1.3)],DARK,40,(5.0*math.cos(a),5.0*math.sin(a),9.6)).rotation_euler=(math.pi/2,0,a+math.pi/2)
l=bpy.data.lights.new('shipl','AREA'); l.size=30; l.color=(1,.88,.72); l.energy=150000; o=bpy.data.objects.new('shipl',l); sc.collection.objects.link(o); o.parent=FLOOR; o.location=(-20,50,44); o.rotation_euler=(Vector((8,78,10))-o.location).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False
A_=round((T_LAND-1.3)*FPS)
SHIP.scale=(1.115,)*3                                    # 2.7 m tall
for f in range(A_,NF+1): u=max(0,T_LAND-f/FPS); FLOOR.location=(0,0,-H-.03-16*u*min(1,u/.35)); FLOOR.keyframe_insert('location',frame=f)
for o in [FLOOR,bpy.data.objects['shipl']]: show(o,A_,NF+9)
for o in SHIP.children: show(o,round((T_LAND+.25)*FPS),NF+9)          # hidden until the dust is up
# dust kicked up by the landing
PUFF=bpy.data.materials.new('puff'); PUFF.use_nodes=True; n=PUFF.node_tree; n.nodes.clear(); o_=N(n,'OutputMaterial'); vs=N(n,'VolumePrincipled'); vs.inputs['Color'].default_value=(.72,.42,.20,1); tc=N(n,'TexCoord'); t_=N(n,'TexNoise'); t_.inputs['Scale'].default_value=1.6; t_.inputs['Detail'].default_value=5; n.links.new(tc.outputs['Object'],t_.inputs['Vector']); g_=N(n,'TexGradient',gradient_type='SPHERICAL'); n.links.new(tc.outputs['Object'],g_.inputs[0]); GA=N(n,'Value'); bake(GA.outputs[0],lambda t:0 if t<T_LAND else 6*math.exp(-(t-T_LAND)*.9),1)
n.links.new(math_(n,'MULTIPLY',math_(n,'MULTIPLY',math_(n,'MAXIMUM',math_(n,'SUBTRACT',t_.outputs[0],.42),0),math_(n,'MULTIPLY',g_.outputs[0],5)),GA.outputs[0]),vs.inputs['Density']); n.links.new(vs.outputs[0],o_.inputs['Volume']); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=4,radius=1); me=bpy.data.meshes.new('puff'); bm.to_mesh(me); me.materials.append(PUFF); PF=bpy.data.objects.new('puff',me); sc.collection.objects.link(PF)
for f in range(round(T_LAND*FPS),NF+1,2): t=f/FPS-T_LAND; e_=1-math.exp(-t*2); PF.scale=(1.7+2.4*e_,.9+1.6*e_,.35+.95*e_); PF.location=(0,0,-H-.1+.3*e_); PF.keyframe_insert('scale',frame=f); PF.keyframe_insert('location',frame=f)
show(PF,round(T_LAND*FPS),round((T_LAND+3.4)*FPS))
# ---------- sway and camera ----------
for f in range(0,NF+3,3): t=f/FPS; k=1-ss((t-T_LAND+.4)/.5); RACK.rotation_euler=(.018*math.sin(t*.9)*k,.024*math.sin(t*1.25+.6)*k,.08*math.sin(t*.55)*k); RACK.keyframe_insert('rotation_euler',frame=f)
cam=bpy.data.cameras.new('cam'); C=bpy.data.objects.new('cam',cam); sc.collection.objects.link(C); sc.camera=C; cam.sensor_fit='VERTICAL'; cam.sensor_height=36; cam.lens=58; cam.dof.use_dof=True; cam.dof.aperture_fstop=1.2; cam.clip_end=400
at=lambda k,dx=0,dz=.5:(POS[k][0]+dx,0,POS[k][2]+dz)
SHOTS=[(0,at('choc',.03,.46),5.2,.10),(1.75,at('choc',.03,.36),4.9,.10),(2.25,(0,0,.10),14.9,.04),(3.95,(0,0,.10),14.6,.04),(4.45,at('duck',-.03,.26),5.1,.10),(6.5,at('duck',-.02,.16),5.0,.13),(7.0,(0,0,.22),13.4,.03),(7.35,(0,0,.22),13.3,.03),
    (7.85,at('tin',.03,.43),5.8,.07),(9.15,at('tin',.03,.22),5.1,.11),(9.7,at('lead',-.02,.37),5.4,.09),(11.2,at('lead',-.02,.18),5.0,.13),      # tin and lead go in one move, no pulling back between them
    (11.75,(0,0,.14),13.3,.05),(T_LAND,(0,0,.10),13.0,.05),(T_LAND+.8,(0,0,.14),12.8,.05),(T_LAND+1.4,(0,0,1.50),5.1,.07),(T_SHIP-.25,(0,0,1.52),4.8,.07),(T_SHIP+.6,(.60,0,1.52),7.8,-.10),(DUR+.1,(.62,0,1.55),7.4,-.11)]
for f in range(0,NF+1):
    t=f/FPS
    for (a,p,q,g0),(b_,p2,q2,g1) in zip(SHOTS,SHOTS[1:]):
        if t<=b_: u=ss((t-a)/(b_-a)); break
    L=Vector(p).lerp(Vector(p2),u); d=q+(q2-q)*u; g_=g0+(g1-g0)*u; s_=.12*math.exp(-(t-T_LAND)*7) if t>=T_LAND else 0; far=ss((t-T_SHIP-.35)/.7)
    C.location=L+Vector((.09*d*math.sin(t*.3)+s_*math.sin(t*95),-d*math.cos(g_),d*math.sin(g_)+s_*math.sin(t*83+1))); C.rotation_euler=(L-C.location).to_track_quat('-Z','Y').to_euler(); cam.dof.focus_distance=((L-C.location).length-.2)*(1-far)+80*far; cam.dof.aperture_fstop=1.2+2.6*far
    C.keyframe_insert('location',frame=f); C.keyframe_insert('rotation_euler',frame=f); cam.dof.keyframe_insert('focus_distance',frame=f); cam.dof.keyframe_insert('aperture_fstop',frame=f)
# ---------- render ----------
R=sc.render; R.engine='CYCLES'; cy=sc.cycles; cy.use_denoising=True; cy.max_bounces=8; cy.transmission_bounces=8; cy.transparent_max_bounces=24; cy.caustics_reflective=False; cy.caustics_refractive=False; cy.sample_clamp_indirect=6; R.resolution_x=1080; R.resolution_y=1920; R.use_motion_blur=True; R.motion_blur_shutter=.32
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; R.use_persistent_data=True; GPU=''
for kind in('OPTIX','CUDA'):
    try:
        pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type=kind; pr.get_devices(); gp=[d for d in pr.devices if d.type==kind]
        if gp:
            for d in pr.devices: d.use=d.type==kind
            cy.device='GPU'; GPU=kind; cy.denoiser='OPTIX' if kind=='OPTIX' else 'OPENIMAGEDENOISE'; break
    except Exception: pass
print('device',GPU or 'CPU',{k:round(v,1) for k,v in KM.items()})
if MODE=='still':
    cy.samples=int(ARGS[0]); R.resolution_percentage=int(ARGS[1])
    for t in ARGS[2:]: sc.frame_set(round(float(t)*FPS)); R.filepath=f'{HERE}/s_{float(t):05.2f}.png'; bpy.ops.render.render(write_still=True)
elif MODE=='track':                                      # screen positions (0-1, from the top left) for the text layer
    import json; from bpy_extras.object_utils import world_to_camera_view as wc; out=[]
    for f in range(NF):
        sc.frame_set(f); t=f/FPS; T,A=air(alt(t)); row={'t':t,'km':alt(t),'c':T,'atm':A}
        for k,p in POS.items(): c=wc(sc,C,RACK.matrix_world@Vector((p[0],0,p[2]-.02))); row[k]=[round(c.x,4),round(1-c.y,4)]; c=wc(sc,C,RACK.matrix_world@Vector((p[0],0,p[2]+(1.4 if k=='glass' else 1.3)))); row[k+'_top']=[round(c.x,4),round(1-c.y,4)]
        out.append(row)
    json.dump({'fps':FPS,'dur':DUR,'t0':T0,'t_land':T_LAND,'t_ship':T_SHIP,'melt':MELT,'km':KM,'rows':out},open(HERE+'/track.json','w'))
elif MODE=='redo':                                       # for when only the melts changed after most frames were done
    import os,time,glob; from bpy_extras.object_utils import world_to_camera_view as wc; cy.samples=int(ARGS[0]); a_,b_=int(ARGS[1]),int(ARGS[2]); lim=float(ARGS[3]) if len(ARGS)>3 else 1e9; t0=time.time(); done=0; os.makedirs(HERE+'/redo',exist_ok=True); ONLY=ARGS[4].split(',') if len(ARGS)>4 else list(MAT); R.use_border=True; R.use_crop_to_border=True; FROM=dict(choc=0,duck=END['duck'][0]-1,tin=END['tin'][0]-1,lead=END['lead'][0]-1); TALL={k:v for k,v in dict(choc=1.55,duck=1.25,tin=1.62,lead=1.36).items() if k in ONLY}; left=0
    for f in range(a_,b_+1):
        if glob.glob(f'{HERE}/redo/{f:04d}_*.png'): continue
        if time.time()-t0>lim: left+=1; continue
        box=[]
        for k in TALL:
            if f<FROM[k]: continue
            q=[]
            for g in(f-1,f,f+1): sc.frame_set(max(0,g)); q+=[wc(sc,C,RACK.matrix_world@Vector((POS[k][0]+x,y,POS[k][2]+z))) for x in(-.90,.90) for y in(-.80,.80) for z in(-.34,TALL[k] if f<END[k][0]+40 else .85)]
            x0,x1,y0,y1=min(c.x for c in q)*1080-24,max(c.x for c in q)*1080+24,min(1-c.y for c in q)*1920-24,max(1-c.y for c in q)*1920+24; x0,x1,y0,y1=max(0,int(x0)),min(1080,int(x1)),max(0,int(y0)),min(1920,int(y1))
            if x1-x0>8 and y1-y0>8: box.append((x0,y0,x1,y1))
        if CLR[0]<=f<=CLR[1] and len(ONLY)==4: box=[(0,0,1080,1920)]
        size=lambda b:(b[2]-b[0])*(b[3]-b[1]); one=lambda a,b:(min(a[0],b[0]),min(a[1],b[1]),max(a[2],b[2]),max(a[3],b[3])); go=True
        while go:                                        # two boxes become one when that costs no more
            go=False
            for a in box:
                for b in box:
                    if a!=b and size(one(a,b))<=1.05*(size(a)+size(b)): box=[c for c in box if c not in(a,b)]+[one(a,b)]; go=True; break
                if go: break
        sc.frame_set(f); names=[]
        for n_,(x0,y0,x1,y1) in enumerate(dict.fromkeys(box)): R.border_min_x,R.border_max_x,R.border_min_y,R.border_max_y=(x0+.01)/1080,(x1+.01)/1080,(1920-y1+.01)/1920,(1920-y0+.01)/1920; R.filepath=f'{HERE}/redo/tmp{n_}.png'; bpy.ops.render.render(write_still=True); names.append((R.filepath,f'{HERE}/redo/{f:04d}_{x0}_{y0}_{x1}_{y1}.png'))
        for a,b in names: os.replace(a,b)
        done+=1
    print(f'RENDERED {done} in {time.time()-t0:.0f} s, LEFT {left}')
elif MODE=='frames':                                     # stops by itself after [seconds]; run it again to carry on
    import os,time; cy.samples=int(ARGS[0]); R.resolution_percentage=int(ARGS[1]); a_,b_=int(ARGS[2]),int(ARGS[3]); lim=float(ARGS[4]) if len(ARGS)>4 else 1e9; t0=time.time(); done=0; os.makedirs(HERE+'/fr',exist_ok=True)
    for f in range(a_,b_+1):
        p=f'{HERE}/fr/{f:04d}.png'
        if os.path.exists(p): continue
        if time.time()-t0>lim: break
        sc.frame_set(f); R.filepath=HERE+'/part.png'; bpy.ops.render.render(write_still=True); os.replace(HERE+'/part.png',p); done+=1
    left=sum(not os.path.exists(f'{HERE}/fr/{f:04d}.png') for f in range(a_,b_+1)); print(f'RENDERED {done} in {time.time()-t0:.0f} s, LEFT {left}')
