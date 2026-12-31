import bpy, json, math, sys, os
from mathutils import noise, Vector
A=sys.argv[sys.argv.index('--')+1:]; HERE=A[0]; MODE='sprites'
T=json.load(open(HERE+'/timing.json')); L={l['key']:l for l in T['lines']}
FPS=24; sc=bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
U=1/100.0   # 1 blender unit = 100 m
def mat(name,c,rough=.7,metal=0,emit=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if emit: b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=emit
    return m
def lathe(name,prof,n,m,flute=0,loc=(0,0,0)):
    v=[];f=[]
    for r,z in prof:
        for i in range(n):
            a=2*math.pi*i/n; rr=r*(1+flute*(1 if i%2 else -1)); v.append((rr*math.cos(a)*U,rr*math.sin(a)*U,z*U))
    for j in range(len(prof)-1):
        for i in range(n): f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    f.append(tuple(range((len(prof)-1)*n,len(prof)*n)))
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); o=bpy.data.objects.new(name,me); me.materials.append(m); o.location=loc; sc.collection.objects.link(o); return o
def box(name,cx,cy,z0,z1,w,d,m,rot=0,parent=None,top=None):
    top=top or (w,d); v=[(-w/2,-d/2,z0),(w/2,-d/2,z0),(w/2,d/2,z0),(-w/2,d/2,z0),(-top[0]/2,-top[1]/2,z1),(top[0]/2,-top[1]/2,z1),(top[0]/2,top[1]/2,z1),(-top[0]/2,top[1]/2,z1)]
    c,s=math.cos(rot),math.sin(rot); v=[((x*c-y*s+cx)*U,(x*s+y*c+cy)*U,z*U) for x,y,z in v]
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7),(0,3,2,1)]); me.materials.append(m)
    o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); o.parent=parent; return o
def empty(n,loc): 
    e=bpy.data.objects.new(n,None); e.location=loc; sc.collection.objects.link(e); return e
red=mat('sandstone',(.55,.16,.07)); pale=mat('pale',(.75,.55,.38)); iron=mat('iron',(.27,.15,.08),.5,.3); glass=mat('glass',(.35,.55,.75),.18,.75); steel=mat('steel',(.75,.8,.86),.25,.8)
# Qutub Minar 72.5 m, five tapering fluted storeys with balconies
prof=[];zs=[0,29,44,56.5,64.5,71]; R=lambda z:7.2-(7.2-1.4)*z/72.5
for i in range(5): prof+=[(R(zs[i]),zs[i]),(R(zs[i+1]),zs[i+1]-1.6),(R(zs[i+1])+1.3,zs[i+1]-.8),(R(zs[i+1])+1.3,zs[i+1])]
prof+=[(1.2,71),(.9,72.5)]
Q=lathe('qutub',prof,40,red,.05,(-95*U,0,0))
# Eiffel 330 m: four curved legs + platforms + spire
E=empty('eiffel',(150*U,60*U,0)); N=14
hw=lambda z:62*math.exp(-z/78)+3.2*(1-z/330)
for sx in(-1,1):
    for sy in(-1,1):
        for i in range(N):
            z0=276*i/N; z1=276*(i+1)/N; w0=max(3,24*math.exp(-z0/95)); w1=max(3,24*math.exp(-z1/95))
            v=[]; 
            for z,w in((z0,w0),(z1,w1)):
                c=max(w/2,hw(z)-w/2)
                for dx,dy in((-1,-1),(1,-1),(1,1),(-1,1)): v.append(((sx*c+dx*w/2)*U,(sy*c+dy*w/2)*U,z*U))
            me=bpy.data.meshes.new('leg'); me.from_pydata(v,[],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)]); me.materials.append(iron); o=bpy.data.objects.new('leg',me); sc.collection.objects.link(o); o.parent=E
for z,w in((57,78),(115,42),(276,14)): box('plat',0,0,z-3,z+3,w,w,iron,0,E)
box('spire',0,0,276,330,5,5,iron,0,E,(.8,.8))
# Burj Khalifa 828 m: three stepped wings + core + spire
B=empty('burj',(480*U,150*U,0))
for w in range(3):
    a=w*2*math.pi/3+.5
    for i in range(9):
        r=62-i*6.2; h=130+ (i*3+w)*17.5; box('wing',math.cos(a)*r*.5,math.sin(a)*r*.5,0,h,r,24-i*1.2,glass,a,B)
lathe('core',[(17,0),(17,560),(12,590),(11,640),(7,650),(6,700),(3,712),(2,790),(.5,828)],12,steel).parent=B
# Mountains
def mountain(name,H,Rm,loc,cols,seed,power,rough,snow,n=200,cald=0):
    v=[];f=[]
    for j in range(n+1):
        for i in range(n+1):
            x=(i/n*2-1);y=(j/n*2-1);r=math.sqrt(x*x+y*y); base=max(0,1-r)**power
            p=Vector((x*2.6+seed,y*2.6,seed)); rg=noise.ridged_multi_fractal(p,1.0,2.1,6,1.0,2.0)/2.2
            h=base*(1-rough)+rough*base*rg*1.4
            if cald: h=min(h,.985-.05*max(0,1-r/cald))if r<cald*1.6 else h
            v.append([x*Rm,y*Rm,h])
    mx=max(q[2] for q in v)
    for q in v: q[2]=q[2]/mx*H
    v=[(a*U,b*U,c*U-.02*H*U*(1 if c<=0 else 0)) for a,b,c in v]
    for j in range(n):
        for i in range(n): k=j*(n+1)+i; f.append((k,k+1,k+n+2,k+n+1))
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.shade_smooth(); o=bpy.data.objects.new(name,me); o.location=loc; sc.collection.objects.link(o)
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.9
    g=nt.nodes.new('ShaderNodeNewGeometry'); s=nt.nodes.new('ShaderNodeSeparateXYZ'); ns=nt.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=30/(H*U); ns.inputs['Detail'].default_value=6
    ad=nt.nodes.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=1/(H*U); dv=nt.nodes.new('ShaderNodeMath'); dv.operation='MULTIPLY_ADD'; dv.inputs[1].default_value=.25; dv.inputs[2].default_value=-.125
    r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(*cols[0],1); r.color_ramp.elements[1].color=(*cols[1],1); r.color_ramp.elements[0].position=snow-.06; r.color_ramp.elements[1].position=snow+.06
    tc=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'],s.inputs[0]); nt.links.new(tc.outputs['Object'],ns.inputs['Vector']); nt.links.new(ns.outputs[0],dv.inputs[0]); nt.links.new(s.outputs['Z'],ad.inputs[0]); nt.links.new(dv.outputs[0],ad.inputs[2]); nt.links.new(ad.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],b.inputs['Base Color'])
    me.materials.append(m); return o
EV=mountain('everest',8849,7200,(2600*U,9000*U,0),((.16,.15,.17),(.9,.93,1)),3.1,1.15,.55,.5)
OL=mountain('olympus',21900,26000,(9000*U,42000*U,0),((.36,.12,.05),(.62,.27,.13)),7.7,.8,.22,.6,240,.09)

sc.render.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.samples=24; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=3
sc.render.film_transparent=True; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(.5,.62,.85,1); bg.inputs[1].default_value=.9
sd=bpy.data.lights.new('sun','SUN'); sd.energy=3.8; sd.angle=.02; sd.color=(1,.93,.82); so=bpy.data.objects.new('sun',sd); so.rotation_euler=(math.radians(52),math.radians(6),math.radians(-48)); sc.collection.objects.link(so)
bpy.ops.mesh.primitive_plane_add(size=1,location=(0,0,0)); g=bpy.context.object; g.scale=(8000,8000,1); g.is_shadow_catcher=True
cd=bpy.data.cameras.new('cam'); cd.type='ORTHO'; cd.clip_end=100000; cam=bpy.data.objects.new('cam',cd); sc.collection.objects.link(cam); sc.camera=cam; cam.rotation_euler=(math.radians(86),0,0)
groups={'qutub':[Q],'eiffel':list(E.children),'burj':list(B.children),'everest':[EV],'olympus':[OL]}
base={'qutub':(-95,0),'eiffel':(150,60),'burj':(480,150),'everest':(2600,9000),'olympus':(9000,24000)}
OL.location=(9000*U,24000*U,0)
#      left, right, up, down extents in metres about the base point; pixels per metre; shadow?
spec={'qutub':(12,110,80,8,16,1),'qutub_ns':(12,12,80,8,16,0),'eiffel':(80,470,345,30,4.0,1),'burj':(90,1100,850,45,1.6,1),'burj_ns':(90,90,850,45,1.6,0),'everest':(7600,8600,9300,700,.15,1),'olympus':(27000,30000,23000,2600,.06,1)}
meta={}
for k,(l,r,u,d,ppm,sh) in spec.items():
    kk=k.replace('_ns',''); 
    for n,obs in groups.items():
        for o in obs: o.hide_render=(n!=kk)
    g.hide_render=not sh
    W_,H_=l+r,u+d; sc.render.resolution_x=int(W_*ppm); sc.render.resolution_y=int(H_*ppm); cd.sensor_fit='HORIZONTAL'; cd.ortho_scale=W_*U
    x,y=base[kk]; t=math.radians(4); cy=(u-d)/2
    # camera sits far back along its view axis, aimed at the sprite centre
    D=200000; cam.location=((x+(r-l)/2)*U,(y-D*math.cos(t)+cy*math.sin(t))*U,(D*math.sin(t)+cy*math.cos(t))*U)
    sc.render.filepath=f'{HERE}/sprites/{k}.png'; bpy.ops.render.render(write_still=True); meta[k]=dict(l=l,r=r,u=u,d=d,x=x,yoff=y*math.sin(t))
json.dump(meta,open(HERE+'/sprites/meta.json','w'))
