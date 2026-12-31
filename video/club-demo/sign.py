# A neon sign with the venue's name lighting up on a brick wall. 7.5 s at 30 fps, frame 0 = the drop.
# blender -b --factory-startup --python sign.py -- <folder> "YOUR|CLUB" "HINJEWADI" still <t>... | frames <samples> <percent> <first> <last> [seconds]
# Needs neon.ttf in the folder: Quicksand Light with overlapping outlines merged, so the tubes stay clean (SIL OFL, see neon-OFL.txt).
import bpy, math, random, sys, os, time
from mathutils import Vector
OUT,NAME,PLACE,MODE,*ARGS=sys.argv[sys.argv.index('--')+1:]
FPS=30; NF=225; sc=bpy.context.scene; random.seed(7)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
link=sc.collection.objects.link
def mat(name): m=bpy.data.materials.new(name); m.use_nodes=True; return m,m.node_tree.nodes,m.node_tree.links
def simple(name,c,r,metal=0): m,n,l=mat(name); b=n['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=metal; return m
def quad(name,pts,m): me=bpy.data.meshes.new(name); me.from_pydata(pts,[],[(0,1,2,3)]); me.uv_layers.new(); me.materials.append(m); o=bpy.data.objects.new(name,me); link(o); return o
# painted brick
m,n,l=mat('brick'); b=n['Principled BSDF']; tc=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(math.pi/2,0,0); br=n.new('ShaderNodeTexBrick'); no=n.new('ShaderNodeTexNoise'); no2=n.new('ShaderNodeTexNoise'); mx=n.new('ShaderNodeMath'); ad=n.new('ShaderNodeMath'); bu=n.new('ShaderNodeBump'); bu2=n.new('ShaderNodeBump'); cr=n.new('ShaderNodeValToRGB'); rr=n.new('ShaderNodeMapRange'); wv=n.new('ShaderNodeVectorMath'); ws=n.new('ShaderNodeVectorMath')
br.inputs['Color1'].default_value=(.105,.082,.092,1); br.inputs['Color2'].default_value=(.048,.038,.048,1); br.inputs['Mortar'].default_value=(.020,.017,.021,1); br.inputs['Scale'].default_value=1; br.inputs['Mortar Size'].default_value=.011; br.inputs['Mortar Smooth'].default_value=.35; br.inputs['Brick Width'].default_value=.43; br.inputs['Row Height'].default_value=.145
no.inputs['Scale'].default_value=26; no.inputs['Detail'].default_value=8; no2.inputs['Scale'].default_value=1.7; no2.inputs['Detail'].default_value=5; ws.operation='SCALE'; ws.inputs['Scale'].default_value=.012
l.new(tc.outputs['Object'],mp.inputs[0]); l.new(no.outputs['Color'],ws.inputs[0]); l.new(mp.outputs[0],wv.inputs[0]); l.new(ws.outputs[0],wv.inputs[1]); l.new(wv.outputs[0],br.inputs['Vector']); l.new(tc.outputs['Object'],no.inputs['Vector']); l.new(tc.outputs['Object'],no2.inputs['Vector'])
mi=n.new('ShaderNodeMix'); mi.data_type='RGBA'; mi.blend_type='MULTIPLY'; mi.inputs['Factor'].default_value=.75; cr.color_ramp.elements[0].position=.34; cr.color_ramp.elements[0].color=(.35,.35,.35,1); cr.color_ramp.elements[1].position=.66
l.new(no2.outputs['Fac'],cr.inputs[0]); l.new(br.outputs['Color'],mi.inputs[6]); l.new(cr.outputs[0],mi.inputs[7]); l.new(mi.outputs[2],b.inputs['Base Color'])
bu.inputs['Strength'].default_value=1; bu.inputs['Distance'].default_value=.022; bu.invert=True; bu2.inputs['Strength'].default_value=.55; bu2.inputs['Distance'].default_value=.008; l.new(br.outputs['Fac'],bu.inputs['Height']); l.new(no.outputs['Fac'],bu2.inputs['Height']); l.new(bu.outputs[0],bu2.inputs['Normal']); l.new(bu2.outputs[0],b.inputs['Normal'])
rr.inputs[1].default_value=.35; rr.inputs[2].default_value=.7; rr.inputs[3].default_value=.32; rr.inputs[4].default_value=.62; l.new(no.outputs['Fac'],rr.inputs[0]); l.new(rr.outputs[0],b.inputs['Roughness'])
quad('wall',[(-9,0,0),(9,0,0),(9,0,12),(-9,0,12)],m)
# wet floor: puddles are smooth, the rest is rough
m,n,l=mat('wet'); b=n['Principled BSDF']; b.inputs['Base Color'].default_value=(.012,.012,.015,1); tc=n.new('ShaderNodeTexCoord'); a=n.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value=.75; a.inputs['Detail'].default_value=4; g=n.new('ShaderNodeTexNoise'); g.inputs['Scale'].default_value=60; g.inputs['Detail'].default_value=6; r=n.new('ShaderNodeMapRange'); r.inputs[1].default_value=.42; r.inputs[2].default_value=.60; r.inputs[3].default_value=.03; r.inputs[4].default_value=.34; k=n.new('ShaderNodeMapRange'); k.inputs[1].default_value=.44; k.inputs[2].default_value=.62; k.inputs[3].default_value=.0; k.inputs[4].default_value=.30; bu=n.new('ShaderNodeBump'); bu.inputs['Distance'].default_value=.01
l.new(tc.outputs['Object'],a.inputs[0]); l.new(tc.outputs['Object'],g.inputs[0]); l.new(a.outputs['Fac'],r.inputs[0]); l.new(a.outputs['Fac'],k.inputs[0]); l.new(r.outputs[0],b.inputs['Roughness']); l.new(k.outputs[0],bu.inputs['Strength']); l.new(g.outputs['Fac'],bu.inputs['Height']); l.new(bu.outputs[0],b.inputs['Normal'])
FLOOR=quad('floor',[(-9,-14,0),(9,-14,0),(9,0,0),(-9,0,0)],m)
metal=simple('metal',(.02,.02,.022),.35,.8)
# neon: a round glass tube that glows; off it is grey glass
def neon(name,c,s):
    m,n,l=mat(name); b=n['Principled BSDF']; b.inputs['Base Color'].default_value=(.32,.32,.34,1); b.inputs['Roughness'].default_value=.12; b.inputs['Emission Color'].default_value=(*c,1); lp=n.new('ShaderNodeLightPath'); mr=n.new('ShaderNodeMapRange'); mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mr.inputs[3].default_value=1; mr.inputs[4].default_value=.30; l.new(lp.outputs['Is Camera Ray'],mr.inputs[0]); l.new(mr.outputs[0],mu.inputs[0]); l.new(mu.outputs[0],b.inputs['Emission Strength']); mu.inputs[1].default_value=0; return m,mu.inputs[1],s
STEM=.042 # stroke of the letters, as a share of the type size
FONT=bpy.data.fonts.load(os.path.join(OUT,'neon.ttf'))
def word(s,h,w,m,y=-.13):
    cu=bpy.data.curves.new(s,'FONT'); cu.body=s; cu.font=FONT; cu.size=1; cu.align_x='CENTER'; cu.space_character=1.06; o=bpy.data.objects.new(s,cu); link(o); bpy.context.view_layer.update()
    k=min(h/.70,w/o.dimensions.x); r=k*STEM*.14; cu.size=k; cu.offset=-r; cu.bevel_depth=r; cu.bevel_resolution=4; cu.extrude=.001; cu.materials.append(m); o.rotation_euler=(math.pi/2,0,0); o.location=(0,y,z); bpy.context.view_layer.update(); return o,k*.70
def tube(pts,r,m,name='tube'):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=4; s=cu.splines.new('POLY'); s.points.add(len(pts)-1)
    for p,q in zip(s.points,pts): p.co=(*q,1)
    s.use_smooth=True; cu.use_fill_caps=True; cu.materials.append(m); o=bpy.data.objects.new(name,cu); link(o); return o
LINES=NAME.split('|'); PINK=[]; z=5.05 if len(LINES)>1 else 4.45
W=2.75
for i,s in enumerate(LINES):                                          # a line that starts with ^ is small and gold: "^NEW YEAR AT|SCARLET"
    sm=s[0]=='^'; m=neon('gold%d'%i,(1,.36,.03),18) if sm else neon('pink%d'%i,(1,.045,.30),26); o,h=word(s.lstrip('^'),.30 if sm else 1.12,2.35 if sm else W,m[0]); o.location.z=z-h; z-=h+.30; PINK.append(m)
bot=z+.30; CY=neon('cyan',(.03,.62,1),20); o,h=word(PLACE,.36,2.35,CY[0]); o.location.z=bot-.30-h; bot=o.location.z
FR=neon('frame',(.03,.62,1),16); top=5.05 if len(LINES)>1 else 4.45; x0,x1,z0,z1,R=-1.78,1.78,bot-.36,top+.36,.42
FLOOR.location.z=z0-.78
def arc(cx,cz,a0,a1): return [(cx+R*math.cos(a0+(a1-a0)*i/10),-.10,cz+R*math.sin(a0+(a1-a0)*i/10)) for i in range(11)]
P=math.pi; tube([(-.35,-.10,z1)]+arc(x0+R,z1-R,P/2,P)+arc(x0+R,z0+R,P,1.5*P)+[(.35,-.10,z0)],.024,FR[0]); tube([(.35,-.10,z1)]+arc(x1-R,z1-R,P/2,0)+arc(x1-R,z0+R,0,-P/2)+[(.75,-.10,z0)],.024,FR[0])
for x,zz in((x0,(z0+z1)/2+.5),(x0,(z0+z1)/2-.7),(x1,(z0+z1)/2+.5),(x1,(z0+z1)/2-.7),(-.8,z1),(.8,z1),(-.8,z0),(1.1,z0)): tube([(x,0,zz),(x,-.12,zz)],.018,metal)
for x in(-.35,.35): tube([(x,-.10,z1),(x,-.05,z1+.03),(x*.5,-.03,z1+.5),(x*.2,-.03,7),(0,-.03,12)],.012,metal)
# light: faint cool street fill so the wall reads before the sign is on
d=bpy.data.lights.new('fill','AREA'); d.energy=60; d.size=5; d.color=(.35,.45,1); o=bpy.data.objects.new('fill',d); o.location=(-4.5,-5,7.5); o.rotation_euler=(Vector((0,0,3.2))-o.location).to_track_quat('-Z','Y').to_euler(); link(o)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.02,.025,.06,1); w.node_tree.nodes['Background'].inputs[1].default_value=.12
cd=bpy.data.cameras.new('cam'); cd.sensor_fit='VERTICAL'; cd.angle=math.radians(50); cam=bpy.data.objects.new('cam',cd); link(cam); sc.camera=cam
# lighting up: a strike, two stutters, then steady with a very slight mains shimmer
def lit(f,late=0):
    f-=late
    if f<0: return 0
    k={0:1.5,1:1.2,2:.15,3:.05,4:1.1,5:.95,6:.25,7:1.15,8:1.05}.get(int(f),1.0)
    return k*(1+.03*math.sin(f*2.1)*math.sin(f*.37))
def place(f):
    u=f/(NF-1); e=1-(1-min(1,f/45))**3
    P=Vector((.6-.8*u,-10.3+.9*e+.6*u,z0-.2+.12*u)); T=Vector((0,0,z0+1.05)); cam.location=P; cam.rotation_euler=(T-P).to_track_quat('-Z','Y').to_euler()
    for i,(m,s,k) in enumerate(PINK): s.default_value=k*lit(f,i*2)
    CY[1].default_value=CY[2]*lit(f,15); FR[1].default_value=FR[2]*lit(f,7)
sc.render.engine='CYCLES'; c=sc.cycles; c.use_denoising=True; c.max_bounces=6; c.sample_clamp_indirect=6; sc.render.use_persistent_data=True; sc.render.fps=FPS
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.render.resolution_x,sc.render.resolution_y=1080,1920; sc.render.image_settings.file_format='PNG'
if MODE=='still':
    c.device='CPU'; c.samples=12; sc.render.resolution_percentage=40
    for t in map(float,ARGS): place(round(t*FPS)); sc.render.filepath=f'{OUT}/sign_{t:05.2f}.png'; bpy.ops.render.render(write_still=True)
else:
    sm,pc,a,b=map(int,ARGS[:4]); lim=float(ARGS[4]) if len(ARGS)>4 else 1e9; c.samples=sm; sc.render.resolution_percentage=pc; p=bpy.context.preferences.addons['cycles'].preferences
    for kind in('OPTIX','CUDA'):
        try:
            p.compute_device_type=kind; p.get_devices(); g=[d for d in p.devices if d.type==kind]
            if g:
                for d in p.devices: d.use=d.type==kind
                c.device='GPU'; c.denoiser='OPTIX' if kind=='OPTIX' else 'OPENIMAGEDENOISE'; print('rendering on',g[0].name,kind); break
        except TypeError: pass
    os.makedirs(f'{OUT}/sg',exist_ok=True); t0=time.time(); n=0; todo=[f for f in range(a,b+1) if not os.path.exists(f'{OUT}/sg/{f:04d}.png')]
    for f in todo:
        if time.time()-t0>lim: break
        place(f); sc.render.filepath=f'{OUT}/sg/{f:04d}.png'; bpy.ops.render.render(write_still=True); n+=1
    print(f'RENDERED {n} in {time.time()-t0:.0f}s, LEFT {len(todo)-n}')
