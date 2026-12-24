# blender -b --factory-startup --python scene.py -- <folder with timing.json> <textures folder> <mode> [...]
#   track                 write track.json (screen position of every body, per frame), no rendering
#   still <t> [<t> ...]   small CPU test frames
#   video <n> <of> [test] render part n of <of> as part<n>.mp4 on the graphics card (falls back to CPU); test = 6 small frames
import bpy, json, math, random, sys
from mathutils import Matrix, Quaternion, Vector
from bpy_extras.object_utils import world_to_camera_view
HERE,TEX,MODE,*ARGS=sys.argv[sys.argv.index('--')+1:]
T=json.load(open(HERE+'/timing.json')); L={l['key']:l for l in T['lines']}; DUR=T['dur']; FPS=30; NF=round(DUR*FPS)
st=lambda k:L[k]['start']; en=lambda k:L[k]['end']
def at(key,frag): l=L[key]; return l['start']+(l['end']-l['start'])*l['text'].index(frag)/len(l['text'])
sc=bpy.context.scene; rnd=random.Random(7)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc.render.fps=FPS; sc.frame_start=0; sc.frame_end=NF-1
ss=lambda x:(lambda v:v*v*v*(v*(6*v-15)+10))(min(1,max(0,x))); lerp=lambda a,b,u:a+(b-a)*u; rad=math.radians

# ---- the scale model. 1 blender unit = 1 metre. NASA planetary and Sun fact sheets.
SUN_KM=2*695700; BALL=.072; K=BALL/SUN_KM           # metres per kilometre
PL=dict(mercury=(4879,57.9e6),venus=(12104,108.2e6),earth=(12756,149.6e6),mars=(6792,228.0e6),jupiter=(142984,778.5e6),saturn=(120536,1432.0e6),uranus=(51118,2867.0e6),neptune=(49528,4515.0e6))
SIZE={n:d*K for n,(d,_) in PL.items()}; DIST={n:a*K for n,(_,a) in PL.items()}
LY=9.4607304725808e12; STAR_KM=4.24*LY*K/1000
DELHI,KOCHI=(28.6139,77.2089),(9.9312,76.2673)
def hav(a,b): p,q,l=rad(a[0]),rad(b[0]),rad(b[1]-a[1]); return 2*6371*math.asin(math.sqrt(math.sin((q-p)/2)**2+math.cos(p)*math.cos(q)*math.sin(l/2)**2))
for n in PL: print(f'{n:8s} {SIZE[n]*1000:6.3f} mm wide, {DIST[n]:7.2f} m from the ball')
print(f'Proxima Centauri {STAR_KM:,.0f} km | Delhi-Kochi {hav(DELHI,KOCHI):,.0f} km')
STUMPS=-1.28; PITCH=20.12; MID=STUMPS+PITCH/2; ROPE=66.0  # ball on the popping crease; rope 66 m (72 yd) from the middle of the pitch, inside the ICC's 65-90 yd

# ---- small helpers
STAD,GLOBE=[],[]
class V:                                            # a node socket you can do arithmetic with
    def __init__(s,n,k): s.n,s.k=n,k
    def m(s,op,*a):
        x=s.n.nodes.new('ShaderNodeMath'); x.operation=op
        for i,q in enumerate((s,)+a):
            if isinstance(q,V): s.n.links.new(q.k,x.inputs[i])
            else: x.inputs[i].default_value=q
        return V(s.n,x.outputs[0])
    def __add__(s,o): return s.m('ADD',o)
    def __sub__(s,o): return s.m('SUBTRACT',o)
    def __mul__(s,o): return s.m('MULTIPLY',o)
    def __truediv__(s,o): return s.m('DIVIDE',o)
    __radd__=__add__; __rmul__=__mul__
    def step(s,a,b):
        x=s.n.nodes.new('ShaderNodeMapRange'); x.interpolation_type='SMOOTHSTEP'; s.n.links.new(s.k,x.inputs['Value']); x.inputs['From Min'].default_value=min(a,b); x.inputs['From Max'].default_value=max(a,b); x.inputs['To Min'].default_value=0 if a<b else 1; x.inputs['To Max'].default_value=1 if a<b else 0; return V(s.n,x.outputs[0])
class M:                                            # a material and its nodes
    def __init__(s,name,rough=.8,spec=.3):
        s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.n=s.m.node_tree; s.b=s.n.nodes['Principled BSDF']; s.b.inputs['Roughness'].default_value=rough; s.b.inputs['Specular IOR Level'].default_value=spec
    def new(s,t): return s.n.nodes.new('ShaderNode'+t)
    def link(s,a,b): s.n.links.new(a.k if isinstance(a,V) else a,b)
    def pos(s,out='Object'): c=s.new('TexCoord'); return c.outputs[out]
    def xyz(s,p): q=s.new('SeparateXYZ'); s.link(p,q.inputs[0]); return [V(s.n,o) for o in q.outputs]
    def vec(s,*a):
        q=s.new('CombineXYZ')
        for i,x in enumerate(a):
            if isinstance(x,V): s.link(x,q.inputs[i])
            else: q.inputs[i].default_value=x
        return q.outputs[0]
    def noise(s,p,scale,detail=3,rough=.55,w=None):
        q=s.new('TexNoise'); q.inputs['Scale'].default_value=scale; q.inputs['Detail'].default_value=detail; q.inputs['Roughness'].default_value=rough; s.link(p,q.inputs['Vector'])
        if w is not None: q.noise_dimensions='4D'; s.link(w,q.inputs['W'])
        return V(s.n,q.outputs[0])
    def voro(s,p,scale,feature='F1',dim='3D'):
        q=s.new('TexVoronoi'); q.voronoi_dimensions=dim; q.feature=feature; q.inputs['Scale'].default_value=scale; s.link(p,q.inputs['Vector']); return q
    def ramp(s,f,*stops):
        q=s.new('ValToRGB'); r=q.color_ramp
        while len(r.elements)<len(stops): r.elements.new(.5)
        for e,(p,c) in zip(r.elements,stops): e.position=p; e.color=(*c,1)
        s.link(f,q.inputs[0]); return q.outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        q=s.new('Mix'); q.data_type='RGBA'; q.blend_type=mode; s.link(f,q.inputs[0]) if isinstance(f,V) else setattr(q.inputs[0],'default_value',f)
        for i,x in ((6,a),(7,b)):
            if isinstance(x,tuple): q.inputs[i].default_value=(*x,1)
            else: s.link(x,q.inputs[i])
        return q.outputs[2]
    def base(s,c): s.link(c,s.b.inputs['Base Color']) if not isinstance(c,tuple) else setattr(s.b.inputs['Base Color'],'default_value',(*c,1)); return s
    def glow(s,c,k):
        s.link(c,s.b.inputs['Emission Color']) if not isinstance(c,tuple) else setattr(s.b.inputs['Emission Color'],'default_value',(*c,1))
        s.link(k,s.b.inputs['Emission Strength']) if isinstance(k,V) else setattr(s.b.inputs['Emission Strength'],'default_value',k); s.m.cycles.emission_sampling='NONE'; return s
    def bump(s,h,dist,k=1): q=s.new('Bump'); q.inputs['Distance'].default_value=dist; q.inputs['Strength'].default_value=k; s.link(h,q.inputs['Height']); s.link(q.outputs[0],s.b.inputs['Normal']); return s
def mesh(name,v,f,mat,uv=None,smooth=True,grp=STAD,loc=(0,0,0)):
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.materials.append(mat.m)
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(f))
    if uv: u=me.uv_layers.new(); u.data.foreach_set('uv',[c for p in f for i in p for c in uv[i]])
    o=bpy.data.objects.new(name,me); o.location=loc; sc.collection.objects.link(o)
    if grp is not None: grp.append(o)
    return o
def sphere(name,r,mat,seg=64,grp=STAD,loc=(0,0,0),prof=None,lats=None):   # texture-mapped by true latitude and longitude
    lats=lats or [-90+180*i/(seg//2) for i in range(seg//2+1)]; v=[];uv=[];f=[]; n=seg+1
    for a in lats:
        q=r+(prof(a) if prof else 0)
        for j in range(n): l=-math.pi+2*math.pi*j/seg; v.append((q*math.cos(rad(a))*math.cos(l),q*math.cos(rad(a))*math.sin(l),q*math.sin(rad(a)))); uv.append((j/seg,(a+90)/180))
    for i in range(len(lats)-1):
        for j in range(seg): f.append((i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j))
    return mesh(name,v,f,mat,uv,True,grp,loc)
def lathe(name,prof,mat,seg=160,a0=0,a1=2*math.pi,smooth=False):          # turn a profile of (radius, height) round the middle of the pitch
    v=[(r*math.cos(a0+(a1-a0)*j/seg),r*math.sin(a0+(a1-a0)*j/seg),z) for r,z in prof for j in range(seg+1)]; n=seg+1
    return mesh(name,v,[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(len(prof)-1) for j in range(seg)],mat,None,smooth,STAD,(0,MID,0))
def boxes(name,items,mat,grp=STAD,loc=(0,0,0)):                           # items: (x,y,z of the base, length, width, height, turn)
    v=[];f=[]
    for x,y,z,a,b,h,q in items:
        i=len(v); c,s=math.cos(q),math.sin(q); v+=[(x+c*p*a/2-s*w*b/2,y+s*p*a/2+c*w*b/2,z+k*h) for k in (0,1) for p,w in ((-1,-1),(1,-1),(1,1),(-1,1))]
        f+=[(i,i+3,i+2,i+1),(i+4,i+5,i+6,i+7),(i,i+1,i+5,i+4),(i+1,i+2,i+6,i+5),(i+2,i+3,i+7,i+6),(i+3,i,i+4,i+7)]
    return mesh(name,v,f,mat,None,False,grp,loc)
def tube(name,x,y,z0,z1,r,mat,seg=24):
    v=[(x+r*math.cos(2*math.pi*j/seg),y+r*math.sin(2*math.pi*j/seg),z) for z in (z0,z1) for j in range(seg)]+[(x,y,z1)]
    return mesh(name,v,[(j,(j+1)%seg,seg+(j+1)%seg,seg+j) for j in range(seg)]+[(seg+j,seg+(j+1)%seg,2*seg) for j in range(seg)],mat)
def image(m,file): i=m.new('TexImage'); i.image=bpy.data.images.load(f'{TEX}/{file}'); i.interpolation='Cubic'; return i.outputs[0]
FILES={'venus':'2k_venus_atmosphere.jpg','earth':'2k_earth_daymap.jpg'}
file=lambda n: FILES.get(n,f'2k_{n}.jpg')

# ---- the ball, which starts as the Sun
def flaming(m,base):                                # leather, or fire where "burn" has spread
    p=m.pos(); bv=m.new('Value'); bv.name='burn'; wv=m.new('Value'); wv.name='time'; w=V(m.n,wv.outputs[0]); burn=V(m.n,bv.outputs[0])
    n1=m.noise(p,45,4,.6); mask=((burn*1.6-n1)*5).m('MAXIMUM',0).m('MINIMUM',1); n2=m.noise(p,75,6,.65,w); n3=m.noise(p,22,3,.5,w)
    m.base(m.mix(mask,base,(0,0,0))); m.glow(m.ramp(n2*.65+n3*.35,(.38,(.20,.012,.0)),(.47,(.62,.085,.001)),(.54,(1,.26,.004)),(.64,(1,.62,.05))),mask*2.1); m.m.cycles.emission_sampling='AUTO'; return m
leather=M('leather',.38,.5); p=leather.pos(); q=leather.noise(p,60,5); flaming(leather,leather.ramp(q,(.3,(.12,.006,.006)),(.55,(.30,.012,.011)),(.75,(.42,.026,.02)))); leather.b.inputs['Coat Weight'].default_value=.45; leather.b.inputs['Coat Roughness'].default_value=.22; leather.bump(leather.noise(p,900,3)*.6+leather.noise(p,140,4),.00035,.55)
thread=flaming(M('thread',.7,.2),(.78,.70,.56)); R=BALL/2
def seam(a):                                        # raised band 20 mm wide with the join in the middle
    s=abs(rad(a)*R*1000); return .00055*(1-ss((s-8.6)/1.8))-.0007*(1-ss((s-.15)/.45))
lats=[-90+76*i/36 for i in range(36)]+[-14+28*i/150 for i in range(151)]+[14+76*(i+1)/36 for i in range(36)]
ball=sphere('ball',R,leather,160,lats=lats,prof=seam); v=[];f=[]
for row in (-7.2,-4.7,-2.1,2.1,4.7,7.2):
    for j in range(78):
        th=2*math.pi*(j+(.5 if row in (-4.7,4.7) else 0))/78; la=row/1000/R; nrm=Vector((math.cos(la)*math.cos(th),math.cos(la)*math.sin(th),math.sin(la))); e=Vector((-math.sin(th),math.cos(th),0)); u=nrm.cross(e); tl=rad(24)*(1 if row>0 else -1); a=e*math.cos(tl)+u*math.sin(tl); b=nrm.cross(a); c=nrm*(R+.00052); i=len(v)
        for g in range(7):
            x=-1+2*g/6; w=math.sqrt(max(0,1-abs(x)**2.6))
            for h in range(8): y=2*math.pi*h/8; v.append(tuple(c+a*x*.00135+b*math.cos(y)*w*.00048+nrm*(math.sin(y)*w*.00055)))
        f+=[(i+g*8+h,i+g*8+(h+1)%8,i+g*8+8+(h+1)%8,i+g*8+8+h) for g in range(6) for h in range(8)]
stitch=mesh('stitch',v,f,thread); stitch.parent=ball; ball.location=(0,0,R)

# ---- the pitch, creases, stumps, and grains of sand round the tiny Earth
clay=M('clay',.95,.15); p=clay.pos(); x,y,z=clay.xyz(p); n1=clay.noise(p,1.3,5); n2=clay.noise(p,900,4,.7); n3=clay.noise(p,28,5,.6); cr=V(clay.n,clay.voro(clay.vec(x+clay.noise(p,5,2)*.25,y,0),4.5,'DISTANCE_TO_EDGE','2D').outputs[0]).step(.018,.002)
c=clay.ramp(n1*.45+n3*.3+n2*.25,(.36,(.25,.165,.085)),(.5,(.40,.285,.16)),(.64,(.55,.42,.26))); clay.base(clay.mix(cr*.32,c,(.12,.075,.04))); clay.bump(n2*.10+n3*3-cr*4,.0011,.8)
mesh('pitch',[(-1.525,STUMPS-1.3,0),(1.525,STUMPS-1.3,0),(1.525,STUMPS+PITCH+1.3,0),(-1.525,STUMPS+PITCH+1.3,0)],[(0,1,2,3)],clay)
chalk=M('chalk',.9); chalk.base(chalk.ramp(chalk.noise(chalk.pos(),70,5),(.32,(.42,.34,.24)),(.44,(.86,.86,.83)))); g=.0004
for s,d in ((STUMPS,1),(STUMPS+PITCH,-1)): boxes('crease',[(0,s,g,2.64,.045,g,0),(0,s+d*1.2,g,3.02,.045,g,0),(-1.32,s-d*.02,g,.045,2.4,g,0),(1.32,s-d*.02,g,.045,2.4,g,0)],chalk)
wood=M('wood',.35,.5); p=wood.pos(); x,y,z=wood.xyz(p); wood.base(wood.ramp(wood.noise(wood.vec(x*60,y*60,z*4),1,4),(.3,(.42,.23,.09)),(.7,(.74,.50,.24)))); wood.b.inputs['Coat Weight'].default_value=.3
for s in (STUMPS,STUMPS+PITCH):
    for x in (-.095,0,.095): tube('stump',x,s,0,.711,.0185,wood)
    boxes('bails',[(-.048,s,.711,.1,.014,.014,0),(.048,s,.711,.1,.014,.014,0)],wood)
sand=M('sand',.5,.35); gi=sand.new('NewGeometry'); sand.base(sand.ramp(gi.outputs['Random Per Island'],(0,(.40,.22,.08)),(.3,(.62,.42,.19)),(.6,(.45,.33,.22)),(.8,(.70,.52,.28)),(1,(.85,.76,.60)))); v=[];f=[]
for _ in range(420):
    a=rnd.uniform(0,7); d=.0005+abs(rnd.gauss(0,.006)); r=rnd.uniform(.00010,.00036); i=len(v); sx,sy,sz=[rnd.uniform(.75,1.2) for _ in '123']; gx,gy=math.cos(a)*d,math.sin(a)*d*1.6
    if math.hypot(gx,gy)<.00036+r*1.35 or (gy<.0002 and abs(gx+gy*.2)<.0005+r) or gy<-.0022: continue   # keep the Earth clear and in view
    for e in range(7):
        for h in range(10): la=-math.pi/2+math.pi*e/6; lo=2*math.pi*h/10; q=r*(1+.24*rnd.uniform(-1,1)*math.cos(la)); v.append((gx+q*sx*math.cos(la)*math.cos(lo),gy+q*sy*math.cos(la)*math.sin(lo),r*sz*.8+q*sz*math.sin(la)))
    f+=[(i+e*10+h,i+e*10+(h+1)%10,i+e*10+10+(h+1)%10,i+e*10+10+h) for e in range(6) for h in range(10)]
mesh('sand',v,f,sand,loc=(0,DIST['earth'],0))

# ---- grass: a mown field, with real blades only where the camera gets down among them
def stripes(m,x,y): return (((y+MID*0)*(math.pi/6.2)).m('SINE')*6).m('MAXIMUM',-1).m('MINIMUM',1)*.62+((x*(math.pi/6.2)).m('SINE')*6).m('MAXIMUM',-1).m('MINIMUM',1)*.38
grass=M('grass',1,0); p=grass.pos(); x,y,z=grass.xyz(p); s=stripes(grass,x*.999,y); n=grass.noise(p,.35,5); n2=grass.noise(p,38,5,.75); c=grass.ramp(s*.16+n*.35+n2*.42+.02,(.2,(.012,.045,.007)),(.42,(.032,.115,.016)),(.72,(.095,.235,.036))); grass.base(c); grass.bump(n2+grass.noise(p,260,3),.006,.5)
lathe('field',[(0,-.0025),(30,-.0025),(ROPE+6,-.0025)],grass,96)
blade=M('blade',.55,.3); gi=blade.new('NewGeometry'); x,y,z=blade.xyz(blade.pos()); blade.base(blade.mix((z/.011).m('MINIMUM',1),(.012,.035,.005),blade.ramp(gi.outputs['Random Per Island'],(0,(.045,.17,.018)),(.6,(.09,.27,.03)),(.92,(.2,.36,.06)),(1,(.5,.44,.16))))); blade.b.inputs['Subsurface Weight'].default_value=0
v=[];f=[]
for _ in range(15000):
    x,y=rnd.uniform(-.17,.17),rnd.uniform(-.17,.17); d=math.hypot(x,y); h=rnd.uniform(.007,.0135)*(.55 if d<.012 else 1); w=rnd.uniform(.0006,.0011); a=rnd.uniform(0,6.3); b=rnd.uniform(0,6.3); k=h*rnd.uniform(.15,.75); i=len(v); ca,sa=math.cos(a)*w,math.sin(a)*w; dx,dy=math.cos(b)*k,math.sin(b)*k
    v+=[(x-ca,y-sa,-.002),(x+ca,y+sa,-.002),(x+ca*.8+dx*.3,y+sa*.8+dy*.3,h*.6),(x-ca*.8+dx*.3,y-sa*.8+dy*.3,h*.6),(x+dx,y+dy,h)]; f+=[(i,i+1,i+2,i+3),(i+3,i+2,i+4)]
turf=mesh('turf',v,f,blade,smooth=False,loc=(0,DIST['jupiter'],0))
for cy in (DIST['jupiter'],DIST['saturn']):
    for ix in (-1,0,1):
        for iy in (-1,0,1,2):
            if (cy,ix,iy)==(DIST['jupiter'],0,0): continue
            o=bpy.data.objects.new('turf',turf.data); o.location=(ix*.33,cy+iy*.33,0); o.rotation_euler=(0,0,0 if (ix,iy)==(0,0) else rnd.choice((0,1,2,3))*math.pi/2); sc.collection.objects.link(o); STAD.append(o)

TURF=[o for o in STAD if o.name.startswith('turf')]
# ---- rope, light boards, stands, roof, floodlights
rope=M('rope',.7); x,y,z=rope.xyz(rope.pos()); an=y.m('ARCTAN2',x)*ROPE; tw=((an+z*1.2)*70).m('SINE'); rope.base(rope.mix(tw*.5+.5,(.5,.5,.47),(.92,.92,.9))); rope.bump(tw,.004,.8)
lathe('rope',[(ROPE+.045*math.cos(2*math.pi*j/14),.043+.045*math.sin(2*math.pi*j/14)) for j in range(15)],rope,720,smooth=True)
led=M('led',.4); x,y,z=led.xyz(led.pos()); an=y.m('ARCTAN2',x)*(ROPE+4); seg=(an/7).m('FLOOR')*.37; led.base((.01,.01,.02)); led.glow(led.ramp(seg.m('FRACT'),(0,(.02,.16,.9)),(.35,(.03,.5,.85)),(.6,(.45,.08,.8)),(.8,(.03,.16,.8)),(1,(.0,.45,.6))),((an/7).m('FRACT')).step(.0,.06)*(z.step(.12,.2))*1.6)
lathe('led',[(ROPE+4,.1),(ROPE+4.05,1.0)],led,300)
crowd=M('crowd',.9,.1); x,y,z=crowd.xyz(crowd.pos()); r=(x*x+y*y).m('SQRT'); an=y.m('ARCTAN2',x); vo=crowd.voro(crowd.vec(an*150,r/.62,0),1,'F1','2D'); body=V(crowd.n,vo.outputs['Distance']).step(.46,.34); aisle=((an*18).m('FRACT')-.5).m('ABSOLUTE').step(.468,.455)
hs=crowd.new('HueSaturation'); hs.inputs['Saturation'].default_value=.72; hs.inputs['Value'].default_value=.62; crowd.link(vo.outputs['Color'],hs.inputs['Color']); crowd.base(crowd.mix(body*aisle,(.05,.055,.07),hs.outputs[0])); rr=crowd.xyz(vo.outputs['Color'])[0]; crowd.glow(crowd.mix(rr.step(.985,.99),hs.outputs[0],(1,1,1)),body*aisle*(rr.step(.985,.99)*4+.10))
conc=M('concrete',.8); conc.base((.10,.11,.13)); a=ROPE+7
lathe('stand1',[(a,1.3),(a+21,11.5)],crowd); lathe('stand2',[(a+19,15),(a+38,28)],crowd)
lathe('wall1',[(a,-.1),(a,1.3)],conc); lathe('front2',[(a+19,14.2),(a+19,15)],conc); lathe('back1',[(a+21,11.5),(a+22,11.5),(a+22,15)],conc)
box=M('boxes'); x,y,z=box.xyz(box.pos()); an=y.m('ARCTAN2',x); box.base((.03,.03,.04)); box.glow((1,.78,.45),((an*60).m('FRACT')).step(.06,.14)*.9); lathe('suites',[(a+20.9,11.6),(a+20.9,14.2)],box)
skin=M('skin',.5); x,y,z=skin.xyz(skin.pos()); an=y.m('ARCTAN2',x); skin.base((.13,.15,.2)); rib=((an*36).m('FRACT')-.5).m('ABSOLUTE').step(.44,.48); skin.glow(skin.mix(z/34,(.05,.35,1),(.35,.12,.9)),rib*1.6+((z/4.4).m('FRACT')).step(.86,.92)*.22)
lathe('outer',[(a+43,0),(a+46,15),(a+42,32)],skin)
roof=M('roof',.4); x,y,z=roof.xyz(roof.pos()); an=y.m('ARCTAN2',x); roof.base(roof.mix(((an*24).m('FRACT')).step(.03,.05),(.18,.2,.25),(.55,.58,.64))); lathe('roof',[(a+42,32),(a+35,35),(a+22,32.5)],roof)
lamp=M('lamps'); x,y,z=lamp.xyz(lamp.pos()); an=y.m('ARCTAN2',x); lamp.base((.02,.02,.02)); lamp.glow((1,.97,.9),((an*110).m('FRACT')-.5).m('ABSOLUTE').step(.3,.2)*22); lathe('rooflamps',[(a+22,31.4),(a+22,32.4)],lamp,240)
mast=M('mast',.5); mast.base((.16,.17,.2)); bulb=M('bulb'); u=bulb.new('TexCoord').outputs['UV']; x,y,z=bulb.xyz(u); d=(((x*8).m('FRACT')-.5).m('POWER',2)+((y*6).m('FRACT')-.5).m('POWER',2)).m('SQRT'); bulb.base((.01,.01,.012)); bulb.glow((1,.98,.93),d.step(.42,.3)*60)
def lampdata(kind,name,e,col,size=0):
    d=bpy.data.lights.new(name,kind); d.energy=e; d.color=col; o=bpy.data.objects.new(name,d); sc.collection.objects.link(o)
    if kind=='SUN': d.angle=size
    else: d.shadow_soft_size=size
    return o
for i,q in enumerate((10,-10,75,-75,152,-152)):
    q=rad(q); rr=a+51; pos=Vector((math.sin(q)*rr,MID+math.cos(q)*rr,55)); tube('mast',pos.x,pos.y,0,55,.9,mast,12); aim=(Vector((0,MID,0))-pos).normalized(); sx=aim.cross(Vector((0,0,1))).normalized(); up=sx.cross(aim); w,h=8.5,6
    mesh('bulbs',[tuple(pos+aim*1.2-sx*w-up*h),tuple(pos+aim*1.2+sx*w-up*h),tuple(pos+aim*1.2+sx*w+up*h),tuple(pos+aim*1.2-sx*w+up*h)],[(0,1,2,3)],bulb,[(0,0),(1,0),(1,1),(0,1)],False)
    if i in (0,1,4,5):
        o=lampdata('SPOT','flood',1.6e5 if i<2 else 1.9e5,(1,.965,.9),2.5); o.location=(math.sin(q)*(a+20),MID+math.cos(q)*(a+20),34); o.rotation_euler=(Vector((0,MID,0))-o.location).to_track_quat('-Z','Y').to_euler(); o.data.spot_size=rad(84); o.data.spot_blend=.4; STAD.append(o)
o=lampdata('SUN','moonlight',.03,(.55,.68,1),.02); o.rotation_euler=(rad(35),rad(20),0); STAD.append(o)

# ---- outside: car park, streets and buildings
town=M('town',.9,.1); p=town.pos(); x,y,z=town.xyz(p); r=(x*x+y*y).m('SQRT'); wp=town.noise(p,.0011,2)*260; X=x*.94+y*.34+wp; Y=y*.94-x*.34+wp
def road(q,gap,wide): return ((q/gap).m('FRACT')-.5).m('ABSOLUTE').step(.5-wide/gap*1.6,.5-wide/gap*.5)
beads=lambda q: ((q/26).m('FRACT')-.5).m('ABSOLUTE').step(.42,.12)*1.0+.25
far=r.step(250,330); dens=town.noise(p,.0013,4,.62).step(.40,.62)*.93+.07
st1=(road(X,95,7)*beads(Y)).m('MAXIMUM',road(Y,130,7)*beads(X)); big=road(X,760,15).m('MAXIMUM',road(Y,910,15))
dots=town.voro(p,.055,'F1','2D'); dd=V(town.n,dots.outputs['Distance']).step(.17,.05)*town.xyz(dots.outputs['Color'])[0].step(.45,.8)
px=((x/30).m('FRACT')-.5)*30; py=((y/30).m('FRACT')-.5)*30; pool=((px*px+py*py)*-.018).m('EXPONENT')*r.step(262,235)
wb=town.new('TexWhiteNoise'); wb.noise_dimensions='2D'; town.link(town.vec((X/95+.5).m('FLOOR'),(Y/130+.5).m('FLOOR'),0),wb.inputs[0]); lit=V(town.n,wb.outputs[0]).m('POWER',3)*town.noise(p,.045,3,.7).step(.40,.68); d2=town.voro(p,.021,'F1','2D'); dq=V(town.n,d2.outputs['Distance']).step(.20,.04)*town.xyz(d2.outputs['Color'])[1].step(.35,.9)
lane=((y/5.6).m('FRACT')).step(.03,.06)*0+((x/2.7).m('FRACT')-.5).m('ABSOLUTE').step(.47,.49)*r.step(245,240)
town.base(town.mix(far,(.055,.06,.07),(.03,.038,.055))); gl=far*r.step(7600,1200)*dens; town.glow(town.mix((big+pool).m('MINIMUM',1),town.mix(st1,town.mix(.35,dots.outputs['Color'],(1,.8,.5)),(1,.52,.17)),(1,.74,.42)),gl*(st1*.42+big*.5+dd*1.9+dq*2.6+lit*.42)+pool*.12+far*.006+lane*pool*.12)
lathe('town',[(ROPE+5,-.06),(300,-.06),(9500,-.06)],town,96)
car=M('car',.3,.5); gi=car.new('NewGeometry'); car.base(car.ramp(gi.outputs['Random Per Island'],(0,(.6,.6,.62)),(.3,(.03,.03,.04)),(.5,(.4,.42,.45)),(.65,(.4,.03,.03)),(.8,(.04,.1,.3)),(1,(.75,.75,.72)))); car.glow(car.ramp(gi.outputs['Random Per Island'],(0,(.6,.6,.62)),(.3,(.03,.03,.04)),(.5,(.4,.42,.45)),(.65,(.4,.03,.03)),(.8,(.04,.1,.3)),(1,(.75,.75,.72))),.12); cars=[]
for gy in range(-44,45):
    for gx in range(-92,93):
        x,y=gx*2.7+1.35,gy*5.6+(0 if gy%2 else 1.1); r=math.hypot(x,y)
        if a+54<r<238 and gy%3 and abs(x)>7 and rnd.random()<.72: cars+=[(x,y,.0,1.8,4.3,.75,0),(x,y-.2,.75,1.6,2.2,.6,0)]
boxes('cars',cars,car,loc=(0,MID,0))
tower=M('tower',.7); p=tower.pos(); x,y,z=tower.xyz(p); gn=tower.xyz(tower.new('NewGeometry').outputs['Normal'])[2]; wn=tower.new('TexWhiteNoise'); wn.noise_dimensions='3D'; tower.link(tower.vec((x/4).m('FLOOR'),(y/4).m('FLOOR'),(z/3.6).m('FLOOR')),wn.inputs[0]); w=V(tower.n,wn.outputs[0]); tower.base((.035,.04,.055)); tower.glow(tower.mix(gn.step(.5,.9),tower.ramp(tower.xyz(wn.outputs[1])[1],(0,(1,.62,.28)),(.7,(1,.8,.5)),(1,(.6,.8,1))),(.3,.42,.75)),gn.step(.5,.9)*.045+w.step(.68,.72)*((z/3.6).m('FRACT')).step(.25,.35)*gn.m('ABSOLUTE').step(.5,.3)*.55); tw=[]
for _ in range(2600):
    r=330+2900*rnd.random()**1.1; q=rnd.uniform(0,6.3); tw.append((r*math.cos(q),r*math.sin(q),0,rnd.uniform(14,38),rnd.uniform(14,34),max(8,rnd.lognormvariate(3.0,.55)),rad(20)))
boxes('towers',tw,tower,loc=(0,MID,0))

# ---- the planets at true size, and the magnified copies that float above them
B={}
def planet_mat(n): m=M(n,.8,.15); m.base(image(m,file(n))); return m
for n in PL:
    r=SIZE[n]/2; z=r+(0 if DIST[n]<20 else .0085 if DIST[n]<80 else 0); B[n]=sphere(n,r,planet_mat(n),48,loc=(0,DIST[n],z))
def ring(parent,r0,r1,emit):
    v=[];f=[];uv=[];N=128
    for j in range(N+1):
        q=2*math.pi*j/N; v+=[(r0*math.cos(q),r0*math.sin(q),0),(r1*math.cos(q),r1*math.sin(q),0)]; uv+=[(0,.5),(1,.5)]
    m=M('ring',.8); i=m.new('TexImage'); i.image=bpy.data.images.load(f'{TEX}/ring.png'); m.link(i.outputs[0],m.b.inputs['Base Color']); m.link(i.outputs[1],m.b.inputs['Alpha']); m.glow(i.outputs[0],emit); o=mesh('ring',v,[(2*j,2*j+1,2*j+3,2*j+2) for j in range(N)],m,uv); o.parent=parent; return o
ring(B['saturn'],74500*K,140220*K,.25)
MAG={'mercury':(2000,-1.2,.75),'venus':(2000,1.35,.95),'earth':(2000,-1.75,1.15),'mars':(2000,1.7,.95),'jupiter':(200,0,1.35),'uranus':(12000,45,34),'neptune':(12000,-34,32)}   # times bigger, sideways offset, height
def lit_mat(n):                                     # shaded by a fixed light direction, no noise, no light on the scene
    m=M('mag_'+n); m.n.nodes.remove(m.b); d=m.new('VectorMath'); d.operation='DOT_PRODUCT'; m.link(m.new('NewGeometry').outputs['Normal'],d.inputs[0]); d.inputs[1].default_value=Vector((.45,-.72,.55)).normalized(); e=m.new('Emission'); m.link(image(m,file(n)),e.inputs[0]); k=V(m.n,d.outputs['Value']).m('MAXIMUM',0)*2.3+.05; m.link(k,e.inputs[1]); m.link(e.outputs[0],m.n.nodes['Material Output'].inputs[0]); m.m.cycles.emission_sampling='NONE'; return m
G={}
for n,(k,x,z) in MAG.items(): G[n]=o=sphere('mag_'+n,SIZE[n]/2*k,lit_mat(n),64,loc=(x,DIST[n],z)); o.visible_shadow=o.visible_diffuse=o.visible_glossy=False
POP={'earth':at('earth','And nearly')+.45,'mercury':st('inner')+.05,'venus':at('inner','Venus')-.02,'mars':at('inner','Mars')-.05,'jupiter':at('jupiter','and half')+.25,'uranus':st('outer')+.75,'neptune':at('outer','Neptune')-.05}
OFF={n:(en('inner')-.08 if n in('mercury','venus','earth','mars') else st('saturn')-.05 if n=='jupiter' else st('star')+1.0) for n in MAG}

# ---- the globe (its own place; 1 unit = 100 km)
GC=Vector((0,0,-5000)); GR=63.71
def geo(la,lo,r=GR): return Vector((r*math.cos(rad(la))*math.cos(rad(lo)),r*math.cos(rad(la))*math.sin(rad(lo)),r*math.sin(rad(la))))
gm=M('globe',.55,.35); im=image(gm,file('earth')); gm.base(im); gm.bump(gm.noise(gm.pos(),1.6,8,.7),.35,.35); gl=sphere('globe',GR,gm,192,GLOBE,GC)
cm=M('cloud',1,0); cm.base((1,1,1)); ci=V(cm.n,image(cm,'2k_earth_clouds.jpg')); cm.link(ci*.55,cm.b.inputs['Alpha']); cl=sphere('cloud',GR*1.006,cm,128,GLOBE,GC); cl.visible_shadow=False
am=M('air'); am.n.nodes.remove(am.b); lw=am.new('LayerWeight'); lw.inputs[0].default_value=.5; fx=V(am.n,lw.outputs['Facing']); e=am.new('Emission'); e.inputs[0].default_value=(.22,.5,1,1); e.inputs[1].default_value=1.5; tr=am.new('BsdfTransparent'); mx=am.new('MixShader'); am.link(fx.m('POWER',5),mx.inputs[0]); am.link(tr.outputs[0],mx.inputs[1]); am.link(e.outputs[0],mx.inputs[2]); am.link(mx.outputs[0],am.n.nodes['Material Output'].inputs[0]); am.m.cycles.emission_sampling='NONE'; ar=sphere('air',GR*1.02,am,96,GLOBE,GC); ar.visible_shadow=False
s=lampdata('SUN','day',4.2,(1,.96,.9),.01); s.rotation_euler=(geo(8,42)).to_track_quat('Z','Y').to_euler(); GLOBE.append(s)
PD,PK=GC+geo(*DELHI),GC+geo(*KOCHI)
gball=bpy.data.objects.new('gball',ball.data); gst=bpy.data.objects.new('gst',stitch.data); gst.parent=gball; gball.scale=[2.0/R]*3; gball.location=PD+(PD-GC).normalized()*2.0; gst2=[gball,gst]
for o in gst2: sc.collection.objects.link(o); GLOBE.append(o)
sm=M('proxima'); sm.base((0,0,0)); sm.glow(sm.ramp(sm.noise(sm.pos(),1.6,5,.6),(.35,(.55,.02,.0)),(.55,(1,.12,.01)),(.75,(1,.4,.05))),1.9); star=sphere('star',1.0,sm,48,GLOBE,PK+(PK-GC).normalized()*1.0)
cu=bpy.data.curves.new('arc','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.26; cu.bevel_resolution=3; sp=cu.splines.new('POLY'); sp.points.add(60)
A,Bv=(PD-GC).normalized(),(PK-GC).normalized(); om=A.angle(Bv)
def arcp(u): return GC+(A*math.sin((1-u)*om)+Bv*math.sin(u*om)).normalized()*(GR+1.6+4.5*math.sin(math.pi*u))
for i,q in enumerate(sp.points): q.co=(*arcp(i/60),1)
gold=M('gold'); gold.base((0,0,0)); gold.glow((1,.50,.02),1.5); cu.materials.append(gold.m); arc=bpy.data.objects.new('arc',cu); sc.collection.objects.link(arc); GLOBE.append(arc); arc.visible_shadow=False; cu.bevel_factor_mapping_end='SPLINE'

# ---- night sky
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; n=w.node_tree; bg=n.nodes['Background']; tc=n.nodes.new('ShaderNodeTexCoord')
vo=n.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=150; r=n.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(1,1,1,1); r.color_ramp.elements[1].color=(0,0,0,1); r.color_ramp.elements[1].position=.07
br=n.nodes.new('ShaderNodeTexNoise'); br.inputs['Scale'].default_value=60; pw=n.nodes.new('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=4; gn=n.nodes.new('ShaderNodeMath'); gn.operation='MULTIPLY'; gn.inputs[1].default_value=8
nb=n.nodes.new('ShaderNodeTexNoise'); nb.inputs['Scale'].default_value=2.2; nb.inputs['Detail'].default_value=5; nr=n.nodes.new('ShaderNodeValToRGB'); nr.color_ramp.elements[0].position=.42; nr.color_ramp.elements[0].color=(.0025,.004,.011,1); nr.color_ramp.elements[1].position=.8; nr.color_ramp.elements[1].color=(.013,.018,.05,1)
ml=n.nodes.new('ShaderNodeVectorMath'); ml.operation='SCALE'; ad=n.nodes.new('ShaderNodeVectorMath'); ad.operation='ADD'
for q in (vo,br,nb): n.links.new(tc.outputs['Generated'],q.inputs['Vector'])
n.links.new(vo.outputs['Distance'],r.inputs[0]); n.links.new(br.outputs[0],pw.inputs[0]); n.links.new(pw.outputs[0],gn.inputs[0]); n.links.new(r.outputs[0],ml.inputs[0]); n.links.new(gn.outputs[0],ml.inputs['Scale']); n.links.new(nb.outputs[0],nr.inputs[0]); n.links.new(nr.outputs[0],ad.inputs[0]); n.links.new(ml.outputs[0],ad.inputs[1]); n.links.new(ad.outputs[0],bg.inputs[0])

# ---- camera in the stadium: (time, point looked at along the line, its height, distance, tilt, turn, lens angle, hop back while moving)
E,J,S=DIST['earth'],DIST['jupiter'],DIST['saturn']; go=at('hook','Earth')-.25; CUT=st('city')-.12; BACK=st('loop')+.62
CAM=[(0,0,.034,.30,8,-24,38,0),(go,0,.036,.25,9,-7,38,0),(go+.95,E,SIZE['earth']*.5,.0046,17,-14,38,2.6),(at('earth','And nearly')-.05,E,SIZE['earth']*.5,.0040,20,8,38,0),
     (at('earth','And nearly')+1.0,7.0,-.35,17.0,18.5,-7,55,0),(en('inner'),7.0,-.35,15.2,18,5,55,0),
     (st('jupiter')+.8,J,.0112,.046,13,-16,38,9),(at('jupiter','and half')-.1,J,.0112,.042,15,4,38,0),(at('jupiter','and half')+.75,J+6,1.4,14,3.4,0,50,0),(en('jupiter')+.05,J+7,1.4,13.6,3.2,1.5,50,0),
     (st('saturn')+.72,S,.0112,.062,15,20,38,6),(en('saturn')+.05,S,.0112,.056,17,6,38,0),
     (st('outer')+1.15,105,0,650,59,-26,45,0),(en('outer')+.1,108,0,565,62,14,45,0),(CUT+.1,60,0,4800,78,16,45,0),
     (BACK,0,0,2600,74,-60,45,0),(DUR-.30,0,.034,.31,8.5,-26,38,0),(DUR,0,.034,.30,8,-24,38,0)]
GCAM=[(CUT,28.0,77.2,30,16),(CUT+.45,27.6,77.2,34,18),(at('city','and that'),21.5,77,96,20),(en('city')+.1,19.0,77,88,30),(BACK,28.6139,77.2089,15,20)]   # globe: time, latitude, longitude, distance, tilt
FV=[(CUT,42),(BACK,42)]
def pick(keys,t):
    for a,b in zip(keys,keys[1:]):
        if t<=b[0]: return a,b,ss((t-a[0])/(b[0]-a[0]))
    return keys[-2],keys[-1],1.0
cd=bpy.data.cameras.new('cam'); cd.sensor_fit='VERTICAL'; cd.sensor_height=24; cd.clip_end=30000; cd.clip_start=.0003; cd.dof.use_dof=True; co=bpy.data.objects.new('cam',cd); sc.collection.objects.link(co); sc.camera=co; co.rotation_mode='QUATERNION'
def look(pos,target,up):
    z=(pos-target).normalized(); x=up.cross(z).normalized(); y=z.cross(x); co.location=pos; q=Matrix((x,y,z)).transposed().to_quaternion()
    if q.dot(co.rotation_quaternion)<0: q.negate()
    co.rotation_quaternion=q
ball.rotation_mode='QUATERNION'; TILT=Quaternion((0,0,1),rad(24))@Quaternion((0,1,0),rad(68))     # seam upright, spinning over the top
onglobe=lambda t: CUT<=t<BACK
def pop(u): return 0 if u<=0 else 1 if u>=1 else 1-math.exp(-6*u)*math.cos(9*u)*(1-u)
def place(t):
    if onglobe(t):
        a,b,u=pick(GCAM,t); la,lo=lerp(a[1],b[1],u),lerp(a[2],b[2],u); D=math.exp(lerp(math.log(a[3]),math.log(b[3]),u)); tl=rad(lerp(a[4],b[4],u)); fov=42; N=Vector((-math.sin(rad(la))*math.cos(rad(lo)),-math.sin(rad(la))*math.sin(rad(lo)),math.cos(rad(la)))); q=geo(la,lo); nn=q.normalized(); tg=GC+q; look(tg+D*(nn*math.cos(tl)-N*math.sin(tl)),tg,N); foc,k=D,0
    else:
        a,b,u=pick(CAM,t); D=math.exp(lerp(math.log(a[3]),math.log(b[3]),u))+b[7]*math.sin(math.pi*u)**2; el,az,fov=rad(lerp(a[4],b[4],u)),rad(lerp(a[5],b[5],u)),lerp(a[6],b[6],u)
        big=max(D,.0001); w=u if abs(math.log(b[3]/a[3]))<1.2 or b[7] else (min(1,max(0,(D-a[3])/(b[3]-a[3]))) if a[3]<b[3] else 1-min(1,max(0,(D-b[3])/(a[3]-b[3]))))
        tg=Vector((0,lerp(a[1],b[1],w),lerp(a[2],b[2],w))); look(tg+D*Vector((math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el))),tg,Vector((0,0,1))); r=R if tg.y<1 else SIZE['jupiter']/2 if tg.y>20 else SIZE['earth']/2; foc=max(D-r*.8,D*.5); k=.017*(1-ss((math.log10(big)+.5)/.9))
    cd.lens=12/math.tan(rad(fov)/2); cd.dof.focus_distance=foc; cd.dof.aperture_fstop=min(5000,cd.lens*.001/(2*max(k,1e-9)*foc)) if k>1e-5 else 5000
    burn=(1-ss((t-.55)/.75)) if t<5 else ss((t-(DUR-.75))/.6); tm=t*1.1 if t<5 else (t-DUR)*1.1
    for m in (leather,thread): m.n.nodes['burn'].outputs[0].default_value=burn; m.n.nodes['time'].outputs[0].default_value=tm
    q=t if t<9 else t-DUR; ball.rotation_quaternion=TILT@Quaternion((0,0,1),rad(q*110)); gball.rotation_euler=(rad(60),rad(20),rad(t*120))
    for n,o in B.items(): o.rotation_euler=(rad(-24 if n=='saturn' else 8),rad(8 if n=='saturn' else 14),0 if n=='saturn' else rad(-60+t*22 if n!='earth' else -150+(t-3.5)*22))
    for n,o in G.items():
        e=pop((t-POP[n])/.55)*(1-ss((t-OFF[n])/.3)); e*=1+(.12*math.sin(math.pi*min(1,max(0,(t-at('inner','Earth'))/.4))) if n=='earth' else 0); o.scale=[max(e,1e-4)]*3; o.rotation_euler=(0,rad(14),rad((-150-7*26 if n=='earth' else 0)+t*26)); o['on']=e>.01
    t2=at('city','that star'); arc.data.bevel_factor_end=max(.0005,ss((t-t2)/(at('city','Kochi')-t2+.15))); arc['on']=t>t2; star['on']=t>at('city','Kochi')-.1; star.scale=[max(.01,pop((t-at('city','Kochi')+.1)/.5))]*3; star.rotation_euler=(0,0,t)
    g=onglobe(t)
    for o in TURF: o['on']=D<.3
    for o in STAD: o.hide_render=g or ('on' in o and not o['on'])
    for o in GLOBE: o.hide_render=(not g) or ('on' in o and not o['on'])
    return dict(globe=int(g),d=round(D,6),burn=burn)
def curves(idb):
    ad=idb.animation_data
    return [fc for la in ad.action.layers for s in la.strips for b in s.channelbags for fc in b.fcurves] if ad and ad.action else []
def bake():                                         # real keyframes, so motion blur works
    mv=[co,ball,gball,star]+list(B.values())+list(G.values()); hid=STAD+GLOBE; last={}; cuts=set()
    for fr in range(NF):
        r=place(fr/FPS)
        for o in mv:
            o.keyframe_insert('rotation_quaternion' if o in (co,ball) else 'rotation_euler',frame=fr)
            if o is co: o.keyframe_insert('location',frame=fr)
            if o in G.values() or o is star: o.keyframe_insert('scale',frame=fr)
        for p in ('lens','dof.focus_distance','dof.aperture_fstop'): cd.keyframe_insert(p,frame=fr)
        cu.keyframe_insert('bevel_factor_end',frame=fr)
        for m in (leather,thread):
            for q in ('burn','time'): m.n.nodes[q].outputs[0].keyframe_insert('default_value',frame=fr)
        for o in hid:
            if last.get(o.name)!=o.hide_render: o.keyframe_insert('hide_render',frame=fr); last[o.name]=o.hide_render
        if fr and r['globe']!=g0: cuts.add(fr-1)
        g0=r['globe']
    for fc in curves(co)+curves(cd)+curves(ball):
        for kp in fc.keyframe_points: kp.interpolation='CONSTANT' if round(kp.co.x) in cuts else 'LINEAR'

if MODE=='track':
    sc.render.resolution_x,sc.render.resolution_y=1080,1920; out=[]
    def P(v):
        p=world_to_camera_view(sc,co,v); return [round(p.x*1080,1),round((1-p.y)*1920,1),int(p.z>0)]
    for fr in range(NF):
        row=place(fr/FPS); bpy.context.view_layer.update(); f=960/math.tan(math.atan(12/cd.lens)); inv=co.matrix_world.inverted()
        px=lambda v,r: round(f*r/max(1e-6,-(inv@v).z),2)
        if row['globe']: row.update(delhi=P(gball.matrix_world.translation),kochi=P(star.matrix_world.translation),delhi_r=px(gball.matrix_world.translation,2.0),kochi_r=px(star.matrix_world.translation,1.0),tip=P(arcp(arc.data.bevel_factor_end)))
        else:
            row['ball']=P(ball.location)+[px(ball.location,R)]
            for n,o in B.items(): row[n]=P(o.location)+[px(o.location,SIZE[n]/2)]
            for n,o in G.items():
                if o['on']: row['mag_'+n]=P(o.location)+[px(o.location,SIZE[n]/2*MAG[n][0]*o.scale[0])]
            row['rope']=P(Vector((0,MID+ROPE,.05))); row['stumps']=P(Vector((0,STUMPS+PITCH,0)))
        out.append(row)
    json.dump(out,open(HERE+'/track.json','w')); print('tracked',NF); sys.exit()

sc.render.engine='CYCLES'; c=sc.cycles; c.use_denoising=True; c.max_bounces=3; c.diffuse_bounces=2; c.glossy_bounces=2; c.transparent_max_bounces=8; c.sample_clamp_indirect=4; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.35
sc.render.use_persistent_data=True
if MODE=='still':
    c.device='CPU'; c.samples=10; sc.render.resolution_x,sc.render.resolution_y=360,640; sc.render.image_settings.file_format='PNG'
    for t in map(float,ARGS): place(t); sc.render.filepath=f'{HERE}/still_{t:05.2f}.png'; bpy.ops.render.render(write_still=True)
else:
    n,of=int(ARGS[0]),int(ARGS[1]); c.samples=20; c.use_adaptive_sampling=False; sc.render.resolution_x,sc.render.resolution_y=1080,1920
    p=bpy.context.preferences.addons['cycles'].preferences
    for kind in ('OPTIX','CUDA'):
        try:
            p.compute_device_type=kind; p.get_devices(); g=[d for d in p.devices if d.type==kind]
            if g:
                for d in p.devices: d.use=d.type==kind
                c.device='GPU'; c.denoiser='OPTIX' if kind=='OPTIX' else 'OPENIMAGEDENOISE'; print('rendering on',g[0].name,kind); break
        except TypeError: pass
    bake(); sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=.35; sc.render.motion_blur_position='START'
    s=sc.render.image_settings; s.media_type='VIDEO'; s.file_format='FFMPEG'; x=sc.render.ffmpeg; x.format='MPEG4'; x.codec='H264'; x.constant_rate_factor='HIGH'; x.ffmpeg_preset='GOOD'; x.gopsize=30
    sc.frame_start=round(NF*n/of); sc.frame_end=round(NF*(n+1)/of)-1; sc.render.filepath=f'{HERE}/part{n}.mp4'
    if 'test' in ARGS: sc.frame_start=round(8.6*FPS); sc.frame_end=sc.frame_start+5; sc.render.resolution_percentage=25; c.samples=8
    bpy.ops.render.render(animation=True)
