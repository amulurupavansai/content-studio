# blender -b --factory-startup --python scene.py -- <folder with timing.json> <textures folder> <mode> [...]
#   track                 write track.json (physics and screen positions, per frame), no rendering
#   still <t> [<t> ...]   small CPU test frames
#   video <n> <of> [test] render part n of <of> as part<n>.mp4 on the graphics card (falls back to CPU); test = 6 small frames
import bpy, bisect, json, math, sys
from mathutils import Matrix, Vector
from bpy_extras.object_utils import world_to_camera_view
HERE,TEX,MODE,*ARGS=sys.argv[sys.argv.index('--')+1:]
T=json.load(open(HERE+'/timing.json')); L={l['key']:l for l in T['lines']}; DUR=T['dur']; FPS=30; NF=round(DUR*FPS)
st=lambda k:L[k]['start']; en=lambda k:L[k]['end']
def at(key,frag): l=L[key]; return l['start']+(l['end']-l['start'])*l['text'].index(frag)/len(l['text'])
sc=bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc.render.fps=FPS; sc.frame_start=0; sc.frame_end=NF-1
K=1e-3                                            # 1 blender unit = 1,000 km
R,CMB,ICB,TZ,MOHO,KOLA=6371.0,3480.0,1221.5,5701.0,6346.6,12.262   # km: PREM boundaries, and the depth of the Kola borehole
ss=lambda x:(lambda v:v*v*v*(v*(6*v-15)+10))(min(1,max(0,x)))
lerp=lambda a,b,u:a+(b-a)*u

# --- the fall: PREM density (Dziewonski & Anderson 1981), no air, tunnel along the spin axis, integrated with RK4 -----------------
PREM=[(0,1221.5,(13.0885,0,-8.8381,0)),(1221.5,3480,(12.5815,-1.2638,-3.6426,-5.5281)),(3480,5701,(7.9565,-6.4761,5.5283,-3.0807)),(5701,5771,(5.3197,-1.4836,0,0)),(5771,5971,(11.2494,-8.0298,0,0)),
      (5971,6151,(7.1089,-3.8045,0,0)),(6151,6346.6,(2.6910,.6924,0,0)),(6346.6,6356,(2.9,0,0,0)),(6356,6368,(2.6,0,0,0)),(6368,6371,(1.02,0,0,0))]
def grav(r):                                      # m/s2 at radius r (km), signed
    a=abs(r); m=0
    if a<1e-6: return 0.0
    for lo,hi,c in PREM:
        if a<=lo: break
        b=min(hi,a); m+=4*math.pi*1e12*sum(q*(b**(n+3)-lo**(n+3))/((n+3)*R**n) for n,q in enumerate(c))
    return math.copysign(6.6743e-11*m/(a*1e3)**2,r)
FALL=[(R,0.0)]; x,v=R,0.0; f=lambda r:-grav(r)/1e3
while x>0:                                        # one second per step, down to the centre; the other half is its mirror image
    a1,b1=f(x),v; a2,b2=f(x+b1/2),v+a1/2; a3,b3=f(x+b2/2),v+a2/2; a4,b4=f(x+b3),v+a3
    x+=(b1+2*b2+2*b3+b4)/6; v+=(a1+2*a2+2*a3+a4)/6; FALL.append((x,v))
HALF=len(FALL)-2+FALL[-2][0]/(FALL[-2][0]-FALL[-1][0]); TRIP=2*HALF
def fall(tau):                                    # -> position on the axis (km, + = north), speed (km/s)
    tau=min(max(tau,0),TRIP); q=min(tau,TRIP-tau); i=min(int(q),len(FALL)-2); u=q-i
    p,s=lerp(FALL[i][0],FALL[i+1][0],u),-lerp(FALL[i][1],FALL[i+1][1],u); return (p if tau<=HALF else -p),s
def when(depth): i=next(j for j,(p,_) in enumerate(FALL) if R-p>=depth); a,b=R-FALL[i-1][0],R-FALL[i][0]; return i-1+(depth-a)/(b-a)
print(f'surface gravity {grav(R):.3f} | trip {TRIP/60:.2f} min | centre {HALF/60:.2f} min at {-FALL[-1][1]*3600:,.0f} km/h | Kola depth {when(KOLA):.1f} s | core {when(R-CMB)/60:.2f} min | inner core {when(R-ICB)/60:.2f} min | gravity at core {grav(CMB)/grav(R):.3f}')

# --- story time -> seconds of fall ------------------------------------------------------------------------------------------------
JUMP=at('hook','Jump')+.1; FLIP=en('centre')-.1; STOP=at('out','You stop')+.1
KEYS=[(0,0),(JUMP,0),(at('kola',"you're"),when(KOLA)),(en('kola')-.1,when(29)),(st('mantle')+.9,when(230)),(at('outer','liquid'),when(R-CMB)+4),(en('outer')-.1,when(3240)),(at('centre','The centre')+.3,HALF-3),(at('centre','but'),HALF+2.5),(FLIP,HALF+26),(FLIP+1.2,HALF+95),(st('out'),TRIP-95),(STOP,TRIP),(DUR+1,TRIP)]
def tau(t):                                       # monotone cubic through KEYS
    X,Y=zip(*KEYS); d=[(Y[i+1]-Y[i])/(X[i+1]-X[i]) for i in range(len(X)-1)]
    m=[0]+[0 if d[i-1]*d[i]<=0 else 2*d[i-1]*d[i]/(d[i-1]+d[i]) for i in range(1,len(d))]+[0]
    i=min(max(bisect.bisect_right(X,t)-1,0),len(d)-1); h=X[i+1]-X[i]; u=min(1,max(0,(t-X[i])/h)); return Y[i]*(1+2*u)*(1-u)**2+h*m[i]*u*(1-u)**2+Y[i+1]*u*u*(3-2*u)+h*m[i+1]*u*u*(u-1)

# --- shared animated values: tunnel radius, clock, height of view, capsule position, ring spacing and weight, streak scroll --------
NG=bpy.data.node_groups.new('live','ShaderNodeTree'); go=NG.nodes.new('NodeGroupOutput'); LIVE={}
for n in ('rho','clock','view','cap','ring','fade','scroll','pulse'):
    NG.interface.new_socket(n,in_out='OUTPUT',socket_type='NodeSocketFloat'); v=NG.nodes.new('ShaderNodeValue'); LIVE[n]=v.outputs[0]; NG.links.new(v.outputs[0],go.inputs[n])
class G:                                          # small helper for writing node graphs as expressions
    def __init__(s,name):
        s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.m.cycles.emission_sampling='NONE'; s.t=s.m.node_tree; s.t.nodes.clear(); s.out=s.n('OutputMaterial'); s.live=s.t.nodes.new('ShaderNodeGroup'); s.live.node_tree=NG; s.P=s.n('TexCoord').outputs['Object']
        q=s.n('SeparateXYZ',s.P); s.x,s.y,s.z=q.outputs; s.r=s.vm('LENGTH',s.P); s.axis=s.op('SQRT',s.op('ADD',s.op('MULTIPLY',s.x,s.x),s.op('MULTIPLY',s.y,s.y)))
    def put(s,i,v):
        if v is None: return
        if isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,i)
        else: i.default_value=v
    def n(s,kind,*a,**k):
        q=s.t.nodes.new('ShaderNode'+kind)
        for i,v in enumerate(a): s.put(q.inputs[i],v)
        for i,v in k.items(): s.put(q.inputs[i.replace('_',' ')],v)
        return q
    def op(s,o,a,b=None,c=None): q=s.n('Math',a,b,c); q.operation=o; return q.outputs[0]
    def vm(s,o,a,b=None): q=s.n('VectorMath',a,b); q.operation=o; return q.outputs['Value' if o=='LENGTH' else 'Vector']
    def scale(s,a,k): q=s.n('VectorMath',a); q.operation='SCALE'; s.put(q.inputs['Scale'],k); return q.outputs[0]
    def noise(s,p,sc,d=4,w=None,rough=.55,dist=0):
        q=s.n('TexNoise'); q.noise_dimensions='4D' if w is not None else '3D'; s.put(q.inputs['Vector'],p); s.put(q.inputs['Scale'],sc); s.put(q.inputs['Detail'],d); s.put(q.inputs['Roughness'],rough); s.put(q.inputs['Distortion'],dist)
        if w is not None: s.put(q.inputs['W'],w)
        return q
    def step(s,a,lo,hi): q=s.n('MapRange',a,lo,hi); q.interpolation_type='SMOOTHSTEP'; return q.outputs[0]
    def ramp(s,a,*st):
        q=s.n('ValToRGB',a); e=q.color_ramp.elements
        while len(e)<len(st): e.new(.5)
        for i,(p,c) in zip(e,st): i.position=p; i.color=(*c,1)
        return q.outputs[0]
    def mix(s,f,a,b): q=s.t.nodes.new('ShaderNodeMix'); q.data_type='RGBA'; s.put(q.inputs[0],f); s.put(q.inputs[6],a); s.put(q.inputs[7],b); return q.outputs[2]
    def ridge(s,a,p): return s.op('POWER',s.op('SUBTRACT',1,s.op('MULTIPLY',s.op('ABSOLUTE',s.op('SUBTRACT',a,.5)),4),),p)
    def shade(s,sh):                              # cut the round tunnel out of whatever this is
        q=s.n('MixShader',s.op('LESS_THAN',s.axis,s.live.outputs['rho']),sh,s.n('BsdfTransparent').outputs[0]); s.t.links.new(q.outputs[0],s.out.inputs[0]); return s.m
    def trim(s,col,strength):                     # cool light spilling from the tunnel and the capsule on to the rock
        rho=s.live.outputs['rho']; e=s.op('MULTIPLY',s.step(s.axis,s.op('MULTIPLY',rho,1.22),s.op('MULTIPLY',rho,1.02)),.9)
        d=s.vm('LENGTH',s.vm('SUBTRACT',s.P,s.n('CombineXYZ',0,0,s.live.outputs['cap']).outputs[0])); g=s.op('POWER',s.step(d,s.op('MULTIPLY',s.live.outputs['view'],.17),0),2)
        k=s.op('ADD',e,s.op('MULTIPLY',g,.75)); return s.mix(s.op('MINIMUM',k,1),col,(.12,.75,1,1)),s.op('ADD',strength,s.op('MULTIPLY',k,1.3))
    def solid(s,base,em,strength,h=None,rough=.8,bump=.4,dist=.02):
        c,e=s.trim(em,strength); b=s.n('BsdfPrincipled'); s.put(b.inputs['Base Color'],base); s.put(b.inputs['Roughness'],rough); s.put(b.inputs['Specular IOR Level'],.2); s.put(b.inputs['Emission Color'],c); s.put(b.inputs['Emission Strength'],e)
        if h is not None: q=s.n('Bump'); s.put(q.inputs['Strength'],bump); s.put(q.inputs['Distance'],dist); s.put(q.inputs['Height'],h); s.t.links.new(q.outputs[0],b.inputs['Normal'])
        return s.shade(b.outputs[0])

# mantle: dark red-brown rock, hotter and brighter towards the core
g=G('rock'); w=g.op('MULTIPLY',g.live.outputs['clock'],.05)
warp=g.scale(g.vm('SUBTRACT',g.noise(g.P,.9,1,w).outputs['Color'],(.5,.5,.5)),1.2); p=g.vm('ADD',g.P,warp)
big=g.noise(p,1.5,6,None,.62).outputs[0]; vein=g.op('MAXIMUM',g.ridge(g.noise(p,1.5,3,None,.5).outputs[0],8),0)
hot=g.op('ADD',g.op('DIVIDE',g.op('SUBTRACT',g.r,CMB*K),(R-CMB)*K),g.op('MULTIPLY',g.op('SUBTRACT',big,.5),.8))
upper=g.step(g.r,(TZ-6)*K,(TZ+6)*K); col=g.mix(g.op('MULTIPLY',upper,.5),g.ramp(hot,(0,(.9,.13,.008)),(.3,(.62,.06,.006)),(.62,(.32,.024,.005)),(1,(.11,.011,.006))),(.30,.04,.018,1))
line=g.step(g.op('ABSOLUTE',g.op('SUBTRACT',g.r,TZ*K)),g.op('MULTIPLY',g.live.outputs['view'],.0022),0); vk=g.op('MULTIPLY',vein,g.op('SUBTRACT',1,g.op('MULTIPLY',hot,.6)))
glow=g.op('ADD',g.op('MULTIPLY_ADD',g.op('SUBTRACT',1.1,g.op('MINIMUM',hot,1)),.5,g.op('MULTIPLY',vk,.55)),g.op('MULTIPLY',line,.5)); ROCK=g.solid((.07,.012,.006,1),g.mix(g.op('MULTIPLY',vk,.6),col,(1,.24,.02,1)),g.op('ADD',glow,.14),g.noise(g.P,3.2,5,None,.62).outputs[0],.85,.6,.09)
# the same rock from close up: the crust, 24 km thick in PREM, and the top of the mantle
g=G('crust'); cr=g.noise(g.vm('MULTIPLY',g.vm('ADD',g.P,g.scale(g.noise(g.P,60,2).outputs['Color'],.008)),(1,1,3.2)),95,6,None,.62).outputs[0]; crack=g.op('MULTIPLY',g.op('MAXIMUM',g.ridge(g.noise(g.P,75,4,None,.55).outputs[0],12),0),g.step(g.live.outputs['view'],.4,.09))
rock=g.ramp(cr,(.28,(.03,.02,.018)),(.45,(.13,.075,.05)),(.58,(.27,.165,.11)),(.75,(.5,.37,.27))); incr=g.step(g.r,(MOHO-.7)*K,(MOHO+.7)*K); deep=g.step(g.r,R*K,(MOHO-8)*K); ck=g.op('MULTIPLY',crack,deep)
lo=g.mix(g.op('MULTIPLY',crack,.7),g.ramp(cr,(.3,(.13,.014,.006)),(.55,(.42,.045,.01)),(.8,(.85,.17,.02))),(1,.3,.03,1))
CRUST=g.solid(g.mix(incr,(.12,.03,.02,1),rock),g.mix(incr,lo,g.mix(g.op('MULTIPLY',ck,.8),rock,(1,.22,.02,1))),g.mix(incr,g.op('MULTIPLY_ADD',crack,.6,.6),g.op('MULTIPLY_ADD',ck,.7,.22)),cr,.85,.6,.004)
# liquid outer core: bright metal, slowly swirling
g=G('liquid'); w=g.op('MULTIPLY',g.live.outputs['clock'],.16)
a=g.scale(g.vm('SUBTRACT',g.noise(g.P,1.1,2,w).outputs['Color'],(.5,.5,.5)),1.6); p=g.vm('ADD',g.P,a); a=g.scale(g.vm('SUBTRACT',g.noise(p,2.4,1,w).outputs['Color'],(.5,.5,.5)),.6); p=g.vm('ADD',p,a)
sw=g.noise(p,2.0,5,w,.56).outputs[0]; heat=g.op('ADD',sw,g.op('MULTIPLY',g.op('SUBTRACT',(CMB+ICB)/2*K,g.r),.07)); hi=g.op('POWER',g.step(heat,.5,.78),2)
skin=g.step(g.r,(CMB-170)*K,CMB*K); col=g.mix(skin,g.ramp(heat,(.24,(.5,.035,.003)),(.4,(.95,.15,.006)),(.54,(1,.31,.012)),(.72,(1,.56,.06))),(1,.5,.05,1)); LIQ=g.solid((.12,.025,.003,1),col,g.op('MULTIPLY_ADD',hi,1.6,g.op('MULTIPLY_ADD',sw,1.35,g.op('MULTIPLY_ADD',skin,.7,.2))),None,.35)
# solid inner core: pale gold, crystalline
g=G('crystal'); a=g.scale(g.vm('SUBTRACT',g.noise(g.P,2.6,3).outputs['Color'],(.5,.5,.5)),.4); q=g.n('TexVoronoi'); g.put(q.inputs['Vector'],g.vm('ADD',g.P,a)); g.put(q.inputs['Scale'],3.4); cell=g.n('SeparateColor',q.outputs['Color']).outputs[0]
e=g.n('TexVoronoi'); e.feature='DISTANCE_TO_EDGE'; g.put(e.inputs['Vector'],g.vm('ADD',g.P,a)); g.put(e.inputs['Scale'],3.4); edge=g.step(e.outputs[0],.06,0); fine=g.noise(g.P,9,5,None,.6).outputs[0]
lum=g.op('ADD',g.op('MULTIPLY',cell,.55),g.op('MULTIPLY',fine,.7)); core=g.step(g.r,ICB*K,0); col=g.ramp(g.op('MULTIPLY_ADD',core,.3,lum),(.3,(.9,.28,.012)),(.65,(1,.5,.055)),(1.05,(1,.74,.22))); CRY=g.solid((.12,.05,.01,1),g.mix(g.op('MULTIPLY',edge,.3),col,(1,.8,.4,1)),g.op('MULTIPLY_ADD',lum,.95,g.op('MULTIPLY_ADD',edge,.35,g.op('MULTIPLY_ADD',core,1.0,.55))),None,.35)
# the ground, the clouds and the thin blue rim of air
g=G('ground'); i=g.n('TexImage'); i.image=bpy.data.images.load(f'{TEX}/2k_earth_daymap.jpg'); g.t.links.new(g.n('TexCoord').outputs['UV'],i.inputs[0]); b=g.n('BsdfPrincipled'); ice=g.noise(g.P,70,9,None,.65).outputs[0]; near=g.step(g.live.outputs['view'],.6,.12)
gc=g.mix(near,i.outputs[0],g.ramp(ice,(.35,(.5,.66,.85)),(.58,(.95,.98,1)))); g.put(b.inputs['Base Color'],gc); g.put(b.inputs['Emission Color'],gc); g.put(b.inputs['Emission Strength'],g.op('MULTIPLY_ADD',near,.12,.3)); g.put(b.inputs['Roughness'],.7); g.put(b.inputs['Specular IOR Level'],.15); GROUND=g.shade(b.outputs[0])
g=G('clouds'); i=g.n('TexImage'); i.image=bpy.data.images.load(f'{TEX}/2k_earth_clouds.jpg'); mp=g.n('Mapping'); g.t.links.new(g.n('TexCoord').outputs['UV'],mp.inputs[0]); cloud=mp.inputs['Location']; g.t.links.new(mp.outputs[0],i.inputs[0]); b=g.n('BsdfDiffuse',(1,1,1,1)); q=g.n('MixShader',i.outputs[0],g.n('BsdfTransparent').outputs[0],b.outputs[0]); CLOUD=g.shade(q.outputs[0])
g=G('air'); lw=g.n('LayerWeight',.5); q=g.n('MixShader',g.op('MULTIPLY',g.op('MULTIPLY',g.op('POWER',lw.outputs['Facing'],4),g.step(g.live.outputs['view'],1,4)),g.op('SUBTRACT',1,g.n('NewGeometry').outputs['Backfacing'])),g.n('BsdfTransparent').outputs[0],g.n('Emission',(.25,.55,1,1),1.7).outputs[0]); AIR=g.shade(q.outputs[0])
# tunnel wall: seen only from the inside, dark with light rings, streaks rush past with the capsule's speed
g=G('tunnel'); li=g.live.outputs; half=g.op('MULTIPLY',li['view'],.0019)
def rings(per): return g.step(g.op('PINGPONG',g.op('ADD',g.z,20),g.op('MULTIPLY',per,.5)),half,g.op('MULTIPLY',half,.4))
band=g.op('MAXIMUM',g.op('MULTIPLY',rings(li['ring']),li['fade']),rings(g.op('MULTIPLY',li['ring'],2)))
ang=g.op('ARCTAN2',g.x,g.y); sv=g.n('CombineXYZ',g.op('MULTIPLY',ang,5),g.op('MULTIPLY_ADD',g.op('DIVIDE',g.op('SUBTRACT',g.z,li['cap']),li['view']),5,li['scroll']),0).outputs[0]; streak=g.op('POWER',g.step(g.noise(sv,1.6,2).outputs[0],.5,.8),1.5)
pz=g.op('SUBTRACT',g.z,li['pulse']); pul=g.op('MULTIPLY',g.op('GREATER_THAN',pz,0),g.op('POWER',g.step(pz,3.2,0),2)); b=g.op('ADD',g.op('MULTIPLY',pul,3.5),g.op('ADD',g.op('MULTIPLY',band,3.2),g.op('MULTIPLY_ADD',streak,4.2,.10))); em=g.n('Emission',g.mix(g.op('MAXIMUM',band,pul),(.05,.32,.62,1),(.3,.85,1,1)),b); q=g.n('MixShader',g.n('NewGeometry').outputs['Backfacing'],g.n('BsdfTransparent').outputs[0],em.outputs[0]); g.t.links.new(q.outputs[0],g.out.inputs[0]); TUBE=g.m
# capsule, its halo and its tail
g=G('capsule'); belt=g.step(g.op('ABSOLUTE',g.z),.34,.28); q=g.n('Emission',g.mix(belt,(.62,.93,1,1),(1,.42,.04,1)),g.op('SUBTRACT',3.4,g.op('MULTIPLY',belt,2))); g.t.links.new(q.outputs[0],g.out.inputs[0]); CAPS=g.m
def halo(name,fac,col,s):
    g=G(name); q=g.n('MixShader',fac(g),g.n('BsdfTransparent').outputs[0],g.n('Emission',(*col,1),s).outputs[0]); g.t.links.new(q.outputs[0],g.out.inputs[0]); return g.m
HALO=halo('halo',lambda g:g.op('MULTIPLY',g.op('POWER',g.step(g.r,1,0),2.2),.75),(.2,.75,1),2.2)
TAIL=halo('tail',lambda g:g.op('MULTIPLY',g.op('MULTIPLY',g.op('POWER',g.step(g.op('ABSOLUTE',g.x),1,0),1.5),g.op('POWER',g.op('SUBTRACT',1,g.op('MINIMUM',g.op('MAXIMUM',g.z,0),1)),1.8)),.8),(.3,.82,1),3)

# --- the cut-open Earth: each shell has a slightly narrower opening than the one around it, so the cut steps inwards ----------------
EARTH=bpy.data.objects.new('earth',None); sc.collection.objects.link(EARTH)
def add(name,v,f,mat,uv=None,smooth=True,parent=EARTH):
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.materials.append(mat)
    if uv:
        u=me.uv_layers.new()
        for l in me.loops: u.data[l.index].uv=uv[l.vertex_index]
    me.update(); me.polygons.foreach_set('use_smooth',[smooth]*len(me.polygons)); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); o.parent=parent; return o
def shell(name,rad,half,mat,NU=160,NV=120,lon=.0):  # sphere without the wedge that opens towards the camera (-Y)
    a0=math.radians(half); v=[];uv=[];f=[]
    for j in range(NV+1):
        la=-math.pi/2+math.pi*j/NV
        for i in range(NU+1): a=a0+(2*math.pi-2*a0)*i/NU; v.append((rad*K*math.cos(la)*math.sin(a),-rad*K*math.cos(la)*math.cos(a),rad*K*math.sin(la))); uv.append((a/2/math.pi+lon,j/NV))
    for j in range(NV):
        for i in range(NU): p=j*(NU+1)+i; f.append((p,p+1,p+NU+2,p+NU+1))
    return add(name,v,f,mat,uv)
def cut(name,rad,half,mat,N=240):                 # the two flat faces of the cut
    out=[]
    for s in (1,-1):
        a=s*math.radians(half); v=[(rad*K*math.cos(q)*math.sin(a),-rad*K*math.cos(q)*math.cos(a),rad*K*math.sin(q)) for q in (-math.pi/2+math.pi*i/N for i in range(N+1))]; f=[tuple(range(N+1))]; out.append(add(name,v,[f[0] if s<0 else f[0][::-1]],mat,None,False))
    return out
OPEN=(55,49,43); LON=.49                         # the Americas on one side of the cut, India on the other
FAR=cut('rock',R,OPEN[0],ROCK); NEAR=cut('crust',R,OPEN[0],CRUST); shell('ground',R,OPEN[0],GROUND,lon=LON); CL=shell('clouds',R*1.006,OPEN[0]+.4,CLOUD,lon=LON); AI=shell('air',R*1.013,OPEN[0],AIR); CL.visible_shadow=AI.visible_shadow=False
cut('liquid',CMB,OPEN[1],LIQ); shell('liquid_s',CMB,OPEN[1],LIQ); cut('crystal',ICB,OPEN[2],CRY); shell('crystal_s',ICB,OPEN[2],CRY,96,64)
N=64; ZT=R*K; TB=add('tunnel',[(math.sin(2*math.pi*i/N),math.cos(2*math.pi*i/N),z) for z in (-ZT,ZT) for i in range(N)],[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)],TUBE)
me=TB.data; nrm=me.polygons[0]; c=nrm.center
if nrm.normal.x*c.x+nrm.normal.y*c.y<0: me.flip_normals()
bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=1); CP=bpy.context.object; CP.name='capsule'; bpy.ops.object.shade_smooth(); CP.data.materials.append(CAPS); CP.parent=EARTH
for q in CP.data.vertices: q.co.z+=.62*(1 if q.co.z>1e-4 else -1 if q.co.z<-1e-4 else 0)
HL=add('halo',[(-1,0,-1),(1,0,-1),(1,0,1),(-1,0,1)],[(0,1,2,3)],HALO,None,False); TL=add('tail',[(-1,0,0),(1,0,0),(1,0,1),(-1,0,1)],[(0,1,2,3)],TAIL,None,False)
for o in (CP,HL,TL,TB): o.visible_shadow=False

# light and sky
def sun(e,rot,col,ang):
    d=bpy.data.lights.new('sun','SUN'); d.energy=e; d.angle=ang; d.color=col; o=bpy.data.objects.new('sun',d); o.rotation_euler=[math.radians(q) for q in rot]; sc.collection.objects.link(o)
sun(4.2,(62,0,-48),(1,.95,.88),.01); sun(.7,(70,0,62),(.7,.8,1),.2)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; n=w.node_tree; bg=n.nodes['Background']; tc=n.nodes.new('ShaderNodeTexCoord')
vo=n.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=170; r=n.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(1,1,1,1); r.color_ramp.elements[1].color=(0,0,0,1); r.color_ramp.elements[1].position=.075
br=n.nodes.new('ShaderNodeTexNoise'); br.inputs['Scale'].default_value=60; pw=n.nodes.new('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=4
nb=n.nodes.new('ShaderNodeTexNoise'); nb.inputs['Scale'].default_value=2.2; nb.inputs['Detail'].default_value=5; nr=n.nodes.new('ShaderNodeValToRGB'); nr.color_ramp.elements[0].position=.42; nr.color_ramp.elements[0].color=(.0012,.0018,.005,1); nr.color_ramp.elements[1].position=.8; nr.color_ramp.elements[1].color=(.016,.02,.055,1)
ml=n.nodes.new('ShaderNodeVectorMath'); ml.operation='SCALE'; ad=n.nodes.new('ShaderNodeVectorMath'); ad.operation='ADD'; gn=n.nodes.new('ShaderNodeMath'); gn.operation='MULTIPLY'; gn.inputs[1].default_value=9
for a in (vo,br,nb): n.links.new(tc.outputs['Generated'],a.inputs['Vector'])
n.links.new(vo.outputs['Distance'],r.inputs[0]); n.links.new(br.outputs[0],pw.inputs[0]); n.links.new(pw.outputs[0],gn.inputs[0]); n.links.new(r.outputs[0],ml.inputs[0]); n.links.new(gn.outputs[0],ml.inputs['Scale']); n.links.new(nb.outputs[0],nr.inputs[0]); n.links.new(nr.outputs[0],ad.inputs[0]); n.links.new(ml.outputs[0],ad.inputs[1]); n.links.new(ad.outputs[0],bg.inputs[0])

# camera: (time, height of view in km, how far it follows the capsule 0-1, where the capsule or the centre of Earth sits: fraction of the view above the middle, tilt)
FULL=25600
CAM=[(0,FULL,0,-.012,8),(JUMP-.5,FULL*.86,0,-.012,8),(at('kola','in,')-.1,46,1,.07,15),(at('kola','ever'),62,1,.05,14),(st('mantle')+1.3,4300,1,.05,8),(at('outer','the rock')-.2,4700,1,.05,8),(at('outer','liquid')+.2,3900,1,.05,8),(at('outer','gravity')+1.1,1700,1,.05,10),(en('outer')-.2,2000,1,.05,10),(at('centre','The centre')-.1,4500,1,.02,8),(at('centre','but')-.2,2500,1,.02,11),(FLIP-.2,3300,1,.02,9),
     (st('wall')+.3,FULL,0,-.012,8),(en('wall')-.1,FULL*.92,0,-.012,8),(STOP-.1,7600,1,.09,11),(at('out','and fall')+.3,5300,1,.09,11),(DUR,FULL,0,-.012,8)]
def cam(t):
    for A,B in zip(CAM,CAM[1:]):
        if t<=B[0]: u=ss((t-A[0])/(B[0]-A[0])); return [math.exp(lerp(math.log(A[1]),math.log(B[1]),u))]+[(A[1],B[1],A[2],B[2],A[3],B[3],A[4],B[4],u)]
    return [CAM[-1][1],(*[q for q in CAM[-1][1:] for _ in (0,1)],1)]
cd=bpy.data.cameras.new('cam'); cd.sensor_fit='VERTICAL'; cd.angle=math.radians(20); cd.clip_end=1000; cd.clip_start=.01; co=bpy.data.objects.new('cam',cd); sc.collection.objects.link(co); sc.camera=co
def flip(t): return math.pi*ss((t-FLIP)/1.5)       # past the centre, "down" becomes "up": the view turns over, and the far pole comes out on top
SCROLL=[0.0]
for fr in range(NF+1): SCROLL.append(SCROLL[-1]+.16*(fall(tau(fr/FPS))[1]/9.92)**.8)
def place(t):
    ta=tau(t); x,v=fall(ta); h,(h0,h1,f0,f1,o0,o1,e0,e1,u)=cam(t); ph=flip(t); up,side=x*math.cos(ph),x*math.sin(ph)
    if h0==h1: s=u
    else: s=(h-h0)/(h1-h0)                        # keep the point the zoom aims at still while the view shrinks or grows
    fo=lerp(f0,f1,s if abs(math.log(h1/h0))>.6 else u); cz=(up*fo-lerp(o0,o1,u)*h)*K; EL=math.radians(lerp(e0,e1,u)); AZ=math.radians(14*math.sin(2*math.pi*t/DUR*2)); D=h*K/2/math.tan(math.radians(10))
    co.location=(side*fo*K+D*math.cos(EL)*math.sin(AZ),-D*math.cos(EL)*math.cos(AZ),cz+D*math.sin(EL)); co.rotation_euler=(math.pi/2-EL,0,AZ)
    EARTH.rotation_euler=(0,ph,0); rho=h*lerp(.0135,.021,ss((FULL-h)/15000)); cr=rho*.46; TB.scale=(rho*K,rho*K,math.sqrt(1-(rho/R)**2))
    CP.location=(0,0,x*K); CP.scale=(cr*K,)*3; HL.location=(0,-cr*1.2*K,x*K); q=cr*5.6*(1+.07*math.sin(t*9)); HL.scale=(q*K,)*3
    TL.location=(0,-cr*.2*K,x*K); TL.scale=(cr*.95*K,1,max(.001,h*.17*(v/9.92)**.7)*K)
    lv=math.log2(h*.055); k=math.floor(lv)
    for n,val in dict(rho=rho*K,clock=t,view=h*K,cap=x*K,ring=2.0**k*K,fade=1-(lv-k),scroll=SCROLL[min(NF,round(t*FPS))],pulse=5.4-13.5*t/(JUMP-.1) if t<JUMP else -20).items(): LIVE[n].default_value=val
    cloud.default_value=(t/DUR*.03,0,0); CL.hide_render=h<1500
    for o in FAR: o.hide_render=h<700
    for o in NEAR: o.hide_render=h>=700
    return dict(t=round(t,3),h=round(h,1),tau=round(ta,2),x=round(x,3),depth=round(R-abs(x),3),speed=abs(round(v*3600,1)),g=round(abs(grav(x))/grav(R),4),flip=round(ph,3))
def bake():                                       # real keyframes, so motion blur works
    for fr in range(NF):
        place(fr/FPS)
        for o in (co,EARTH,TB,CP,HL,TL):
            for ch in ('location','rotation_euler','scale'): o.keyframe_insert(ch,frame=fr)
        for q in LIVE.values(): q.keyframe_insert('default_value',frame=fr)
        cloud.keyframe_insert('default_value',frame=fr)
        for o in [CL]+FAR+NEAR: o.keyframe_insert('hide_render',frame=fr)

if MODE=='track':
    sc.render.resolution_x,sc.render.resolution_y=1080,1920; out=[]
    for fr in range(NF):
        row=place(fr/FPS); bpy.context.view_layer.update(); M=EARTH.matrix_world
        for n,z in dict(cap=row['x'],centre=0,north=R,south=-R,kola=R-KOLA,moho=MOHO,tz=TZ,cmb=CMB,icb=ICB).items():
            p=world_to_camera_view(sc,co,M@Vector((0,0,z*K))); row[n]=[round(max(-1e5,min(1e5,p.x*1080)),1),round(max(-1e5,min(1e5,(1-p.y)*1920)),1)]
        out.append(row)
    json.dump(dict(trip=TRIP,half=HALF,kola=when(KOLA),stop=STOP,jump=JUMP,flip=FLIP,rows=out),open(HERE+'/track.json','w')); print('tracked',NF); sys.exit()

sc.render.engine='CYCLES'; c=sc.cycles; c.use_denoising=True; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.adaptive_min_samples=6; c.max_bounces=2; c.diffuse_bounces=1; c.glossy_bounces=1; c.transparent_max_bounces=14; sc.view_settings.view_transform='Khronos PBR Neutral'; sc.view_settings.exposure=-.1
sc.render.use_persistent_data=True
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
    if 'test' in ARGS: sc.frame_start=round(9.6*FPS); sc.frame_end=sc.frame_start+5; sc.render.resolution_percentage=25; c.samples=8
    bpy.ops.render.render(animation=True)
