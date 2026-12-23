# Generic nightlife promo (no real venue, no alcohol shown). 16 s at 120 bpm, 24 fps: one beat = 12 frames.
# blender -b --factory-startup --python scene.py -- <out folder> still <t> [...]  |  video <n> <of> [test]
import bpy, math, random, sys, os
from mathutils import Vector
OUT,MODE,*ARGS=sys.argv[sys.argv.index('--')+1:]
FPS=24; DUR=16; NF=FPS*DUR; BPS=2.0
sc=bpy.context.scene; random.seed(4)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc.render.fps=FPS; sc.frame_start=0; sc.frame_end=NF-1
MAG,CYA,VIO,AMB=(1,.03,.35),(.02,.55,1),(.35,.05,1),(1,.38,.04)
link=sc.collection.objects.link
def nt(name): m=bpy.data.materials.new(name); m.use_nodes=True; return m,m.node_tree
def pbr(name,c,rough=.5,metal=0):
    m,n=nt(name); b=n.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; return m
def glow(name,c,s):
    m,n=nt(name); n.nodes.clear(); e=n.nodes.new('ShaderNodeEmission'); o=n.nodes.new('ShaderNodeOutputMaterial'); e.inputs[0].default_value=(*c,1); e.inputs[1].default_value=s; n.links.new(e.outputs[0],o.inputs[0]); return m,e
def box(name,c,s,m,bev=0):
    x,y,z=[q/2 for q in s]; me=bpy.data.meshes.new(name); me.from_pydata([(a*x,b*y,d*z) for a in(-1,1) for b in(-1,1) for d in(-1,1)],[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]); me.materials.append(m)
    o=bpy.data.objects.new(name,me); o.location=c; link(o)
    if bev: q=o.modifiers.new('b','BEVEL'); q.width=bev; q.segments=3
    return o
def tube(name,p,q,r,m,seg=10):
    p,q=Vector(p),Vector(q); bpy.ops.mesh.primitive_cylinder_add(vertices=seg,radius=r,depth=(q-p).length,location=(p+q)/2); o=bpy.context.object; o.name=name; o.rotation_euler=(q-p).to_track_quat('Z','Y').to_euler(); o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o
FONT=os.path.join(bpy.utils.resource_path('LOCAL'),'datafiles','fonts','Inter.woff2')
def text(s,loc,size,m,rot=(math.pi/2,0,0),ext=.02):
    cu=bpy.data.curves.new('t','FONT'); cu.body=s; cu.size=size; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.extrude=ext; cu.bevel_depth=.008
    try: cu.font=bpy.data.fonts.load(FONT,check_existing=True)
    except RuntimeError: pass
    cu.materials.append(m); o=bpy.data.objects.new('t',cu); o.location=loc; o.rotation_euler=rot; link(o); return o

# ---------- dance floor ----------
dark=pbr('dark',(.012,.012,.018),.35); metal=pbr('metal',(.10,.10,.12),.3,.9); skin=pbr('people',(.022,.02,.03),.55)
m,n=nt('floor'); b=n.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.01,.01,.014,1); b.inputs['Roughness'].default_value=.12
tc=n.nodes.new('ShaderNodeTexCoord'); vm=n.nodes.new('ShaderNodeVectorMath'); vm.operation='FLOOR'; wn=n.nodes.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions='4D'; rp=n.nodes.new('ShaderNodeValToRGB'); fr=n.nodes.new('ShaderNodeVectorMath'); fr.operation='FRACTION'
sx=n.nodes.new('ShaderNodeSeparateXYZ'); ma=[n.nodes.new('ShaderNodeMath') for _ in range(5)]
ma[0].operation=ma[1].operation='PINGPONG'; ma[0].inputs[1].default_value=ma[1].inputs[1].default_value=.5; ma[2].operation='MINIMUM'; ma[3].operation='GREATER_THAN'; ma[3].inputs[1].default_value=.035; ma[4].operation='MULTIPLY'
e=rp.color_ramp; e.interpolation='CONSTANT'; e.elements[0].color=(0,0,0,1); e.elements[1].position=.62; e.elements[1].color=(*MAG,1)
for p,c in((.75,CYA),(.88,VIO)): q=e.elements.new(p); q.color=(*c,1)
n.links.new(tc.outputs['Object'],vm.inputs[0]); n.links.new(tc.outputs['Object'],fr.inputs[0]); n.links.new(vm.outputs[0],wn.inputs['Vector']); n.links.new(wn.outputs['Value'],rp.inputs[0]); n.links.new(fr.outputs[0],sx.inputs[0]); n.links.new(sx.outputs[0],ma[0].inputs[0]); n.links.new(sx.outputs[1],ma[1].inputs[0]); n.links.new(ma[0].outputs[0],ma[2].inputs[0]); n.links.new(ma[1].outputs[0],ma[2].inputs[1]); n.links.new(ma[2].outputs[0],ma[3].inputs[0])
n.links.new(rp.outputs[0],b.inputs['Emission Color']); FLOORW=wn.inputs['W']; ma[4].inputs[1].default_value=1; n.links.new(ma[3].outputs[0],ma[4].inputs[0]); n.links.new(ma[4].outputs[0],b.inputs['Emission Strength']); FLOORS=ma[4].inputs[1]
box('floor',(0,3,-.05),(18,22,.1),m); box('back',(0,12.2,4.5),(18,.2,9),dark); box('ceil',(0,3,9),(18,22,.1),dark)
for s in(-1,1): box('side',(s*7.5,3,4.5),(.2,22,9),dark)
box('stage',(0,10,.45),(11,3.4,.9),metal); box('booth',(0,9,1.45),(3.2,.8,1.1),dark,.05)
for i,c in enumerate((MAG,CYA)): box('strip',(0,8.58,1.15+i*.5),(3.0,.03,.05),glow('strip',c,3.5)[0])
for s in(-1,1):
    box('stack',(s*3.6,9.3,2.2),(1.3,1.1,2.7),dark,.04)
    for z in(1.5,2.4,3.1):
        bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=.42 if z<3 else .22,depth=.06,location=(s*3.6,8.73,z),rotation=(math.pi/2,0,0)); bpy.context.object.data.materials.append(metal)
BARS=[]
m,n=nt('eq'); n.nodes.clear(); em=n.nodes.new('ShaderNodeEmission'); ou=n.nodes.new('ShaderNodeOutputMaterial'); ge=n.nodes.new('ShaderNodeNewGeometry'); sp=n.nodes.new('ShaderNodeSeparateXYZ'); mr=n.nodes.new('ShaderNodeMapRange'); cr=n.nodes.new('ShaderNodeValToRGB'); mo=n.nodes.new('ShaderNodeMath'); gt=n.nodes.new('ShaderNodeMath')
mr.inputs[1].default_value=2; mr.inputs[2].default_value=8.2; cr.color_ramp.elements[0].color=(*VIO,1); cr.color_ramp.elements[1].color=(*AMB,1); q=cr.color_ramp.elements.new(.5); q.color=(*MAG,1); mo.operation='PINGPONG'; mo.inputs[1].default_value=.14; gt.operation='GREATER_THAN'; gt.inputs[1].default_value=.03
n.links.new(ge.outputs['Position'],sp.inputs[0]); n.links.new(sp.outputs[2],mr.inputs[0]); n.links.new(mr.outputs[0],cr.inputs[0]); n.links.new(cr.outputs[0],em.inputs[0]); n.links.new(sp.outputs[2],mo.inputs[0]); n.links.new(mo.outputs[0],gt.inputs[0]); mu=n.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=2.2; n.links.new(gt.outputs[0],mu.inputs[0]); n.links.new(mu.outputs[0],em.inputs[1]); n.links.new(em.outputs[0],ou.inputs[0]); WALL=mu.inputs[1]
for i in range(21): o=box('bar',(-5+i*.5,12,2),(.36,.05,1),m); BARS.append(o)
sign,SIGN=glow('sign',(1,.10,.45),7); NEON=text('HINJEWADI',(0,11.6,6.9),1.25,sign)
# people: simple dark figures, so nobody real is depicted
POSES={}
def figure(arms,sit=0):
    if (arms,sit) in POSES: return POSES[arms,sit]
    mb=bpy.data.metaballs.new('mb'); mb.resolution=mb.render_resolution=.028; mb.threshold=.35; ob=bpy.data.objects.new('mb',mb); link(ob)
    def el(c,r): e=mb.elements.new(type='BALL'); e.co=c; e.radius=r
    def limb(p,q,r0,r1,n=9):
        for i in range(n+1): u=i/n; el([p[j]+(q[j]-p[j])*u for j in range(3)],r0+(r1-r0)*u)
    limb((0,0,.98),(0,0,1.12),.20,.18,4)
    for x in(-.09,0,.09): limb((x,0,1.1),(x*1.25,0,1.40),.165,.17,6)
    limb((0,0,1.44),(0,.0,1.54),.09,.085,3); el((0,-.01,1.66),.165); el((0,-.02,1.73),.155); el((0,.02,1.75),.15)
    for s_ in(-1,1):
        if sit: k=(s_*.12,-.42,.92); limb((s_*.09,0,.95),k,.13,.105); limb(k,(s_*.12,-.44,.48),.10,.07); limb((s_*.12,-.44,.47),(s_*.12,-.58,.46),.065,.06,3)
        else: k=(s_*.12,-.03,.50); limb((s_*.09,0,.92),k,.14,.10); limb(k,(s_*.13,.02,.07),.10,.065); limb((s_*.13,0,.05),(s_*.14,-.13,.04),.065,.06,3)
        up=arms==2 or (arms==1 and s_==1); e=(s_*.36,-.06,1.60) if up else (s_*.31,.02,1.17); h=(s_*.25,-.10,1.93) if up else (s_*.22,-.24,1.10); sh=(s_*.21,0,1.42)
        limb(sh,e,.10,.078); limb(e,h,.075,.06); el((h[0],h[1],h[2]+(.06 if up else 0)),.075)
    bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(ob); me.materials.clear(); me.materials.append(skin); me.shade_smooth(); POSES[arms,sit]=me; return me
def person(loc,h,arms,face=0,sit=0):
    o=bpy.data.objects.new('p',figure(arms,sit)); link(o); o.location=loc; o.scale=(h*random.uniform(.92,1.06),h,h); o.rotation_euler=(0,0,face); return o
CROWD=[]
for r,y in enumerate((-1.2,.1,1.3,2.5,3.7,4.9,6.1)):
    for i in range(9):
        x=(i-4)*1.12+(.5 if r%2 else 0)+random.uniform(-.2,.2)
        if r==0 and abs(x)<1.0: continue
        e=person((x,y+random.uniform(-.2,.2),0),random.uniform(.93,1.07),random.choice((0,1,2,2)),math.pi+random.uniform(-.5,.5)); CROWD.append((e,random.uniform(0,.25),random.uniform(.05,.13),e.location.copy()))
DJ=person((0,9.75,.9),1.05,1,0)
# beams: soft cones plus real spotlights
BEAMS=[]
def beam(x,y,z,c,k):
    m,n=nt('beam'); n.nodes.clear(); ou=n.nodes.new('ShaderNodeOutputMaterial'); mx=n.nodes.new('ShaderNodeMixShader'); tr=n.nodes.new('ShaderNodeBsdfTransparent'); em=n.nodes.new('ShaderNodeEmission'); tc=n.nodes.new('ShaderNodeTexCoord'); sp=n.nodes.new('ShaderNodeSeparateXYZ'); mr=n.nodes.new('ShaderNodeMapRange'); lw=n.nodes.new('ShaderNodeLayerWeight'); iv=n.nodes.new('ShaderNodeMath'); pw=n.nodes.new('ShaderNodeMath'); ml=n.nodes.new('ShaderNodeMath')
    em.inputs[0].default_value=(*c,1); em.inputs[1].default_value=2.2; mr.inputs[1].default_value=-11; mr.inputs[2].default_value=0; mr.inputs[3].default_value=0; mr.inputs[4].default_value=.55; iv.operation='SUBTRACT'; iv.inputs[0].default_value=1; pw.operation='POWER'; pw.inputs[1].default_value=2.2; ml.operation='MULTIPLY'
    L=n.links.new; L(tc.outputs['Object'],sp.inputs[0]); L(sp.outputs[2],mr.inputs[0]); L(lw.outputs['Facing'],iv.inputs[1]); L(iv.outputs[0],pw.inputs[0]); L(pw.outputs[0],ml.inputs[0]); L(mr.outputs[0],ml.inputs[1]); L(ml.outputs[0],mx.inputs[0]); L(tr.outputs[0],mx.inputs[1]); L(em.outputs[0],mx.inputs[2]); L(mx.outputs[0],ou.inputs[0])
    N=32; v=[(0,0,0)]+[(.75*math.cos(2*math.pi*j/N),.75*math.sin(2*math.pi*j/N),-11) for j in range(N)]; me=bpy.data.meshes.new('beam'); me.from_pydata(v,[],[(0,1+j,1+(j+1)%N) for j in range(N)]); me.shade_smooth(); me.materials.append(m)
    o=bpy.data.objects.new('beam',me); o.location=(x,y,z); link(o); o.visible_shadow=False; o.visible_diffuse=False
    d=bpy.data.lights.new('spot','SPOT'); d.energy=1500; d.spot_size=.3; d.spot_blend=.6; d.color=c; d.shadow_soft_size=.1; l=bpy.data.objects.new('spot',d); l.parent=o; link(l); box('head',(x,y,z+.12),(.34,.34,.4),metal,.03); BEAMS.append((o,d,em,k))
for i,x in enumerate((-4.6,-2.3,0,2.3,4.6)): beam(x,8.0,8.3,(MAG,CYA,VIO,CYA,MAG)[i],i)
for i,x in enumerate((-4,-1.4,1.4,4)): beam(x,2.2,8.5,(AMB,VIO,MAG,CYA)[i],i+5)
for y in(8,2.2): tube('truss',(-7,y,8.55),(7,y,8.55),.07,metal)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4,radius=.75,location=(0,4.6,7.3)); BALL=bpy.context.object; BALL.data.materials.append(pbr('mirror',(.9,.9,.95),.05,1)); tube('wire',(0,4.6,8),(0,4.6,9),.02,metal)
def area(loc,rot,size,e,c):
    d=bpy.data.lights.new('a','AREA'); d.energy=e; d.size=size; d.color=c; o=bpy.data.objects.new('a',d); o.location=loc; o.rotation_euler=rot; link(o); return d
FILL=area((0,-5,7),(math.radians(48),0,0),6,130,(.45,.4,1)); WASH=area((0,11,7.5),(math.radians(-55),0,0),7,420,(1,.25,.6))

# ---------- rooftop, 200 m away ----------
X=200; wood=pbr('wood',(.16,.07,.03),.45); cloth=pbr('seat',(.03,.06,.09),.8); plate=pbr('plate',(.8,.78,.74),.3); warm,WARM=glow('bulb',(1,.55,.18),16)
box('deck',(X,2,-.05),(14,12,.1),wood); box('rail',(X,7.9,1.05),(14,.05,.05),metal)
for i in range(15): box('post',(X-7+i,7.9,.5),(.03,.03,1.05),metal)
for r in range(4):
    y=.2+r*2.3; pts=[(X-5+10*k/24,y,4.1-.75*(1-((k-12)/12)**2)+.12*r) for k in range(25)]
    for k in range(24): tube('w',pts[k],pts[k+1],.008,metal,5)
    for k in range(1,25,2): bpy.ops.mesh.primitive_uv_sphere_add(segments=14,ring_count=8,radius=.062,location=(pts[k][0],pts[k][1],pts[k][2]-.08)); bpy.context.object.data.materials.append(warm)
food=[pbr('f1',(.75,.28,.05),.5),pbr('f2',(.55,.09,.03),.5),pbr('f3',(.12,.38,.06),.6),pbr('f4',(.85,.62,.22),.5)]
for tx,ty in((-1.7,1.6),(1.7,2.6),(-1.4,4.8),(2.0,5.7)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=.55,depth=.05,location=(X+tx,ty,.75)); bpy.context.object.data.materials.append(wood); tube('leg',(X+tx,ty,0),(X+tx,ty,.73),.05,metal)
    for a in(0,math.pi): cx=X+tx+.95*math.cos(a); box('seat',(cx,ty,.45),(.5,.5,.09),cloth,.03); box('seatb',(cx+.24*math.cos(a),ty,.8),(.06,.5,.65),cloth,.03); tube('leg',(cx,ty,0),(cx,ty,.42),.04,metal)
    for j,(dx,dy) in enumerate(((-.22,.1),(.2,-.12),(.05,.27))):
        bpy.ops.mesh.primitive_cylinder_add(vertices=36,radius=.15,depth=.02,location=(X+tx+dx,ty+dy,.79)); bpy.context.object.data.materials.append(plate)
        for q in range(7): bpy.ops.mesh.primitive_uv_sphere_add(segments=10,ring_count=6,radius=random.uniform(.025,.042),location=(X+tx+dx+random.uniform(-.07,.07),ty+dy+random.uniform(-.07,.07),.82)); bpy.context.object.data.materials.append(food[(j+q)%4])
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,radius=.035,location=(X+tx,ty,.83)); bpy.context.object.data.materials.append(warm)
m,n=nt('city'); b=n.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.012,.016,.03,1); b.inputs['Roughness'].default_value=.6
ge=n.nodes.new('ShaderNodeNewGeometry'); mp=n.nodes.new('ShaderNodeVectorMath'); mp.operation='MULTIPLY'; mp.inputs[1].default_value=(.8,.8,.62); fl=n.nodes.new('ShaderNodeVectorMath'); fl.operation='FLOOR'; wn=n.nodes.new('ShaderNodeTexWhiteNoise'); fx=n.nodes.new('ShaderNodeVectorMath'); fx.operation='FRACTION'; sp=n.nodes.new('ShaderNodeSeparateXYZ'); g1=n.nodes.new('ShaderNodeMath'); g1.operation='GREATER_THAN'; g1.inputs[1].default_value=.80; g2=n.nodes.new('ShaderNodeMath'); g2.operation='GREATER_THAN'; g2.inputs[1].default_value=.42; mm=n.nodes.new('ShaderNodeMath'); mm.operation='MULTIPLY'; m2=n.nodes.new('ShaderNodeMath'); m2.operation='MULTIPLY'; m2.inputs[1].default_value=.16; cr=n.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=(1,.42,.10,1); cr.color_ramp.elements[1].color=(.35,.6,1,1)
L=n.links.new; L(ge.outputs['Position'],mp.inputs[0]); L(mp.outputs[0],fl.inputs[0]); L(mp.outputs[0],fx.inputs[0]); L(fl.outputs[0],wn.inputs['Vector']); L(wn.outputs['Value'],g1.inputs[0]); L(fx.outputs[0],sp.inputs[0]); L(sp.outputs[2],g2.inputs[0]); L(g1.outputs[0],mm.inputs[0]); L(g2.outputs[0],mm.inputs[1]); L(mm.outputs[0],m2.inputs[0]); L(m2.outputs[0],b.inputs['Emission Strength']); L(wn.outputs['Color'],cr.inputs[0]); L(cr.outputs[0],b.inputs['Emission Color'])
for i in range(46): d=random.uniform(85,260); w=random.uniform(9,19); h=random.uniform(12,30)+d*.10; box('tower',(X+random.uniform(-.62,.62)*d,d,h/2-26),(w,random.uniform(9,16),h),m)
area((X,3,4.4),(0,0,0),7,95,(1,.62,.3)); area((X-4,-3,3.5),(math.radians(60),0,math.radians(-35)),3,60,(.4,.5,1)); box('board',(X,7.8,2.72),(4.6,.06,1.25),dark,.03); OPEN=text('TONIGHT',(X,7.7,2.72),.85,glow('open',(.03,.5,1),3.5)[0])
for tx,ty,f in((-2.65,1.6,-1.57),(-.75,1.6,1.57),(.75,2.6,-1.57),(2.65,2.6,1.57),(-2.35,4.8,-1.57),(1.05,5.7,-1.57)): person((X+tx,ty,-.44),1,0,-f,1)

w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.010,.014,.045,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55
cd=bpy.data.cameras.new('cam'); cd.sensor_fit='VERTICAL'; cd.angle=math.radians(58); cd.dof.use_dof=True; cd.dof.aperture_fstop=1.1; cam=bpy.data.objects.new('cam',cd); link(cam); sc.camera=cam
lerp=lambda a,b,u:a+(b-a)*u; ease=lambda u:u*u*(3-2*u)
# shots: start, end, camera from -> to, look-at from -> to
SHOTS=[(0,4,(X-.9,-4.6,1.9),(X+.5,-2.9,2.25),(X,6,2.0),(X+.2,8,2.4)),(4,8,(0,-6.2,1.75),(0,-3.2,2.5),(0,9,3.4),(0,10,3.8)),(8,10,(3.0,5.6,2.9),(-1.6,6.0,3.2),(0,9.6,2.5),(0,9.8,2.7)),
       (10,12,(-1.5,1.0,7.9),(1.5,3.2,7.2),(0,3.6,0),(0,5.0,.6)),(12,16,(0,-5.4,2.9),(0,-6.6,4.0),(0,9,4.6),(0,10,4.7))]
def place(t):
    beat=t*BPS; f=beat%1; k=math.exp(-5*f); ib=int(beat)
    for a,b,p,q,l,m in SHOTS:
        if a<=t<b or (t>=b and b==DUR): u=ease((t-a)/(b-a)); P=Vector(p).lerp(Vector(q),u); Q=Vector(l).lerp(Vector(m),u); cam.location=P; cam.rotation_euler=(Q-P).to_track_quat('-Z','Y').to_euler(); cd.dof.focus_distance=6.5 if a<4 else (Q-P).length
    for i,o in enumerate(BARS): h=.4+3.6*abs(math.sin(i*1.7+ib*2.3+beat*.6))*(.45+.55*k)*(1-.35*abs(i-10)/10); o.scale=(1,1,h); o.location.z=2+h/2
    for e,ph,am,p in CROWD: e.location=(p.x+.05*math.sin(math.pi*beat+ph*9),p.y,p.z+am*abs(math.sin(math.pi*(beat+ph)))); e.rotation_euler.y=.07*math.sin(math.pi*beat+ph*7)
    DJ.location.z=.9+.05*abs(math.sin(math.pi*beat))
    for o,d,em,i in BEAMS: s=1 if i<5 else -1; o.rotation_euler=(math.radians(-30*s if i<5 else 8)+.34*math.sin(beat*.8+i*1.3),.42*math.sin(beat*.62+i*2.1),0); on=.35+.65*k if (ib+i)%4 else 1.35; d.energy=1700*on; em.inputs[1].default_value=2.4*on
    BALL.rotation_euler.z=t*.9; FLOORW.default_value=ib*1.37; FLOORS.default_value=.22+.6*k; WALL.default_value=.55+.75*k; SIGN.inputs[1].default_value=2.2+2.4*k; WASH.energy=260+420*k
sc.render.engine='CYCLES'; c=sc.cycles; c.use_denoising=True; c.max_bounces=5; c.transparent_max_bounces=24; sc.render.use_persistent_data=True; c.sample_clamp_indirect=4; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.55; sc.render.use_persistent_data=True
if MODE=='still':
    c.device='CPU'; c.samples=12; sc.render.resolution_x,sc.render.resolution_y=270,480; sc.render.image_settings.file_format='PNG'
    for t in map(float,ARGS): place(t); sc.render.filepath=f'{OUT}/still_{t:05.2f}.png'; bpy.ops.render.render(write_still=True)
else:
    n,of=int(ARGS[0]),int(ARGS[1]); c.samples=28; sc.render.resolution_x,sc.render.resolution_y=1080,1920; p=bpy.context.preferences.addons['cycles'].preferences
    for kind in('OPTIX','CUDA'):
        try:
            p.compute_device_type=kind; p.get_devices(); g=[d for d in p.devices if d.type==kind]
            if g:
                for d in p.devices: d.use=d.type==kind
                c.device='GPU'; c.denoiser='OPTIX' if kind=='OPTIX' else 'OPENIMAGEDENOISE'; print('rendering on',g[0].name,kind); break
        except TypeError: pass
    bpy.app.handlers.frame_change_pre.append(lambda s,*a: place(s.frame_current/FPS))
    s=sc.render.image_settings; s.media_type='VIDEO'; s.file_format='FFMPEG'; x=sc.render.ffmpeg; x.format='MPEG4'; x.codec='H264'; x.constant_rate_factor='HIGH'; x.ffmpeg_preset='GOOD'; x.gopsize=24
    sc.frame_start=round(NF*n/of); sc.frame_end=round(NF*(n+1)/of)-1; sc.render.filepath=f'{OUT}/part{n}.mp4'
    if 'test' in ARGS: sc.frame_start=94; sc.frame_end=99; sc.render.resolution_percentage=25; c.samples=8
    bpy.ops.render.render(animation=True)
