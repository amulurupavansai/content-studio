# blender -b --factory-startup --python scene.py -- <folder with timing.json> <mode> [...]
#   track                 write track.json (depth and screen position of every labelled point, per frame), no rendering
#   still <t> [<t> ...]   small CPU test frames
#   video <n> <of> [test] render part n of <of> as part<n>.mp4 on the graphics card (falls back to CPU); test = 6 small frames
# Everything is modelled and shaded in this file: no texture files are needed.
# Scale: 1 blender unit = 100 m of depth. Depths and the heights of the Burj Khalifa and Everest are to scale; diver, whale, ship, fish and submersible are enlarged, and every shape is simplified.
import bpy, json, math, sys, numpy as np
from mathutils import Vector, noise
from bpy_extras.object_utils import world_to_camera_view
HERE,MODE,*ARGS=sys.argv[sys.argv.index('--')+1:]
T=json.load(open(HERE+'/timing.json')); L={l['key']:l for l in T['lines']}; DUR=T['dur']; FPS=30; NF=round(DUR*FPS)
st=lambda k:L[k]['start']; en=lambda k:L[k]['end']
say=lambda s:len(s)+12*s.count('. ')+6*s.count(', ')     # same speaking-time estimate as voice.py
def at(key,frag): l=L[key]; return l['start']+(l['end']-l['start'])*say(l['text'][:l['text'].index(frag)])/l['weight']
sc=bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc.render.fps=FPS; sc.frame_start=0; sc.frame_end=NF-1
SCUBA=332.35       # m, guinnessworldrecords.com/world-records/deepest-scuba-dive-male
BURJ=828           # m, guinnessworldrecords.com/world-records/tallest-building
WHALE=2992         # m, journals.plos.org/plosone/article?id=10.1371/journal.pone.0092633
AVERAGE=3682       # m, oceanservice.noaa.gov/facts/oceandepth.html
TITANIC=3800       # m, noaa.gov/office-of-general-counsel/gc-international-section/rms-titanic-history-and-significance
FISH=8336          # m, nhm.ac.uk/discover/news/2023/april/deepest-ever-fish-filmed-depth-8336-metres.html
EVEREST=8848.86    # m, npr.org/2020/12/08/944152693 (Nepal and China survey)
BOTTOM=10935       # m, oceanservice.noaa.gov/facts/oceandepth.html
ss=lambda x:(lambda v:v*v*v*(v*(6*v-15)+10))(min(1,max(0,x)))
lerp=lambda a,b,u:a+(b-a)*u
rng=np.random.default_rng(7)
TAU=2*math.pi

# ---------- materials: principled surface, faded into the colour of the water behind it ----------
def ramp(n,els,interp='LINEAR'):
    r=n.nodes.new('ShaderNodeValToRGB'); r.color_ramp.interpolation=interp; e=r.color_ramp.elements
    while len(e)<len(els): e.new(.5)
    for x,(p,c) in zip(e,els): x.position=p; x.color=(*c,1) if len(c)==3 else c
    return r
WG=bpy.data.node_groups.new('water','ShaderNodeTree'); WG.interface.new_socket('z',in_out='INPUT',socket_type='NodeSocketFloat'); WG.interface.new_socket('Color',in_out='OUTPUT',socket_type='NodeSocketColor')
gi=WG.nodes.new('NodeGroupInput'); go=WG.nodes.new('NodeGroupOutput'); mm=WG.nodes.new('ShaderNodeMath'); mm.operation='MULTIPLY'; mm.inputs[1].default_value=-1/30
rr=ramp(WG,[(0,(.10,.62,.86)),(.05,(.035,.36,.66)),(.14,(.010,.15,.42)),(.24,(.0022,.040,.155)),(.34,(.0004,.0075,.034)),(.48,(.0002,.0022,.011)),(1,(.0001,.0012,.006))],'EASE')
WG.links.new(gi.outputs[0],mm.inputs[0]); WG.links.new(mm.outputs[0],rr.inputs[0]); WG.links.new(rr.outputs[0],go.inputs[0])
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
def mat(name,col=(.5,.5,.5),rough=.6,metal=0,spec=.3,emis=None,power=0,fog=.055):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree; b=n.nodes['Principled BSDF']; out=n.nodes['Material Output']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Specular IOR Level'].default_value=spec
    if emis: b.inputs['Emission Color'].default_value=(*emis,1); b.inputs['Emission Strength'].default_value=power
    if fog:
        g=N(n,'NewGeometry'); s=N(n,'SeparateXYZ'); n.links.new(g.outputs['Position'],s.inputs[0]); w=n.nodes.new('ShaderNodeGroup'); w.node_tree=WG; n.links.new(s.outputs[2],w.inputs[0])
        f=math_(n,'SUBTRACT',1,math_(n,'EXPONENT',math_(n,'MULTIPLY',math_(n,'MAXIMUM',math_(n,'ADD',s.outputs[1],2),0),-fog))); em=N(n,'Emission'); mx=N(n,'MixShader')
        n.links.new(w.outputs[0],em.inputs[0]); n.links.new(f,mx.inputs[0]); n.links.new(b.outputs[0],mx.inputs[1]); n.links.new(em.outputs[0],mx.inputs[2]); n.links.new(mx.outputs[0],out.inputs[0])
    return m,n,b
def noisy(n,b,els,scale=3,detail=4,stretch=(1,1,1),sock='Base Color',bump=0,rough=.6):  # noise -> colour ramp (object space)
    tc=N(n,'TexCoord'); mp=N(n,'Mapping'); mp.inputs['Scale'].default_value=stretch; t=N(n,'TexNoise'); t.inputs['Scale'].default_value=scale; t.inputs['Detail'].default_value=detail; t.inputs['Roughness'].default_value=rough
    r=ramp(n,els); n.links.new(tc.outputs['Object'],mp.inputs[0]); n.links.new(mp.outputs[0],t.inputs['Vector']); n.links.new(t.outputs[0],r.inputs[0])
    if sock: n.links.new(r.outputs[0],b.inputs[sock])
    if bump: bp=N(n,'Bump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.05; n.links.new(t.outputs[0],bp.inputs['Height']); n.links.new(bp.outputs[0],b.inputs['Normal'])
    return tc,t,r
def glow(name,col,strength,fade=None,rim=None,flat=0):   # additive light: never darkens what is behind it. fade=(object z at full, object z at zero)
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree; n.nodes.clear(); out=N(n,'OutputMaterial'); tr=N(n,'BsdfTransparent'); em=N(n,'Emission'); ad=N(n,'AddShader'); em.inputs[0].default_value=(*col,1); v=strength
    if fade:
        s=N(n,'SeparateXYZ'); tc=N(n,'TexCoord'); n.links.new(tc.outputs['Object'],s.inputs[0]); mr=N(n,'MapRange'); mr.inputs[1].default_value=fade[1]; mr.inputs[2].default_value=fade[0]; n.links.new(s.outputs[2],mr.inputs[0]); v=math_(n,'MULTIPLY',math_(n,'POWER',mr.outputs[0],1.8),v)
    if rim is not None:                                 # rim>0: brighter at the silhouette, rim<0: brighter in the middle (soft edges)
        lw=N(n,'LayerWeight'); lw.inputs[0].default_value=.5; f=lw.outputs['Facing']; f=math_(n,'POWER',f if rim>0 else math_(n,'SUBTRACT',1,f),abs(rim)); v=math_(n,'MULTIPLY',math_(n,'ADD',f,flat),v)
    g=N(n,'Value',name='gain'); g.outputs[0].default_value=1; v=math_(n,'MULTIPLY',g.outputs[0],v); n.links.new(v,em.inputs[1])
    n.links.new(tr.outputs[0],ad.inputs[0]); n.links.new(em.outputs[0],ad.inputs[1]); n.links.new(ad.outputs[0],out.inputs[0]); return m

# ---------- mesh helpers ----------
def obj(name,v,f,m,smooth=True,parent=None,shadow=True):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,p)) for p in v],[],[tuple(map(int,q)) for q in f]); me.update()
    if smooth: me.shade_smooth()
    if m: me.materials.append(m)
    o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); o.visible_shadow=shadow
    if parent: o.parent=parent
    return o
class Mesh:                                             # collects simple parts into one mesh
    def __init__(s): s.v=[]; s.f=[]
    def add(s,v,f): k=len(s.v); s.v+=[tuple(p) for p in v]; s.f+=[tuple(i+k for i in q) for q in f]; return s
    def box(s,c,d,rz=0):
        q=[(x*d[0]/2,y*d[1]/2,z*d[2]/2) for x in(-1,1) for y in(-1,1) for z in(-1,1)]; a,b=math.cos(rz),math.sin(rz)
        return s.add([(c[0]+x*a-y*b,c[1]+x*b+y*a,c[2]+z) for x,y,z in q],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
    def tube(s,pts,rad,n=10,caps=True):                 # swept circle through points, radius per point
        pts=[Vector(p) for p in pts]; rad=rad if hasattr(rad,'__len__') else [rad]*len(pts); v=[]; f=[]
        for i,p in enumerate(pts):
            d=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized(); a=d.cross(Vector((0,0,1)) if abs(d.z)<.95 else Vector((1,0,0))).normalized(); b=d.cross(a)
            for j in range(n): t=TAU*j/n; v.append(p+(a*math.cos(t)+b*math.sin(t))*rad[i])
        for i in range(len(pts)-1):
            for j in range(n): f.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
        if caps: f+=[tuple(range(n))[::-1],tuple(range((len(pts)-1)*n,len(pts)*n))]
        return s.add(v,f)
    def ball(s,c,r,n=16):
        r=r if hasattr(r,'__len__') else (r,r,r); m=n//2; v=[(c[0],c[1],c[2]+r[2])]; f=[]
        for i in range(1,m):
            for j in range(n): a,b=math.pi*i/m,TAU*j/n; v.append((c[0]+r[0]*math.sin(a)*math.cos(b),c[1]+r[1]*math.sin(a)*math.sin(b),c[2]+r[2]*math.cos(a)))
        v.append((c[0],c[1],c[2]-r[2])); e=len(v)-1
        for j in range(n): f.append((0,1+j,1+(j+1)%n)); f.append((e,e-n+(j+1)%n,e-n+j))
        for i in range(m-2):
            for j in range(n): a=1+i*n+j; b=1+i*n+(j+1)%n; f.append((a,a+n,b+n,b))
        return s.add(v,f)
    def capsule(s,a,b,ra,rb): s.tube([a,b],[ra,rb],14); s.ball(a,ra,14); return s.ball(b,rb,14)
    def make(s,name,m,**k): return obj(name,s.v,s.f,m,**k)
def remesh(o,size,smooth=6):                            # melt overlapping parts into one skin
    r=o.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=size; r.use_smooth_shade=True; q=o.modifiers.new('s','SMOOTH'); q.factor=.5; q.iterations=smooth; return o
def grid(name,xs,ys,fn,m,wrap=False):
    v=[fn(x,y) for y in ys for x in xs]; a=len(xs); f=[(j*a+i,j*a+(i+1)%a,(j+1)*a+(i+1)%a,(j+1)*a+i) for j in range(len(ys)-1) for i in range(a if wrap else a-1)]; return obj(name,v,f,m)
def empty(name): o=bpy.data.objects.new(name,None); sc.collection.objects.link(o); return o
fb=lambda x,y,z,o=5:noise.fractal(Vector((x,y,z)),1.0,2.0,o)

# ---------- water: background, surface, sun shafts, drifting particles ----------
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; n=w.node_tree; bg=n.nodes['Background']; tc=N(n,'TexCoord'); s=N(n,'SeparateXYZ'); CZ=N(n,'Value',name='camz'); g=n.nodes.new('ShaderNodeGroup'); g.node_tree=WG
n.links.new(tc.outputs['Generated'],s.inputs[0]); n.links.new(math_(n,'ADD',CZ.outputs[0],math_(n,'MULTIPLY',s.outputs[2],22)),g.inputs[0]); n.links.new(g.outputs[0],bg.inputs[0])
m=bpy.data.materials.new('surface'); m.use_nodes=True; n=m.node_tree; n.nodes.clear(); out=N(n,'OutputMaterial'); em=N(n,'Emission'); n.links.new(em.outputs[0],out.inputs[0])
g=N(n,'NewGeometry'); mp=N(n,'Mapping'); mp.inputs['Scale'].default_value=(1,.85,1); WAVE=N(n,'Value',name='wave'); n.links.new(g.outputs['Position'],mp.inputs[0])
cw=N(n,'CombineXYZ'); n.links.new(WAVE.outputs[0],cw.inputs[2]); mv=N(n,'VectorMath',operation='ADD'); n.links.new(mp.outputs[0],mv.inputs[0]); n.links.new(cw.outputs[0],mv.inputs[1])      # the third noise axis is time
a=N(n,'TexNoise'); a.inputs['Scale'].default_value=.9; a.inputs['Detail'].default_value=2; n.links.new(mv.outputs[0],a.inputs['Vector'])
v=N(n,'TexVoronoi',feature='F1'); v.inputs['Scale'].default_value=1.5; ad=N(n,'VectorMath',operation='ADD'); n.links.new(mv.outputs[0],ad.inputs[0]); n.links.new(a.outputs['Color'],ad.inputs[1]); n.links.new(ad.outputs[0],v.inputs['Vector'])
r1=ramp(n,[(.22,(.010,.17,.38)),(.42,(.03,.36,.62)),(.56,(.12,.66,.88)),(.70,(.55,.95,1)),(.84,(1.0,1.0,.96))]); n.links.new(math_(n,'ADD',math_(n,'MULTIPLY',v.outputs['Distance'],.62),math_(n,'MULTIPLY',a.outputs[0],.42)),r1.inputs[0])
sp=N(n,'SeparateXYZ'); n.links.new(g.outputs['Position'],sp.inputs[0]); far=math_(n,'EXPONENT',math_(n,'MULTIPLY',math_(n,'MAXIMUM',math_(n,'ADD',sp.outputs[1],16),0),-.075))
sunv=N(n,'VectorMath',operation='DISTANCE'); sunv.inputs[1].default_value=(1.6,-9,0); n.links.new(g.outputs['Position'],sunv.inputs[0]); sung=math_(n,'EXPONENT',math_(n,'MULTIPLY',math_(n,'POWER',sunv.outputs[1],2),-.055))
CZ2=N(n,'Value',name='camz'); iz=N(n,'SeparateXYZ'); n.links.new(g.outputs['Incoming'],iz.inputs[0]); wc=n.nodes.new('ShaderNodeGroup'); wc.node_tree=WG; n.links.new(math_(n,'ADD',CZ2.outputs[0],math_(n,'MULTIPLY',iz.outputs[2],-22)),wc.inputs[0])
mx=N(n,'MixRGB'); n.links.new(wc.outputs[0],mx.inputs[1]); n.links.new(far,mx.inputs[0]); n.links.new(r1.outputs[0],mx.inputs[2]); n.links.new(mx.outputs[0],em.inputs[0]); n.links.new(math_(n,'ADD',1.0,math_(n,'MULTIPLY',math_(n,'MULTIPLY',sung,far),1.6)),em.inputs[1])
SURF=obj('surface',[(-70,-40,0),(70,-40,0),(70,90,0),(-70,90,0)],[(0,1,2,3)],m,shadow=False)
SHAFT=glow('shaft',(.45,.88,1),.085,fade=(0,-11),rim=-2.2)
for i,(x,y,r0,r1_,lean) in enumerate([(-3.6,5,.35,1.2,.25),(-1.2,8,.25,1.0,.18),(.6,3,.2,.8,.12),(2.0,7,.4,1.5,.05),(3.6,4,.22,.95,-.03),(5.2,9,.5,1.6,-.1)]):
    o=Mesh().tube([(0,0,0),(0,0,-11)],[r0,r1_],32,caps=False).make('shaft',SHAFT,shadow=False); o.location=(x,y,0); o.rotation_euler=(0,lean,0)
def cloud(name,count,box,size,m,taper=None):            # thousands of tiny octahedra in one mesh
    c=rng.uniform([b[0] for b in box],[b[1] for b in box],(count,3)); s=rng.uniform(*size,count)*(1+.9*(rng.random(count)<.05)); d=np.array([(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]); v=(c[:,None]+d[None]*s[:,None,None]).reshape(-1,3)
    f=np.array([(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)]); return obj(name,v,(f[None]+6*np.arange(count)[:,None,None]).reshape(-1,3),m,False,shadow=False)
SNOW=mat('snow',(.85,.92,.95),1,emis=(.6,.85,1),power=.05,fog=.09)[0]
cloud('snow',9000,((-7,7),(-6,10),(-110,-.3)),(.005,.012),SNOW)
cloud('sparks',420,((-7,7),(-4,10),(-83,-11)),(.008,.02),mat('sparks',emis=(.1,.75,1),power=5,fog=.12)[0])

# ---------- the submersible ----------
SUB=empty('sub'); YEL=mat('yellow',(.95,.50,.02),.32,spec=.5,fog=0); noisy(YEL[1],YEL[2],[(.3,(.80,.36,.012)),(.55,(.95,.52,.02)),(.8,(1,.60,.05))],4,4); DARK=mat('dark',(.03,.035,.04),.4,spec=.5,fog=0)[0]; WHITE=mat('white',(.8,.82,.82),.4,fog=0)[0]; STEEL=mat('steel',(.45,.48,.5),.3,.9,fog=0)[0]; LAMP=mat('lamp',(1,1,1),emis=(.85,.96,1),power=14,fog=0)[0]; WARM=mat('cabin',(.10,.045,.015),emis=(1,.46,.13),power=1.1,fog=0)[0]; RED=mat('red',(.7,.05,.03),.4,fog=0)[0]
h=Mesh(); K=40; prof=[(-.78,.02),(-.76,.12),(-.70,.20),(-.58,.27),(-.40,.33),(-.18,.37),(.05,.385),(.24,.375),(.36,.34),(.40,.30)]
h.tube([(x,0,0) for x,_ in prof],[r for _,r in prof],K); h.make('hull',YEL[0],parent=SUB)
Mesh().tube([(.385,0,0),(.43,0,0)],[.325,.325],K).tube([(.0,0,0),(.03,0,0)],[.392,.392],K).tube([(-.36,0,0),(-.33,0,0)],[.348,.35],K).make('rings',DARK,parent=SUB)
GLS=mat('glass',(.015,.07,.10),.03,spec=1,fog=0); GLS[2].inputs['Alpha'].default_value=.24; Mesh().ball((.40,0,0),(.29,.29,.29),36).make('dome',GLS[0],parent=SUB,shadow=False)
Mesh().tube([(.431,0,0),(.437,0,0)],[.262,.262],32).make('cabin',WARM,parent=SUB); Mesh().box((.475,0,-.07),(.05,.15,.19)).box((.475,0,.065),(.04,.09,.07)).box((.51,0,-.15),(.13,.17,.04)).box((.58,0,-.16),(.06,.26,.05)).make('seat',mat('seat',(.012,.013,.016),.6,fog=0)[0],parent=SUB,smooth=False)       # empty cabin: warm back wall, seat and console
cl=Mesh()
for k in range(5): cl.ball((.612,-.09+.045*k,-.142),.011,8)
cl.make('consolelights',mat('console',emis=(.2,.9,1),power=6,fog=0)[0],parent=SUB)
pod=Mesh(); dk=Mesh(); lm=Mesh(); wt=Mesh()
for sy in(-1,1):
    pod.tube([(-.52,sy*.40,-.30),(-.46,sy*.40,-.30),(.30,sy*.40,-.30),(.38,sy*.40,-.30)],[.05,.105,.105,.04],20)
    dk.tube([(-.30,sy*.40,-.30),(-.28,sy*.40,-.30)],[.112,.112],20).tube([(.12,sy*.40,-.30),(.14,sy*.40,-.30)],[.112,.112],20).box((-.05,sy*.33,-.2),(.5,.05,.14))
    a=[(-.62+.13*math.cos(TAU*i/20),sy*.42,.02+.13*math.sin(TAU*i/20)) for i in range(21)]; dk.tube(a,.028,8,False); dk.tube([(-.62,sy*.30,.02),(-.62,sy*.46,.02)],.03,8); wt.box((-.62,sy*.42,.02),(.20,.02,.035)); wt.box((-.62,sy*.42,.02),(.035,.02,.20))
    for k in range(2): x=.42-.02*k; dk.tube([(x-.05,sy*(.10+.15*k),.40),(x+.05,sy*(.10+.15*k),.385)],[.05,.058],14); lm.ball((x+.055,sy*(.10+.15*k),.383),(.022,.05,.05),12)
    dk.tube([(.34,sy*.2,-.32),(.52,sy*.24,-.42),(.68,sy*.17,-.40)],[.028,.024,.018],8); dk.tube([(.68,sy*.17,-.40),(.76,sy*.15,-.43)],[.016,.008],6)
pod.make('pods',WHITE,parent=SUB); dk.tube([(.40,-.30,.36),(.40,.30,.36)],.018,8).tube([(.33,-.2,.30),(.40,-.2,.36)],.014,6).tube([(.33,.2,.30),(.40,.2,.36)],.014,6); dk.make('dark',DARK,parent=SUB); lm.make('lamps',LAMP,parent=SUB); wt.make('blades',STEEL,parent=SUB)
Mesh().tube([(-.12,0,.32),(-.12,0,.47)],[.17,.15],24).tube([(-.12,0,.47),(-.12,0,.50)],[.12,.12],20).make('hatch',RED,parent=SUB)
Mesh().add([(-.74,-.012,.10),(-.40,-.012,.30),(-.60,-.012,.52),(-.80,-.012,.52),(-.74,.012,.10),(-.40,.012,.30),(-.60,.012,.52),(-.80,.012,.52)],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]).make('fin',RED,parent=SUB,smooth=False)
Mesh().tube([(-.3,0,.3),(-.3,0,.75)],.008,6).ball((-.3,0,.76),.018,8).make('mast',STEEL,parent=SUB)
CONE=glow('beam',(.55,.88,1),.42,fade=(0,-5.2),rim=-2.4)
for ang,tw,ln in((-34,-14,5.2),(-20,10,5.2)):              # beams start at the light bar and point down and ahead
    o=Mesh().tube([(0,0,0),(0,0,-ln)],[.05,1.05],36,caps=False).make('beam',CONE,parent=SUB,shadow=False); o.location=(.46,-.1 if tw<0 else .1,.36); o.rotation_euler=(math.radians(tw),math.radians(ang),0)
Mesh().ball((0,0,0),.62,32).make('flare',glow('flare',(.6,.9,1),.34,rim=-14),parent=SUB,shadow=False).location=(.5,0,.385)
BUBM=glow('bubble',(.75,.95,1),.9,rim=2.4,flat=.04)
def bubbles(name,count,spread,height,size,parent=None):
    b=Mesh()
    for _ in range(count): u=rng.random(); b.ball((rng.normal()*spread*(.4+u),rng.normal()*spread*(.4+u),u*height),rng.uniform(*size)*(1.2-.5*u),10)
    return b.make(name,BUBM,parent=parent,shadow=False)
SB=bubbles('subbub',130,.34,3.4,(.018,.07))

# ---------- near the surface: fish school, diver, upside-down Burj Khalifa ----------
SCH=empty('school'); f=Mesh()
for _ in range(70):
    a,r,z=rng.uniform(0,TAU),rng.uniform(1.0,2.5),rng.normal()*.38; q=rng.uniform(.75,1.2)*.125; c=Vector((r*math.cos(a),r*math.sin(a),z)); d=Vector((-math.sin(a),math.cos(a),rng.normal()*.08)); u=Vector((0,0,1)); s_=d.cross(u); V=[]
    for p,hh in((1,.02),(.55,.24),(0,.32),(-.6,.17),(-.95,.05)): V+=[c+d*p*q+u*hh*q,c+d*p*q+s_*hh*q*.4,c+d*p*q-u*hh*q,c+d*p*q-s_*hh*q*.4]
    V+=[c-d*1.45*q+u*.34*q,c-d*1.45*q-u*.34*q]; f.add(V,[(i*4+j,i*4+(j+1)%4,i*4+4+(j+1)%4,i*4+4+j) for i in range(4) for j in range(4)]+[(16,20,21,18)])
f.make('fishes',mat('silver',(.55,.68,.74),.25,.5,spec=.8)[0],parent=SCH); SCH.location=(1.5,5.5,-2.2)

DIV=empty('diver'); SUIT=mat('suit',(.018,.022,.03),.5,spec=.45,fog=.03)[0]; ORG=mat('orange',(1,.25,.02),.45,fog=.03)[0]; TANK=mat('tank',(.92,.80,.10),.3,.2,fog=.03)[0]; FIN=mat('fins',(.02,.35,.85),.4,fog=.03)[0]; SKIN=mat('mask',(.05,.35,.5),.05,spec=1,emis=(.1,.5,.7),power=.25,fog=0)[0]; GLV=mat('glove',(.08,.08,.09),.5,fog=.03)[0]
b=Mesh().capsule((0,0,.02),(0,0,.44),.135,.175).capsule((-.13,0,.46),(.13,0,.46),.095,.095).capsule((0,-.01,.58),(0,-.01,.62),.07,.07).ball((0,-.02,.74),(.115,.13,.14),20)
b.capsule((-.2,0,.46),(-.40,-.12,.26),.07,.055).capsule((-.40,-.12,.26),(-.30,-.36,.18),.055,.042).capsule((.2,0,.46),(.42,-.12,.30),.07,.055).capsule((.42,-.12,.30),(.42,-.38,.36),.055,.042)
remesh(b.make('torso',SUIT,parent=DIV),.022); Mesh().ball((-.29,-.39,.17),.055,12).ball((.42,-.42,.37),.055,12).make('gloves',GLV,parent=DIV)
Mesh().tube([(.085,.24,.0),(.085,.24,.04),(.085,.24,.50),(.085,.24,.56)],[.05,.082,.082,.03],20).tube([(-.085,.24,.0),(-.085,.24,.04),(-.085,.24,.50),(-.085,.24,.56)],[.05,.082,.082,.03],20).make('tanks',TANK,parent=DIV)
Mesh().tube([(.30,.02,-.02),(.32,.02,.38)],[.055,.055],14).tube([(-.30,.02,-.02),(-.32,.02,.38)],[.055,.055],14).make('stages',mat('stage',(.75,.78,.8),.3,.5,fog=.03)[0],parent=DIV)
Mesh().box((0,-.155,.33),(.23,.05,.06)).box((0,-.13,.09),(.29,.06,.055)).tube([(-.11,-.12,.5),(-.09,-.165,.35)],.024,8).tube([(.11,-.12,.5),(.09,-.165,.35)],.024,8).make('straps',ORG,parent=DIV)
Mesh().ball((0,-.125,.765),(.088,.045,.05),18).make('mask',SKIN,parent=DIV); Mesh().ball((0,-.155,.68),(.045,.035,.035),12).tube([(.03,-.15,.68),(.16,-.12,.66),(.17,.06,.62),(.09,.22,.57)],.014,8).tube([(-.03,-.15,.68),(-.16,-.12,.66),(-.17,.06,.62),(-.09,.22,.57)],.014,8).make('reg',DARK,parent=DIV)
Mesh().tube([(.42,-.42,.40),(.42,-.52,.36)],[.03,.045],12).make('torch',ORG,parent=DIV); Mesh().ball((.42,-.525,.358),(.036,.02,.036),10).make('torchlamp',LAMP,parent=DIV)
LEG=[]
for sx in(-1,1):
    e=empty('leg'); e.parent=DIV; e.location=(sx*.075,0,0); LEG.append(e)
    remesh(Mesh().capsule((0,0,.02),(sx*.02,-.03,-.36),.09,.066).capsule((sx*.02,-.03,-.36),(sx*.03,.05,-.70),.064,.045).capsule((sx*.03,.05,-.70),(sx*.03,.0,-.78),.045,.035).make('leg',SUIT,parent=e),.022)
    Mesh().add([(x*wd+sx*.03,yy+dy,zz) for zz,wd,yy in((-.76,.055,.01),(-.90,.085,.05),(-1.10,.115,.10),(-1.28,.12,.13)) for x,dy in((-1,-.012),(1,-.012),(1,.012),(-1,.012))],[(i*4+j,i*4+(j+1)%4,i*4+4+(j+1)%4,i*4+4+j) for i in range(3) for j in range(4)]+[(3,2,1,0),(12,13,14,15)]).make('flipper',FIN,parent=e,smooth=False)
DIV.scale=(1.35,)*3; DB=bubbles('divebub',70,.12,3.6,(.015,.05))
DIVX=(1.72,-1.2)

BK=empty('burj'); GL=mat('towerglass',(.30,.38,.44),.22,.75,spec=.6,fog=.03); n,b=GL[1],GL[2]; tc=N(n,'TexCoord'); sx=N(n,'SeparateXYZ'); n.links.new(tc.outputs['Object'],sx.inputs[0])
band=math_(n,'FRACT',math_(n,'MULTIPLY',sx.outputs[2],18)); fl=math_(n,'GREATER_THAN',band,.42); sn=N(n,'VectorMath',operation='SNAP'); sn.inputs[1].default_value=(.035,.035,1/18); n.links.new(tc.outputs['Object'],sn.inputs[0]); wn=N(n,'TexWhiteNoise'); n.links.new(sn.outputs[0],wn.inputs['Vector'])
lit=math_(n,'MULTIPLY',math_(n,'GREATER_THAN',wn.outputs[0],.84),fl); b.inputs['Emission Color'].default_value=(1,.72,.38,1); n.links.new(math_(n,'MULTIPLY',lit,1.5),b.inputs['Emission Strength'])
mc=N(n,'MixRGB'); mc.inputs[1].default_value=(.60,.68,.74,1); mc.inputs[2].default_value=(.26,.37,.46,1); n.links.new(fl,mc.inputs[0]); n.links.new(mc.outputs[0],b.inputs['Base Color'])
t=Mesh(); TI=27; HT=5.86
for i in range(TI):
    z0,z1=HT*i/TI,HT*(i+1)/TI; core=.155*(1-.45*i/TI); t.tube([(0,0,z0),(0,0,z1)],core,12)
    for wg in range(3):
        k=(i-wg)//3+1 if i>=wg else 0; ln=max(0,.66*(1-k/9.2));
        if ln<core: continue
        a=math.radians(wg*120+80); wd=.20*(1-.35*i/TI); t.box((math.cos(a)*ln/2,math.sin(a)*ln/2,(z0+z1)/2),(ln,wd,z1-z0),a); t.tube([(math.cos(a)*ln,math.sin(a)*ln,z0),(math.cos(a)*ln,math.sin(a)*ln,z1)],wd/2,12)
t.tube([(0,0,HT),(0,0,6.35),(0,0,6.36),(0,0,7.0),(0,0,7.01),(0,0,BURJ/100-.02)],[.085,.075,.052,.045,.028,.008],12); t.make('tower',GL[0],parent=BK,smooth=False)
Mesh().tube([(0,0,-.02),(0,0,.06)],[1.05,.95],40).make('podium',mat('podium',(.45,.47,.48),.7,fog=.03)[0],parent=BK); Mesh().ball((0,0,BURJ/100-.02),.05,12).make('beacon',mat('beacon',emis=(1,.08,.04),power=22,fog=0)[0],parent=BK); Mesh().ball((0,0,BURJ/100-.02),.42,24).make('halo',glow('halo',(1,.10,.05),.8,rim=-11),parent=BK,shadow=False)
BK.location=(-1.75,1.5,0); BK.rotation_euler=(math.pi,0,math.radians(20))

# ---------- midwater: glowing jellies and the beaked whale ----------
JL=[]
JB=glow('jelly',(.12,.65,1),1.0,rim=1.6,flat=.12); JT=glow('jellyarms',(.35,.45,1),.5,fade=(-.1,-1.5)); JC=glow('jellycore',(1,.35,.6),1.0,rim=-1.5)
for i,(x,y,z,q) in enumerate([(2.2,1,-12.8,.55),(-2.2,3,-15.6,.75),(1.5,5,-18.6,.9),(-1.6,1.5,-22.0,.5),(2.5,4,-25.0,.8)]):
    e=empty('jelly'); e.location=(x,y,z); e.scale=(q,)*3; JL.append((e,q)); bell=[(.02,.46),(.2,.44),(.38,.35),(.50,.2),(.55,.03),(.50,-.08)]
    Mesh().tube([(0,0,c) for _,c in bell],[r for r,_ in bell],28,False).make('bell',JB,parent=e,shadow=False); Mesh().ball((0,0,.16),(.2,.2,.13),16).make('core',JC,parent=e,shadow=False); a=Mesh()
    for k in range(12): an=TAU*k/12; a.tube([(math.cos(an)*(.47-.10*u+.05*math.sin(u*4+k)),math.sin(an)*(.47-.10*u),-.06-1.35*u*(1 if k%3 else .7)) for u in np.linspace(0,1,9)],np.linspace(.016,.004,9),5,False)
    a.make('arms',JT,parent=e,shadow=False)

def loft(name,secs,m,n=40,**k):                         # secs: (x, z centre, half width, half height)
    v=[];f=[]
    for x,zc,a,c in secs:
        for j in range(n): t=TAU*j/n; v.append((x,a*math.cos(t),zc+c*math.sin(t)))
    for i in range(len(secs)-1):
        for j in range(n): f.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    f+=[tuple(range(n))[::-1],tuple(range((len(secs)-1)*n,len(secs)*n))]; return obj(name,v,f,m,**k)
def smoothsecs(s,k=60): s=np.array(s); x=np.linspace(s[0,0],s[-1,0],k); return [(q,*[float(np.interp(q,s[:,0],s[:,j])) for j in(1,2,3)]) for q in x]
WH=empty('whale'); WM=mat('whaleskin',(.4,.35,.3),.42,spec=.45,fog=.03); n,b=WM[1],WM[2]; tc,t,r=noisy(n,b,[(.32,(.15,.105,.085)),(.55,(.27,.205,.165)),(.72,(.40,.32,.265))],3.2,5,(1,1,1.5))
sx=N(n,'SeparateXYZ'); n.links.new(tc.outputs['Object'],sx.inputs[0]); head=N(n,'MapRange'); head.inputs[1].default_value=1.15; head.inputs[2].default_value=.35; n.links.new(sx.outputs[0],head.inputs[0]); m1=N(n,'MixRGB'); m1.inputs[2].default_value=(.62,.57,.51,1); n.links.new(math_(n,'MULTIPLY',head.outputs[0],.9),m1.inputs[0]); n.links.new(r.outputs[0],m1.inputs[1])
mk=N(n,'Mapping'); mk.inputs['Scale'].default_value=(1.2,1.2,1.2); mk.inputs['Rotation'].default_value=(.4,.5,.3); wv=N(n,'TexWave',wave_type='BANDS'); wv.inputs['Scale'].default_value=.8; wv.inputs['Distortion'].default_value=11; wv.inputs['Detail'].default_value=2; wv.inputs['Detail Scale'].default_value=.6; n.links.new(tc.outputs['Object'],mk.inputs[0]); n.links.new(mk.outputs[0],wv.inputs['Vector']); vo=N(n,'TexVoronoi'); vo.inputs['Scale'].default_value=4.5; n.links.new(tc.outputs['Object'],vo.inputs['Vector'])
scar=math_(n,'MAXIMUM',math_(n,'MULTIPLY',math_(n,'GREATER_THAN',wv.outputs[1],.998),.30),math_(n,'MULTIPLY',math_(n,'LESS_THAN',vo.outputs['Distance'],.11),.45)); m2=N(n,'MixRGB'); m2.inputs[2].default_value=(.82,.79,.74,1); n.links.new(scar,m2.inputs[0]); n.links.new(m1.outputs[0],m2.inputs[1]); n.links.new(m2.outputs[0],b.inputs['Base Color'])
WL=4.6; prof=[(0,-.022,.004,.004),(.015,-.021,.014,.012),(.045,-.018,.021,.018),(.075,-.010,.032,.031),(.10,-.002,.044,.046),(.14,.002,.058,.060),(.20,.0,.070,.073),(.30,-.004,.083,.088),(.42,-.006,.088,.095),(.54,-.004,.080,.089),(.66,.002,.060,.072),(.76,.008,.040,.054),(.85,.012,.024,.036),(.92,.014,.014,.022),(.97,.014,.011,.013),(1.0,.014,.004,.005)]
b=loft('whalebody',[(x*WL,z*WL,a*WL,c*WL) for x,z,a,c in smoothsecs(prof,90)],WM[0],48)
def blade(o,root,tip,cr,ct,th,sweep,n=14):               # tapered fin: root point, tip point, chord at root and tip
    root,tip=Vector(root),Vector(tip); v=[];f=[]; ax=(tip-root).normalized(); nr=ax.cross(Vector((1,0,0))).normalized()
    for i in range(9):
        u=i/8; c=lerp(cr,ct,u**.8)*(1-.25*u*u); p=root.lerp(tip,u)+Vector((sweep*u**1.6,0,0))
        for j in range(n): a=TAU*j/n; v.append(p+Vector((math.cos(a)*c/2,0,0))+nr*math.sin(a)*th*(1-.8*u)*(1-.5*math.cos(a)))
    for i in range(8):
        for j in range(n): f.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    o.add(v,f+[tuple(range(n))[::-1],tuple(range(8*n,9*n))])
fx=Mesh(); blade(fx,(.655*WL,0,.06*WL),(.70*WL,0,.115*WL),.085*WL,.012*WL,.03,.06)
for sy in(-1,1): blade(fx,(.965*WL,sy*.004*WL,.014*WL),(1.0*WL,sy*.135*WL,.016*WL),.075*WL,.012*WL,.035,.12); blade(fx,(.255*WL,sy*.06*WL,-.045*WL),(.315*WL,sy*.115*WL,-.085*WL),.055*WL,.015*WL,.028,.05)
fins=fx.make('whalefins',WM[0]); ey=Mesh()
for sy in(-1,1): ey.ball((.128*WL,sy*.052*WL,-.010*WL),.028,12)
ey.make('whaleeye',mat('eye',(.01,.01,.012),.1,spec=1,fog=0)[0],parent=WH)
def beat(o,fn,name='beat'):
    if not o.data.shape_keys: o.shape_key_add(name='Basis')
    k=o.shape_key_add(name=name); k.slider_min=-1; k.slider_max=1
    for i,p in enumerate(o.data.vertices): k.data[i].co=p.co+Vector(fn(p.co))
    return k
KEYS={}
for o,nm in((b,'wb'),(fins,'wf')): o.parent=WH; KEYS[nm]=beat(o,lambda c:(0,0,.62*max(0,(c.x/WL-.42)/.58)**2-.05*max(0,.3-c.x/WL)))

# ---------- the Titanic's bow on its ledge of sea floor ----------
def rust(name,dark=1,fog=.03):
    m,n,b=mat(name,rough=.9,spec=.15,fog=fog); tc,t,r=noisy(n,b,[(.28,(.020*dark,.016*dark,.014*dark)),(.45,(.10*dark,.045*dark,.020*dark)),(.60,(.30*dark,.115*dark,.035*dark)),(.75,(.42*dark,.21*dark,.09*dark))],2.6,5,(1,1,.32),bump=.6); return m
RUST=rust('rust'); RUSTD=rust('rustdeck',.75); RUSTL=rust('rustlight',1.35); BLACK=mat('black',(.004,.004,.005),.9,fog=.03)[0]
TT=empty('titanic'); TL,TW,TH=5.0,1.0,.98
def hw(s): return TW/2*min(1,(s/.42)**.62) if s>0 else .012
def dk_(s): return TH*(1+.17*max(0,1-s/.45)**1.7)
def sect(s):                                            # half section, keel to deck edge
    a=hw(s); d=dk_(s); k=.35+.65*min(1,s/.4); rake=lambda z:-.10*(z/TH)*max(0,1-s/.12)
    return [(s*TL+rake(z),y,z) for y,z in((.02,-.2),(a*k*.8,-.02),(a*(k*.5+.5)*.94,d*.35),(a*.985,d*.7),(a,d))]
S_=[0,.004,.012,.025,.045,.07,.1,.14,.18,.23,.28,.34,.4,.46,.52,.58,.64,.70,.745]; v=[];f=[]
for s in S_: h_=sect(s); v+=[(x,-y,z) for x,y,z in h_]+[(x,y,z) for x,y,z in h_[::-1]]
for i in range(len(S_)-1): f+=[(i*10+j,i*10+j+1,(i+1)*10+j+1,(i+1)*10+j) for j in range(9) if j!=4]
hl=obj('hull',v,f,RUST,parent=TT); f=[(i*10+4,i*10+5,(i+1)*10+5,(i+1)*10+4) for i in range(len(S_)-1)]; q=obj('deck',[(x,y,z-.045) for x,y,z in v],f,RUSTD,parent=TT,smooth=False)
rail=Mesh(); ports=Mesh(); rs=Mesh(); det=Mesh(); lt=Mesh()
for sy in(-1,1):
    e=[(s*TL-(.10*max(0,1-s/.12)),sy*hw(s),dk_(s)) for s in np.linspace(0,.40,42)]
    rail.tube([(x,y,z+.13) for x,y,z in e],.010,6); rail.tube([(x,y,z+.07) for x,y,z in e],.006,5); rail.tube(e,.022,6)
    for x,y,z in e[::2]: rail.tube([(x,y,z),(x,y,z+.13)],.007,5)
    for row,zz in((0,.80),(1,.62)):
        for s in np.arange(.07+.012*row,.73,.0165): ports.ball((s*TL-.10*(zz)*max(0,1-s/.12),sy*(hw(s)*(1.0 if zz>.7 else .985)),zz*dk_(s)),(.021,.012,.021),8)
    for _ in range(210):                                # rusticles hanging from the deck edge and the rows of portholes
        s=rng.uniform(.004,.74); zz=rng.choice([1.0,.83,.66],p=[.55,.25,.2])*dk_(s); l_=rng.uniform(.03,.15)*(1 if rng.random()<.85 else 2.2); y=sy*(hw(s)+.012); x=s*TL-.10*(zz/TH)*max(0,1-s/.12); rs.tube([(x,y,zz),(x+rng.normal()*.008,y,zz-l_*.5),(x,y,zz-l_)],[rng.uniform(.010,.022),.012,.002],5,False)
    x,y,z=.055*TL,sy*(hw(.055)+.03),.70*dk_(.055); det.tube([(x-.08,y,z+.18),(x-.0,y,z-.10)],.022,8); det.tube([(x-.11,y,z-.05),(x-.02,y+sy*.01,z-.14),(x+.09,y,z-.02)],[.012,.028,.012],8)   # anchors
det.tube([(.10,0,dk_(0)-.02),(.02,0,dk_(0)+.10)],.012,6)
for x in(.42,.60): det.tube([(x,-.10,dk_(.1)-.05),(x,-.10,dk_(.1)+.07)],[.03,.038],10); det.tube([(x,.10,dk_(.1)-.05),(x,.10,dk_(.1)+.07)],[.03,.038],10)
det.tube([(.10*TL,-.09,dk_(.1)-.02),(.16*TL,-.09,dk_(.16)-.02)],.014,6).tube([(.10*TL,.09,dk_(.1)-.02),(.16*TL,.09,dk_(.16)-.02)],.014,6)
det.box((.25*TL,0,dk_(.25)-.01),(.36,.30,.07)).box((.345*TL,0,dk_(.34)-.01),(.30,.30,.07)); ports.box((.25*TL,0,dk_(.25)+.026),(.30,.24,.01)); ports.box((.345*TL,0,dk_(.34)+.026),(.24,.24,.01))
det.tube([(.29*TL,.03,dk_(.3)+.02),(.40*TL,.05,TH+.22),(.53*TL,.10,TH+.62)],[.036,.030,.020],10); det.tube([(.405*TL,.05,TH+.17),(.415*TL,.05,TH+.31)],[.055,.06],12)      # fallen foremast and crow's nest
for i,(x0,x1,wd,z0) in enumerate([(.44,.745,.98,0),(.455,.735,.90,.17),(.475,.715,.80,.34)]):          # superstructure
    lt.box(((x0+x1)/2*TL,0,TH+z0+.075),((x1-x0)*TL,wd*TW,.15)); lt.box(((x0+x1)/2*TL,0,TH+z0+.158),((x1-x0)*TL+.05,wd*TW+.06,.018))
    for sy in(-1,1):
        for k in np.arange(x0*TL+.09,x1*TL-.05,.115): ports.box((k,sy*wd*TW/2,TH+z0+.082),(.066,.012,.072))
    for k in np.linspace(-wd*TW/2+.08,wd*TW/2-.08,8): ports.box((x0*TL,k,TH+z0+.082),(.012,.068,.072))
    for _ in range(90): s=rng.uniform(x0,x1)*TL; sy=rng.choice((-1,1)); l_=rng.uniform(.03,.13); rs.tube([(s,sy*(wd*TW/2+.03),TH+z0+.155),(s,sy*(wd*TW/2+.03),TH+z0+.155-l_)],[.011,.002],5,False)
det.tube([(.60*TL,0,TH+.50),(.60*TL,0,TH+.60)],[.26,.27],20); ports.tube([(.60*TL,0,TH+.60),(.60*TL,0,TH+.606)],[.23,.23],20)     # the hole where the first funnel stood
for _ in range(46):                                     # torn end
    y,z=rng.uniform(-.45,.45),rng.uniform(.05,TH+.42); lt.box((.75*TL+rng.uniform(-.1,.22),y,z),(rng.uniform(.1,.45),rng.uniform(.02,.2),rng.uniform(.01,.05)),rng.normal()*.5)
rail.make('rail',RUSTL,parent=TT); ports.make('ports',BLACK,parent=TT,smooth=False); rs.make('rusticles',RUSTL,parent=TT); det.make('details',RUSTL,parent=TT); lt.make('house',RUSTL,parent=TT,smooth=False)
TT.scale=(1.12,)*3; TT.location=(1.50,-.35,-TITANIC/100-.12); TT.rotation_euler=(math.radians(3),math.radians(-2),math.radians(146))
SAND=mat('sand',rough=1,spec=.05,fog=.075); noisy(SAND[1],SAND[2],[(.3,(.13,.105,.08)),(.5,(.24,.20,.155)),(.72,(.36,.31,.25))],4.2,4,bump=.7)
ROCK=mat('rock',rough=.95,spec=.1,fog=.075); noisy(ROCK[1],ROCK[2],[(.3,(.030,.030,.032)),(.5,(.085,.078,.072)),(.7,(.17,.15,.13))],1.1,4,(1,1,2.2),bump=.8)
FZ=-TITANIC/100
def ledge(x,u):                                         # u<0: flat sea floor running back; u>0: broken cliff below its edge
    e=-1.55+.35*fb(x*.35,3,1)+.12*fb(x*1.6,9,2)
    if u<=0: y=e-u; d=math.hypot((x-.7)/2.6,(y-1.6)/1.5); return (x,y,FZ+.10*fb(x*.5,y*.5,0)+.03*fb(x*2.5,y*2.5,4)+.16*math.exp(-(d-1)**2*5)-.10*max(0,-u<.5)*(1+u*2))
    r=.9*fb(x*.45,u*.30,7)+.35*fb(x*1.3,u*.9,3); return (x,e+.55*u+r*min(1,u*1.5),FZ-.1-u-.25*u*min(1,abs(r)))
xs=np.linspace(-9,9,120); grid('floor',xs,-np.linspace(24,0,90)**1,ledge,SAND[0]); grid('cliff',xs,np.linspace(0,1,120)**1.3*24,ledge,ROCK[0])

# ---------- hadal zone: snailfish, Everest upside down ----------
FI=empty('snailfish'); FM=mat('fishskin',(.86,.62,.58),.35,spec=.5,fog=.02,emis=(.9,.55,.5),power=.05); noisy(FM[1],FM[2],[(.3,(.62,.30,.28)),(.6,(.78,.46,.43)),(.8,(.86,.62,.58))],3,4); FM[2].inputs['Subsurface Weight'].default_value=.0
FL=3.0; prof=[(0,-.01,.012,.010),(.012,-.01,.05,.036),(.04,-.008,.088,.068),(.09,-.004,.115,.098),(.16,0,.118,.112),(.24,.0,.10,.108),(.34,.004,.070,.090),(.46,.008,.045,.066),(.60,.010,.028,.045),(.75,.010,.016,.028),(.90,.010,.007,.013),(1,.010,.002,.004)]
fb_=loft('fishbody',[(x*FL,z*FL,a*FL,c*FL) for x,z,a,c in smoothsecs(prof,80)],FM[0],40); FF=mat('fishfin',(.95,.72,.70),.5,fog=0,emis=(.9,.5,.5),power=.06); FF[2].inputs['Alpha'].default_value=.55
v=[];f=[]; K=60
for i in range(K+1): x=.20+.80*i/K; zc=float(np.interp(x,[p[0] for p in prof],[p[1] for p in prof])); hh=float(np.interp(x,[p[0] for p in prof],[p[3] for p in prof])); e=.042*math.sin(math.pi*min(1,(i/K)**.55))**.7+.004; q=.006*math.sin(i*1.9); v+=[(x*FL,0,(zc+hh*.9)*FL),(x*FL+.05,q,(zc+hh+e)*FL),(x*FL,0,(zc-hh*.9)*FL),(x*FL+.05,-q,(zc-hh-e)*FL)]
for i in range(K): a=i*4; f+=[(a,a+4,a+5,a+1),(a+2,a+3,a+7,a+6)]
ff=obj('fishfins',v,f,FF[0]); PF=[]
for sy in(-1,1):                                        # fan-shaped pectoral fins
    e=empty('pec'); e.parent=FI; e.location=(.20*FL,sy*.105*FL,-.03*FL); v=[(0,0,0)]; f=[]
    for i in range(15): a=math.radians(-70+105*i/14); r=.40*(1+.05*(i%2)); v.append((r*math.cos(a),sy*.13*math.sin(math.pi*i/14)+sy*.10,r*math.sin(a)*.9))
    obj('fan',v,[(0,i,i+1) for i in range(1,15)],FF[0],parent=e); PF.append((e,sy))
ey=Mesh()
for sy in(-1,1): ey.ball((.075*FL,sy*.098*FL,.028*FL),.040,14)
ey.make('fisheye',mat('fisheye',(.008,.008,.012),.08,spec=1,fog=0)[0],parent=FI); ml=Mesh().tube([(.008*FL,-.06*FL,-.022*FL),(-.004*FL,0,-.024*FL),(.008*FL,.06*FL,-.022*FL)],.010,6).make('mouth',mat('lip',(.45,.2,.2),.5,fog=0)[0],parent=FI)
for o,nm in((fb_,'f'),(ff,'g')):
    o.parent=FI
    for nm2,ph in(('s',0),('c',math.pi/2)): KEYS[nm+nm2]=beat(o,lambda c:(0,.34*max(0,c.x/FL-.18)**1.4*math.sin(c.x/FL*5.2+ph),0),nm2)

EV=EVEREST/100; EM=mat('everest',rough=.95,spec=.1,fog=.022); n,b=EM[1],EM[2]; tc,t,r=noisy(n,b,[(.3,(.050,.048,.052)),(.5,(.125,.110,.100)),(.72,(.24,.20,.17))],1.0,4,(1,1,2.6),None,bump=.7)
g=N(n,'NewGeometry'); sx=N(n,'SeparateXYZ'); n.links.new(g.outputs['Position'],sx.inputs[0]); up=math_(n,'ADD',sx.outputs[2],EV); yb=math_(n,'ADD',up,math_(n,'MULTIPLY',t.outputs[0],.7)); m1=N(n,'MixRGB'); m1.inputs[2].default_value=(.42,.30,.15,1); n.links.new(math_(n,'MULTIPLY',math_(n,'MULTIPLY',math_(n,'GREATER_THAN',yb,2.3),math_(n,'LESS_THAN',yb,3.5)),.75),m1.inputs[0]); n.links.new(r.outputs[0],m1.inputs[1])
sn=N(n,'TexNoise'); sn.inputs['Scale'].default_value=.75; sn.inputs['Detail'].default_value=4; sn.inputs['Roughness'].default_value=.68; mp=N(n,'Mapping'); mp.inputs['Scale'].default_value=(2.6,2.6,.7); n.links.new(tc.outputs['Object'],mp.inputs[0]); n.links.new(mp.outputs[0],sn.inputs['Vector']); at_=N(n,'Attribute',attribute_name='snow'); sr=ramp(n,[(.55,(0,0,0)),(.72,(1,1,1))]); n.links.new(math_(n,'ADD',sn.outputs[0],math_(n,'MULTIPLY',at_.outputs['Fac'],.30)),sr.inputs[0]); m2=N(n,'MixRGB'); m2.inputs[2].default_value=(.62,.70,.80,1); n.links.new(sr.outputs[0],m2.inputs[0]); n.links.new(m1.outputs[0],m2.inputs[1])
fd=N(n,'MapRange'); fd.inputs[1].default_value=17; fd.inputs[2].default_value=8; n.links.new(up,fd.inputs[0]); m3=N(n,'MixRGB',blend_type='MULTIPLY'); m3.inputs[0].default_value=1; n.links.new(m2.outputs[0],m3.inputs[1]); n.links.new(fd.outputs[0],m3.inputs[2]); n.links.new(m3.outputs[0],b.inputs['Base Color'])
RIDGE=[math.radians(q) for q in(-155,-72,55)]; SN=[]
def peak(a,k):                                          # three ridges meeting at the summit, like the West, North-East and South-East ridges
    r=20*(k**1.55); w_=min(1,r/2); a2=a+.22*fb(r*.22,a,5)*w_; d=min(abs((a2-q+math.pi)%TAU-math.pi) for q in RIDGE); face=min(1,d/1.05); x,y=r*math.cos(a),r*math.sin(a)
    rid=1-abs(noise.noise(Vector((x*.55,y*.55,3)))) ; p=r*(.80+.62*face**.8)+(-.55*(rid-.7)*w_*(.6+.25*r**.5)*2+.26*fb(x*1.6,y*1.6,8)*w_+.05*fb(x*6,y*6,2)*w_); p+=(.42*abs(noise.noise(Vector((math.cos(a)*5,math.sin(a)*5,r*.16))))+.22*abs(noise.noise(Vector((math.cos(a)*13,math.sin(a)*13,r*.35)))))*min(1,r/1.5)*(.5+.32*r**.5); SN.append((1-face)*.75+(.35 if r<.7 else 0)-.25*(rid-.7)); return (x,y if y>0 else y*.45,max(p,.02*r))     # the near side is flattened so the camera never dives into it
ang=np.linspace(0,TAU,280,endpoint=False); ev=grid('everest',ang,np.linspace(0,1,150),peak,EM[0],True); a=ev.data.attributes.new('snow','FLOAT','POINT'); a.data.foreach_set('value',np.array(SN,dtype=np.float32)); ev.location=(.35,8.5,-EV)

# ---------- the bottom of Challenger Deep ----------
BZ=-BOTTOM/100
def trench(x,y):
    s=max(0,abs(x-.25*math.sin(y*.3))-2.3-.10*max(0,y)+.09*min(0,y)); r=.55*fb(x*.5,y*.35,2)+.25*fb(x*1.4,y*1.1,6); b_=max(0,y-9)*.55
    return (x,y,BZ+.05*fb(x*.8,y*.8,1)+.02*fb(x*3,y*3,1)+s**1.35*1.55*(1+.35*r)+r*min(1.6,s*.9)+b_+.35*b_*r)
grid('trench',np.linspace(-14,14,170),np.concatenate([np.linspace(-19,-7,30),np.linspace(-6.9,9,110),np.linspace(9.3,24,40)]),trench,SAND[0])
peb=Mesh()
for _ in range(150): x,y=rng.uniform(-3,3),rng.uniform(-6,7); q=rng.uniform(.012,.05)*(1 if rng.random()<.93 else 2.4); peb.ball((x,y,trench(x,y)[2]+q*.2),(q*1.2,q,q*.7),8)
peb.make('stones',ROCK[0]); DUST=glow('dust',(.62,.55,.42),.17,rim=-2.0); PUFF=[]
for i in range(9): o=Mesh().ball((0,0,0),1,20).make('puff',DUST,shadow=False); PUFF.append((o,TAU*i/9+.3,rng.uniform(.7,1.2)))
cuc=Mesh()                                              # small pale sea cucumbers on the mud
for x,y,a in((1.7,-1.6,.5),(-1.9,1.4,2.2),(1.2,3.2,1.2),(2.2,1.0,-.4)):
    z=trench(x,y)[2]+.07; q=[(x+math.cos(a)*u*.34,y+math.sin(a)*u*.34,z) for u in(-.5,-.42,-.2,.1,.38,.5)]; cuc.tube(q,[.02,.065,.085,.08,.055,.015],14)
    for u in(-.25,0,.25): cuc.tube([(x+math.cos(a)*u*.34,y+math.sin(a)*u*.34,z+.06),(x+math.cos(a)*u*.34-.03,y+math.sin(a)*u*.34,z+.17)],[.012,.003],6)
cuc.make('cucumbers',mat('cuc',(.80,.62,.66),.4,emis=(.8,.55,.6),power=.05,fog=.03)[0])

# ---------- lights ----------
def light(kind,name,e,col=(1,1,1),size=.25,rot=None,**k):
    d=bpy.data.lights.new(name,kind); d.energy=e; d.color=col
    if kind=='SUN': d.angle=.05
    elif kind=='AREA': d.size=size
    else: d.shadow_soft_size=size
    for a,b in k.items(): setattr(d,a,b)
    o=bpy.data.objects.new(name,d); sc.collection.objects.link(o)
    if rot: o.rotation_euler=[math.radians(q) for q in rot]
    return o
SUN=light('SUN','sun',4,(.80,.97,1),rot=(24,-20,0)); FRONT=light('SUN','front',1,(.35,.75,1),rot=(72,0,18)); HEAD=light('POINT','head',300,(.88,.96,1),.35); RIG=light('AREA','rig',800,(.75,.90,1),7); RIM=light('AREA','rim',900,(.35,.65,1),5); EVL=light('SPOT','peaklight',0,(.70,.85,1),2.5,spot_size=math.radians(75),spot_blend=1); WRL=light('SPOT','wrecklight',0,(1,.93,.82),.6,spot_size=math.radians(50),spot_blend=1); BTL=light('SPOT','floorlight',0,(.80,.92,1),1.2,spot_size=math.radians(85),spot_blend=1)

# ---------- depth over time (t, metres at the keel of the submersible) ----------
OUT=st('loop')+.05
SUBK=[(0,0),(1.0,70),(en('hook'),205),(at('scuba','Three')+.25,SCUBA),(en('scuba'),372),(at('burj','upside'),650),(at('burj','Eight')+.2,BURJ),(en('burj'),880),(at('dark','one')+.35,1000),(en('dark'),1360),(st('whale')+.7,2560),(at('whale','Almost')+.25,2940),(at('whale','kilometres')+.1,WHALE),(en('whale'),3035),
      (st('titanic')+.55,3560),(at('titanic','average'),AVERAGE),(en('titanic')+.1,3772),(st('fish')+.25,4350),(at('fish','the deepest')+.15,8090),(at('fish','ever'),FISH),(en('fish'),8385),(at('everest','ends'),8800),(at('everest','here')+.15,EVEREST),(at('everest','still'),8960),(en('everest'),9950),(st('bottom')+.6,10700),(at('bottom','Ten')+.35,BOTTOM),(OUT,BOTTOM)]
def pchip(P):
    x=np.array([p[0] for p in P],float); y=np.array([p[1] for p in P],float); assert (np.diff(x)>0).all(),x; h=np.diff(x); d=np.diff(y)/h; m=np.zeros(len(x))
    for i in range(1,len(x)-1):
        if d[i-1]*d[i]>0: a,b=2*h[i]+h[i-1],h[i]+2*h[i-1]; m[i]=(a+b)/(a/d[i-1]+b/d[i])
    m[0]=d[0]
    def f(t):
        t=min(max(t,x[0]),x[-1]); i=min(int(np.searchsorted(x,t,side='right'))-1,len(h)-1); u=(t-x[i])/h[i]; return float((1+2*u)*(1-u)**2*y[i]+u*(1-u)**2*h[i]*m[i]+u*u*(3-2*u)*y[i+1]+u*u*(u-1)*h[i]*m[i+1])
    return f
DOWN=pchip(SUBK)
def depth(t): return DOWN(t) if t<=OUT else BOTTOM*(1-ss((t-OUT)/(DUR-OUT)))
KEEL=.44
# camera and submersible staging: (t, view height, camera x, camera height above the submersible, submersible x)
STG=[(0,8.6,.25,-1.5,.38),(1.6,10.5,0,-2.0,.05),(at('scuba','Three'),10.0,.15,-1.9,.0),(en('scuba'),10.6,.1,-1.9,.25),(at('burj','Eight'),10.2,-.1,-1.6,1.05),(en('burj'),10.6,0,-1.7,1.15),(en('dark'),12.0,.1,-2.3,-.1),(st('whale')+.6,11.4,0,-2.0,-1.3),(en('whale'),10.8,.05,-1.7,-1.6),
     (at('titanic','the Titanic'),10.6,0,-.7,-1.2,4),(at('titanic','average'),10.0,.05,.2,-1.62,6),(en('titanic')+.05,9.8,.05,.7,-1.68,7),(st('fish')+.3,12.5,0,-2.0,-.5),(at('fish','the deepest'),11.5,0,-1.9,-1.2),(en('fish'),10.2,0,-1.6,-1.6),(at('everest','ends'),12.6,0,-1.5,-1.75),(at('everest','still'),12.8,0,-1.9,-1.6),(st('bottom')+.4,12.2,0,-1.9,-.4),(at('bottom','Ten')+.5,9.0,0,1.5,-.1,9),(OUT,8.4,0,1.4,-.1,9),(DUR-.35,14,.1,-1.6,.4),(DUR,8.6,.25,-1.5,.38)]
FOV=math.radians(34); cd=bpy.data.cameras.new('cam'); cd.sensor_fit='VERTICAL'; cd.angle=FOV; cd.clip_end=400; cd.clip_start=.1; co=bpy.data.objects.new('cam',cd); sc.collection.objects.link(co); sc.camera=co
STG=[(*s,0)[:6] for s in STG]
def stage(t):
    for a,b in zip(STG,STG[1:]):
        if t<=b[0]: u=ss((t-a[0])/(b[0]-a[0])); return [lerp(p,q,u) for p,q in zip(a[1:],b[1:])]
    return list(STG[-1][1:])
SUBY=-2.6; LAND=at('bottom','Ten')+.25
def look(o,p): o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def place(t):
    p=t if t<st('titanic')+1 else t-DUR                 # phase that joins up at the loop
    dm=depth(t); z=-dm/100+KEEL; h,cx,oz,sx,tilt=stage(t); D=h/2/math.tan(FOV/2); cy=TAU*t/DUR
    cz=z+oz+.05*math.sin(cy*7); cx+=.12*math.sin(cy*3); co.location=(cx,-D,cz); co.rotation_euler=(math.pi/2-math.radians(tilt),0,.012*math.sin(cy*2))
    CZ.outputs[0].default_value=CZ2.outputs[0].default_value=cz; SURF.hide_render=dm>1300; WAVE.outputs[0].default_value=.55*p
    rise=ss((t-OUT)/.35); SUB.location=(sx,SUBY,z+.03*math.sin(cy*11)*(0 if t>LAND and t<OUT+.2 else 1)-.62*(1-ss(t/1.7)+ss((t-OUT-.3)/(DUR-OUT-.3)))); SUB.rotation_euler=(math.radians(4*math.sin(cy*5)),math.radians(12-8*ss((t-LAND+.6)/.6)*(1-rise)+3*math.sin(cy*6)),math.radians(-38+10*math.sin(cy*2)))
    dark=ss((dm-250)/800); SUN.data.energy=4.6*math.exp(-dm/330); FRONT.data.energy=1.5*math.exp(-dm/480); HEAD.location=(sx+.35,SUBY-.45,z-.15); HEAD.data.energy=lerp(40,330,dark)*(1+.9*ss((t-LAND+.8)/.8)); WRL.location=(3.6,-6.5,-TITANIC/100+3.4); look(WRL,(-.1,.4,-TITANIC/100+.7)); WRL.data.energy=2600*ss((t-st("titanic")+.2)/1.2)*(1-ss((t-en('titanic')-.2)/.5)); BTL.location=(-3.5,-5,BZ+6.5); look(BTL,(.3,4,BZ+.8)); BTL.data.energy=2100*ss((t-en('everest'))/1)*(1-ss((t-OUT-.1)/.4)); RIG.location=(cx-4.5,-D*.62,cz+4.5); look(RIG,(cx,1,cz-1)); RIG.data.energy=lerp(0,800,dark)*(1+1.6*ss((t-at('everest','still'))/1.2)*(1-1.25*ss((t-LAND+.9)/1.2))*(1-ss((t-OUT-.1)/.4))+1.5*ss((t-en('titanic'))/.4)*(1-ss((t-at('fish','the deepest'))/.4)))
    RIM.location=(cx+5,4.5,cz+5); look(RIM,(cx,0,cz-.5)); RIM.data.energy=lerp(0,520,dark); CONE.node_tree.nodes['gain'].outputs[0].default_value=lerp(.12,1,dark)
    SB.location=(.38,SUBY,-2.15+.42*p); SB.hide_render=not(t<5 or t>DUR-.3); SB.scale=(1+.22*max(p,0),1+.22*max(p,0),1)
    SCH.rotation_euler=(0,0,p*.55); SCH.location=(1.35+.1*math.sin(p),5.5,-2.35)
    k=p*5.2; DIV.location=(DIVX[0]+.03*math.sin(p*1.3),DIVX[1],-SCUBA/100-.42-.05*math.sin(p*1.1)); DIV.rotation_euler=(math.radians(16+3*math.sin(p*1.2)),math.radians(-7),math.radians(-28+4*math.sin(p)))
    for q,e in enumerate(LEG): e.rotation_euler=(math.radians(14)*math.sin(k+math.pi*q)-.08,0,0)
    DB.location=(DIVX[0]-.05,DIVX[1]-.25,-SCUBA/100+.65+.5*((p*.8)%.35)); DB.rotation_euler=(0,0,p*.3)
    for i,(e,q) in enumerate(JL): a=math.sin(p*2.4+i*1.7); e.location.z=[-12.8,-15.6,-18.6,-22.0,-25.0][i]+.12*p; e.scale=(q*(1+.10*a),q*(1+.10*a),q*(1-.09*a)); e.rotation_euler=(.18*math.sin(p*.6+i),.2*math.cos(p*.5+i),p*.2)
    wt=t-(st('whale')+1.2); WH.location=(-.45-.20*wt,.1-.06*wt,-WHALE/100-.28-.10*wt); WH.scale=(.77,)*3; WH.rotation_euler=(math.radians(-14),math.radians(-13+2*math.sin(t*1.5)),math.radians(-15+3*math.sin(t*.8)))
    on=st('dark')<t<en('titanic')                       # models stand still while they are out of sight, which keeps frames cheap
    for nm in('wb','wf'): KEYS[nm].value=.62*math.sin(t*3.4) if on else 0
    ft=t-at('fish','ever'); FI.scale=(.92,)*3; FI.location=(-.60-.16*ft,-.6,-FISH/100+.05*math.sin(t*2)); FI.rotation_euler=(0,math.radians(-3),math.radians(-24+4*math.sin(t*1.6)))
    on=st('fish')<t<st('bottom')
    for nm in 'fg': KEYS[nm+'s'].value=math.sin(t*6.5) if on else 0; KEYS[nm+'c'].value=math.cos(t*6.5) if on else 1
    for e,sy in PF: e.rotation_euler=(sy*.25*math.sin(t*5),.25*math.sin(t*5+1),sy*(.35+.2*math.sin(t*5)))
    ev.hide_render=not(st('fish')<t<st('bottom')+.3); EVL.location=(-7,-9,-EV+1.5); look(EVL,(.8,6.5,-EV+3.2)); EVL.data.energy=5200*lerp(.10,1,ss((t-en('fish'))/.7))*(1-ss((t-en('everest'))/.5))
    for i,(o,a,q) in enumerate(PUFF): u=max(0,(t-LAND)/2.6); e=1-(1-min(1,u))**3; r=.25+1.15*e*q; o.location=(math.cos(a)*r*1.25,SUBY+math.sin(a)*r*.9,BZ+.05+.28*e*q); o.scale=(.12+.55*e*q,.12+.55*e*q,.06+.34*e*q); o.hide_render=not(LAND<t<OUT+.4)
    DUST.node_tree.nodes['gain'].outputs[0].default_value=max(0,1-.62*max(0,(t-LAND)/2.4)); return h,dm,cz
def bake():                                             # real keyframes, so motion blur works
    objs=[co,SUB,HEAD,RIG,RIM,EVL,WRL,BTL,SB,SCH,DIV,*LEG,DB,WH,FI,*[e for e,_ in JL],*[e for e,_ in PF],*[o for o,_,_ in PUFF]]
    vals=[CZ,CZ2,WAVE,CONE.node_tree.nodes['gain'],DUST.node_tree.nodes['gain']]
    for fr in range(NF):
        place(fr/FPS)
        for o in objs:
            for c in('location','rotation_euler','scale'): o.keyframe_insert(c,frame=fr)
        for o in(SB,ev,SURF,*[o for o,_,_ in PUFF]): o.keyframe_insert('hide_render',frame=fr)
        for o in(SUN,FRONT,HEAD,RIG,RIM,EVL,WRL,BTL): o.data.keyframe_insert('energy',frame=fr)
        for k in KEYS.values(): k.keyframe_insert('value',frame=fr)
        for v in vals: v.outputs[0].keyframe_insert('default_value',frame=fr)

if MODE=='track':
    sc.render.resolution_x,sc.render.resolution_y=1080,1920; out=[]
    for fr in range(NF):
        h,dm,cz=place(fr/FPS); bpy.context.view_layer.update(); row={'depth':round(dm,1),'h':round(h,3)}
        for k,p in dict(sub=SUB.matrix_world.translation,diver=DIV.matrix_world.translation+Vector((0,0,.45)),feet=DIV.matrix_world@Vector((0,0,-1.3)),dark=(0,SUBY,-10),wreck=TT.matrix_world@Vector((TL*.34,0,-.05)),burj=(BK.location.x,BK.location.y,-BURJ/100),burjtop=(BK.location.x,BK.location.y,0),whale=WH.matrix_world@Vector((WL*.45,0,0)),average=(0,1.2,-AVERAGE/100),titanic=TT.matrix_world@Vector((TL*.36,0,TH*.5)),fish=FI.matrix_world@Vector((FL*.45,0,0)),everest=ev.location,floor=(0,SUBY,BZ)).items():
            q=world_to_camera_view(sc,co,Vector(p)); row[k]=[round(q.x*1080,1),round((1-q.y)*1920,1)]
        out.append(row)
    json.dump(out,open(HERE+'/track.json','w')); print('tracked',NF); sys.exit()

sc.render.engine='CYCLES'; c=sc.cycles; c.use_denoising=True; c.max_bounces=3; c.diffuse_bounces=1; c.glossy_bounces=2; c.transmission_bounces=1; c.volume_bounces=0; c.transparent_max_bounces=14; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=4; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.45
sc.render.use_persistent_data=True; w.cycles.sampling_method='NONE'                 # only the lamps light the scene: skipping glowing meshes and the background keeps 20 samples clean and fast
for m in bpy.data.materials: m.cycles.emission_sampling='NONE'
if MODE=='still':
    c.device='CPU'; c.samples=10; sc.render.resolution_x,sc.render.resolution_y=360,640; sc.render.image_settings.file_format='PNG'
    for t in map(float,ARGS): place(t); sc.render.filepath=f'{HERE}/still_{t:05.2f}.png'; bpy.ops.render.render(write_still=True)
else:
    n,of=int(ARGS[0]),int(ARGS[1]); c.samples=20; sc.render.resolution_x,sc.render.resolution_y=1080,1920
    p=bpy.context.preferences.addons['cycles'].preferences
    for kind in ('OPTIX','CUDA'):
        try:
            p.compute_device_type=kind; p.get_devices(); g=[d for d in p.devices if d.type==kind]
            if g:
                for d in p.devices: d.use=d.type==kind
                c.device='GPU'; c.denoiser='OPTIX' if kind=='OPTIX' else 'OPENIMAGEDENOISE'; print('rendering on',g[0].name,kind); break
        except TypeError: pass
    bake(); sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=.35
    s=sc.render.image_settings; s.media_type='VIDEO'; s.file_format='FFMPEG'; x=sc.render.ffmpeg; x.format='MPEG4'; x.codec='H264'; x.constant_rate_factor='HIGH'; x.ffmpeg_preset='GOOD'; x.gopsize=30
    sc.frame_start=round(NF*n/of); sc.frame_end=round(NF*(n+1)/of)-1; sc.render.filepath=f'{HERE}/part{n}.mp4'
    if 'test' in ARGS: sc.frame_start=round(15.5*FPS); sc.frame_end=sc.frame_start+5; sc.render.resolution_percentage=25; c.samples=8
    bpy.ops.render.render(animation=True)
