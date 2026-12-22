# blender -b --factory-startup --python scene.py -- <folder with timing.json> <textures folder> <mode> [...]
#   track                 write track.json (screen position of every body, per frame), no rendering
#   still <t> [<t> ...]   small CPU test frames
#   video <n> <of> [test] render part n of <of> as part<n>.mp4 on the graphics card (falls back to CPU); test = 6 small frames
import bpy, json, math, sys
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
HERE,TEX,MODE,*ARGS=sys.argv[sys.argv.index('--')+1:]
T=json.load(open(HERE+'/timing.json')); L={l['key']:l for l in T['lines']}; DUR=T['dur']; FPS=30; NF=round(DUR*FPS)
st=lambda k:L[k]['start']; en=lambda k:L[k]['end']
def at(key,frag): l=L[key]; return l['start']+(l['end']-l['start'])*l['text'].index(frag)/len(l['text'])
sc=bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc.render.fps=FPS; sc.frame_start=0; sc.frame_end=NF-1
K=1e-4                                            # 1 blender unit = 10,000 km
EARTH,MOON=12742,3474.8                           # mean diameters, km (NASA planetary fact sheets)
STACK=[('mercury',4879.4),('venus',12103.6),('mars',6779),('jupiter',139822),('saturn',116464),('uranus',50724),('neptune',49244)]
MEAN,APOGEE=384400,405000
ss=lambda x:(lambda v:v*v*v*(v*(6*v-15)+10))(min(1,max(0,x)))
lerp=lambda a,b,u:a+(b-a)*u

def tex_mat(name,file,rough=1.0):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree; b=n.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=.1
    i=n.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(f'{TEX}/{file}'); n.links.new(i.outputs[0],b.inputs['Base Color']); return m,n,b,i
def ball(name,d,mat,seg=96):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg//2,radius=d/2*K); o=bpy.context.object; o.name=name; bpy.ops.object.shade_smooth(); o.data.materials.append(mat); return o
def air(parent,d,col,power,strength):               # thin glowing rim, brighter towards the edge
    m=bpy.data.materials.new('air'); m.use_nodes=True; n=m.node_tree; n.nodes.clear()
    out=n.nodes.new('ShaderNodeOutputMaterial'); mix=n.nodes.new('ShaderNodeMixShader'); tr=n.nodes.new('ShaderNodeBsdfTransparent'); em=n.nodes.new('ShaderNodeEmission'); lw=n.nodes.new('ShaderNodeLayerWeight'); p=n.nodes.new('ShaderNodeMath')
    em.inputs[0].default_value=(*col,1); em.inputs[1].default_value=strength; p.operation='POWER'; p.inputs[1].default_value=power; lw.inputs[0].default_value=.5
    n.links.new(lw.outputs['Facing'],p.inputs[0]); n.links.new(p.outputs[0],mix.inputs[0]); n.links.new(tr.outputs[0],mix.inputs[1]); n.links.new(em.outputs[0],mix.inputs[2]); n.links.new(mix.outputs[0],out.inputs[0])
    o=ball('air',d,m); o.parent=parent; o.visible_shadow=False; return o
def earth(name):
    m,n,b,i=tex_mat(name,'2k_earth_daymap.jpg',.75); o=ball(name,EARTH,m)
    c=bpy.data.materials.new('clouds'); c.use_nodes=True; n=c.node_tree; b=n.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(1,1,1,1); b.inputs['Roughness'].default_value=1
    i=n.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(f'{TEX}/2k_earth_clouds.jpg'); n.links.new(i.outputs[0],b.inputs['Alpha'])
    cl=ball(name+'_clouds',EARTH*1.008,c); cl.parent=o; cl.visible_shadow=False; air(o,EARTH*1.03,(.25,.55,1),4,1.6); return o

B={'earth':earth('earth'),'moon':ball('moon',MOON,tex_mat('moon','2k_moon.jpg')[0]),'earth2':earth('earth2')}
files={'venus':'2k_venus_atmosphere.jpg'}
z=EARTH/2; Z={}
for name,d in STACK: Z[name]=z+d/2; z+=d; B[name]=ball(name,d,tex_mat(name,files.get(name,f'2k_{name}.jpg'))[0])
TOP=z                                             # top of Neptune, measured from the centre of Earth
print(f'planets {sum(d for _,d in STACK):,.0f} km | gap at mean distance {MEAN-(EARTH+MOON)/2:,.0f} | short by {TOP-(MEAN-MOON/2):,.0f} | spare at 405,000: {APOGEE-MOON/2-TOP:,.0f}')
# Saturn's rings, turned flat so they do not use up any of the gap
R0,R1=74500,140220; me=bpy.data.meshes.new('ring'); v=[];f=[];uv=[]; N=192
for j in range(N):
    a=2*math.pi*j/N
    for r in (R0,R1): v.append((r*K*math.cos(a),r*K*math.sin(a),0))
for j in range(N): a,b=2*j,2*((j+1)%N); f.append((a,a+1,b+1,b))
me.from_pydata(v,[],f); u=me.uv_layers.new()
for p in me.polygons:
    for li,c in zip(p.loop_indices,((0,.5),(1,.5),(1,.5),(0,.5))): u.data[li].uv=c
m,n,b,i=tex_mat('ring','ring.png'); n.links.new(i.outputs[1],b.inputs['Alpha']); b.inputs['Emission Strength'].default_value=.4; n.links.new(i.outputs[0],b.inputs['Emission Color'])
ring=bpy.data.objects.new('ring',me); me.materials.append(m); sc.collection.objects.link(ring); ring.parent=B['saturn']
air(B['uranus'],50724*1.012,(.5,.9,1),5,.5); air(B['neptune'],49244*1.012,(.25,.45,1),5,.7); air(B['venus'],12103.6*1.015,(1,.8,.45),5,.5)

# light and sky
def sun(e,rot,col,ang):
    d=bpy.data.lights.new('sun','SUN'); d.energy=e; d.angle=ang; d.color=col; o=bpy.data.objects.new('sun',d); o.rotation_euler=[math.radians(q) for q in rot]; sc.collection.objects.link(o)
sun(4.6,(84,0,-38),(1,.95,.88),.01); sun(.16,(80,0,50),(.55,.7,1),.3)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; n=w.node_tree; bg=n.nodes['Background']; tc=n.nodes.new('ShaderNodeTexCoord')
vo=n.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=170; r=n.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(1,1,1,1); r.color_ramp.elements[1].color=(0,0,0,1); r.color_ramp.elements[1].position=.075
br=n.nodes.new('ShaderNodeTexNoise'); br.inputs['Scale'].default_value=60; pw=n.nodes.new('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=4
nb=n.nodes.new('ShaderNodeTexNoise'); nb.inputs['Scale'].default_value=2.2; nb.inputs['Detail'].default_value=5; nr=n.nodes.new('ShaderNodeValToRGB'); nr.color_ramp.elements[0].position=.42; nr.color_ramp.elements[0].color=(.0012,.0018,.005,1); nr.color_ramp.elements[1].position=.8; nr.color_ramp.elements[1].color=(.016,.02,.055,1)
ml=n.nodes.new('ShaderNodeVectorMath'); ml.operation='SCALE'; ad=n.nodes.new('ShaderNodeVectorMath'); ad.operation='ADD'; gn=n.nodes.new('ShaderNodeMath'); gn.operation='MULTIPLY'; gn.inputs[1].default_value=9
for a in (vo,br,nb): n.links.new(tc.outputs['Generated'],a.inputs['Vector'])
n.links.new(vo.outputs['Distance'],r.inputs[0]); n.links.new(br.outputs[0],pw.inputs[0]); n.links.new(pw.outputs[0],gn.inputs[0]); n.links.new(r.outputs[0],ml.inputs[0]); n.links.new(gn.outputs[0],ml.inputs['Scale']); n.links.new(nb.outputs[0],nr.inputs[0]); n.links.new(nr.outputs[0],ad.inputs[0]); n.links.new(ml.outputs[0],ad.inputs[1]); n.links.new(ad.outputs[0],bg.inputs[0])

# camera: (time, height of view in km, height the view is centred on, sideways offset)
W=625000; CW=143000
hook_out=at('hook','between'); nep=at('rest','Neptune')
CAM=[(0,30000,2500,0),(hook_out-.1,27000,2500,0),(hook_out+1.5,W,CW,0),(en('hook'),W*.985,CW,0),(st('small')+.55,88000,9500,0),(en('small'),84000,10500,0),
     (st('jupiter')+.8,345000,82000,0),(en('jupiter'),335000,82000,0),(st('rest')+.9,W,CW,0),(nep+.2,W*.99,CW,0),(st('short')+.7,72000,371000,0),(en('short'),64000,373000,0),
     (st('why')+.9,W,CW,0),(en('why'),W*.985,CW,0),(at('orbit','it drifts')+.2,W,CW,0),(en('orbit'),W*1.055,CW+8000,0),(st('fit')+1.0,W*1.04,CW+8000,0),(at('fit','With room')+.5,66000,386000,0),(en('fit')+.2,60000,389000,0),
     (at('loop','Just once')+.2,W*1.05,CW+8000,0),(DUR-1.0,W*1.03,CW+8000,0),(DUR-.02,30000,2500,0)]
def cam(t):
    for (a,h0,z0,_),(b,h1,z1,_) in zip(CAM,CAM[1:]):
        if t<=b:
            u=ss((t-a)/(b-a)); h=math.exp(lerp(math.log(h0),math.log(h1),u))
            return h,(lerp(z0,z1,(h-h0)/(h1-h0)) if abs(h1/h0-1)>.3 else lerp(z0,z1,u))
    return CAM[-1][1:3]
cd=bpy.data.cameras.new('cam'); cd.sensor_fit='VERTICAL'; cd.angle=math.radians(20); cd.clip_end=10000; cd.clip_start=.01; co=bpy.data.objects.new('cam',cd); sc.collection.objects.link(co); sc.camera=co; EL=math.radians(7)

# arrivals: name -> (time, side it comes from, travel in km)
IN={'mercury':(st('small'),1,40000),'venus':(at('small','Venus'),-1,40000),'mars':(at('small','Mars'),1,40000),'jupiter':(st('jupiter')-.15,-1,260000),'saturn':(st('rest')-.1,1,420000),'uranus':(at('rest','Uranus')-.1,-1,330000),'neptune':(nep-.1,1,330000),'earth2':(at('fit','one more')-.15,-1,42000)}
OUT=DUR-1.05
def arrive(t,t0,d=.75):
    u=(t-t0)/d
    if u<=0: return 1.0
    if u>=1: return 0.0
    return math.exp(-6.5*u)*math.cos(7*u)*(1-u)
def place(t):
    h,cz=cam(t); D=h*K/2/math.tan(math.radians(10)); co.location=(0,-D*math.cos(EL),cz*K+D*math.sin(EL)); co.rotation_euler=(math.pi/2-EL,0,0)
    mv=ss((t-at('orbit','it drifts'))/(en('orbit')-at('orbit','it drifts')-.1))*(1-ss((t-OUT)/.8)); moon=lerp(MEAN,APOGEE,mv)
    B['earth'].location=(0,0,0); B['earth'].rotation_euler=(math.radians(12),math.radians(10),math.radians(-60+t/DUR*360)); front=ss((t-nep)/.6)*(1-ss((mv-.25)/.35)); B['moon'].location=(0,-1.35*front,moon*K);   # in front of Neptune while they overlap, so the clash is visible
    B['moon'].rotation_euler=(0,0,math.radians(-90))
    for i,(n,(t0,side,far)) in enumerate(IN.items()):
        zz=TOP+(APOGEE-MOON/2-TOP)/2 if n=='earth2' else Z[n]; o=B[n]; q=arrive(t,t0)
        shake=0
        if n=='neptune' and st('short')-.1<t<st('short')+.9: shake=1500*math.sin((t-st('short'))*55)*math.exp(-4*(t-st('short')+.1))
        gone=ss((t-OUT)/.55)*far*1.4*side
        o.location=((q*side*far+shake+gone)*K,0,zz*K); o.rotation_euler=(0,0 if n=='saturn' else math.radians(4),math.radians(40*i+t*14)); o.hide_render=q>=1 or gone>=far*1.39
        for c in o.children_recursive: c.hide_render=o.hide_render
    return h,cz,moon
def bake():                                       # real keyframes, so motion blur works
    objs=[co]+list(B.values()); allo=objs+[c for o in B.values() for c in o.children_recursive]
    for fr in range(NF):
        place(fr/FPS)
        for o in objs: o.keyframe_insert('location',frame=fr); o.keyframe_insert('rotation_euler',frame=fr)
        for o in allo: o.keyframe_insert('hide_render',frame=fr)

if MODE=='track':
    sc.render.resolution_x,sc.render.resolution_y=1080,1920; out=[]
    for fr in range(NF):
        h,cz,moon=place(fr/FPS); bpy.context.view_layer.update(); row={'h':h,'moon_km':moon}
        for n,o in B.items():
            p=world_to_camera_view(sc,co,o.matrix_world.translation); row[n]=[round(p.x*1080,1),round((1-p.y)*1920,1),int(not o.hide_render)]
        for n,km in (('ground',EARTH/2),('neptop',TOP),('moonface',moon-MOON/2)):
            p=world_to_camera_view(sc,co,Vector((0,0,km*K))); row[n]=[round(p.x*1080,1),round((1-p.y)*1920,1)]
        out.append(row)
    json.dump(out,open(HERE+'/track.json','w')); print('tracked',NF); sys.exit()

sc.render.engine='CYCLES'; c=sc.cycles; c.use_denoising=True; c.max_bounces=4; c.transparent_max_bounces=12; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.35
sc.render.use_persistent_data=True
if MODE=='still':
    c.device='CPU'; c.samples=10; sc.render.resolution_x,sc.render.resolution_y=360,640; sc.render.image_settings.file_format='PNG'
    for t in map(float,ARGS): place(t); sc.render.filepath=f'{HERE}/still_{t:05.2f}.png'; bpy.ops.render.render(write_still=True)
else:
    n,of=int(ARGS[0]),int(ARGS[1]); c.samples=48; sc.render.resolution_x,sc.render.resolution_y=1080,1920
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
