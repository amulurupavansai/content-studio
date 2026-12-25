# blender -b --factory-startup --python melt.py -- <folder> <choc|duck|tin|lead> [resolution: use 90 choc, 80 duck, 84 tin and lead]     writes <folder>/melt_<name>.npz
# Each object is turned into a thick liquid and slumps on its dish (Mantaflow with viscosity). One mesh per frame, stored small.
# 1 unit = 10 cm. The object's origin is the middle of the dish; the camera looks along +y.
import bpy, bmesh, math, sys, os, time, shutil, numpy as np
from mathutils import Vector
OUT,NAME,*ARGS=sys.argv[sys.argv.index('--')+1:]; RES=int(ARGS[0]) if ARGS else 90; TAU=2*math.pi
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc=bpy.context.scene; sc.render.fps=30; link=sc.collection.objects.link
# n simulated frames, every keep-th one is saved. Runnier settings throw bits into the air, so it is thick, runs for long and is played fast
SPEC=dict(choc=dict(n=300,visc=.30,keep=3),duck=dict(n=330,visc=.34,keep=3),tin=dict(n=300,visc=.30,keep=4),lead=dict(n=300,visc=.24,keep=4))[NAME]; LESS=dict(lead=.76).get(NAME,1)      # LESS: simulated smaller, shown full size at first and shrunk while it slumps, so that the pool fits its dish
def lathe(prof,n=48):
    v=[(r*math.cos(TAU*j/n),r*math.sin(TAU*j/n),z) for r,z in prof for j in range(n)]
    return v,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(prof)-1) for j in range(n)]
def add(name,v,f):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,p)) for p in v],[],[tuple(q) for q in f]); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); link(o); return o
def ball(c,r): bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=24,location=c); o=bpy.context.object; o.scale=r if isinstance(r,tuple) else (r,r,r); return o
def box(c,s): bpy.ops.mesh.primitive_cube_add(size=1,location=c); o=bpy.context.object; o.scale=s; return o
def cyl(a,b,r,r2=None):
    a,b=Vector(a),Vector(b); d=b-a; bpy.ops.mesh.primitive_cone_add(vertices=28,radius1=r,radius2=r if r2 is None else r2,depth=d.length,location=(a+b)/2); o=bpy.context.object; o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y'); return o
def union(parts,vox,smooth=0):
    bpy.ops.object.select_all(action='DESELECT'); [p.select_set(True) for p in parts]; bpy.context.view_layer.objects.active=parts[0]; bpy.ops.object.join(); o=bpy.context.object; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=vox
    if smooth: k=o.modifiers.new('s','SMOOTH'); k.factor=.5; k.iterations=smooth
    bpy.ops.object.convert(target='MESH'); o.name=NAME; return o
def shape():
    if NAME=='choc':                                         # a bar standing on its end: 3 x 4 raised squares
        p=[box((0,0,.70),(.98,.13,1.30))]
        for i in range(3):
            for j in range(4): x,z=-.316+.316*i,.215+.323*j; v=[(x+a*w,y,z+b*w2) for y,w,w2 in((-.05,.145,.148),(-.125,.108,.111)) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]; p.append(add('sq',v,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]))
        return union(p,.014)
    if NAME=='duck':
        p=[ball((.04,0,.42),(.56,.42,.38)),ball((-.24,0,.98),.335),cyl((-.14,0,.60),(-.22,0,.86),.27,.23),ball((.52,0,.60),(.20,.24,.17)),cyl((.48,0,.58),(.74,0,.86),.17,.03),ball((.10,-.36,.48),(.30,.12,.19)),ball((.10,.36,.48),(.30,.12,.19))]
        o=union(p,.022,14); o.scale=(.88,)*3; bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); return o      # rubber ducks are small and light
    if NAME=='tin':                                          # a toy soldier at attention with his musket
        p=[cyl((0,0,.02),(0,0,.10),.34,.32),cyl((-.085,0,.08),(-.075,0,.62),.075,.085),cyl((.085,0,.08),(.075,0,.62),.075,.085),cyl((0,0,.56),(0,0,1.02),.175,.215),ball((0,0,1.02),(.225,.15,.09)),cyl((0,0,1.04),(0,0,1.16),.07),ball((0,0,1.23),(.115,.12,.135)),cyl((0,0,1.29),(0,0,1.60),.135,.150),cyl((0,-.06,1.30),(0,-.13,1.285),.13,.10),
           cyl((-.225,0,1.0),(-.27,-.02,.62),.065,.055),cyl((.225,0,1.0),(.285,-.05,.74),.065,.055),cyl((.285,-.05,.74),(.27,-.12,.62),.055,.05),cyl((.31,-.10,.40),(.31,-.02,1.62),.026,.020),box((.31,-.11,.42),(.055,.10,.26)),ball((0,0,1.63),(.05,.05,.09)),box((0,-.185,.86),(.05,.03,.30)),box((0,-.01,.60),(.38,.34,.05)),ball((-.05,-.10,.12),(.075,.12,.05)),ball((.09,-.10,.12),(.075,.12,.05))]
        return union(p,.012,2)
    k=[(0,.015),(.13,.02),(.27,.06),(.38,.15),(.435,.28),(.425,.42),(.36,.58),(.27,.75),(.185,.92),(.13,1.05),(.105,1.13),(.06,1.175),(0,1.18)]; q=np.array([(-k[1][0],k[1][1])]+k+[(-k[-2][0],k[-2][1])]); P=[]
    for i in range(1,len(q)-2):                              # a smooth curve through the points
        a,b,c,d=q[i-1:i+3]
        for u in np.arange(6)/6: P.append(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    v,f=lathe([(max(0,x),z) for x,z in P]+[k[-1]],96); return union([add('w',v,f)],.013,3)
o=shape(); me=o.data; zmax=max(v.co.z for v in me.vertices); print('shape',NAME,len(me.vertices),'verts, height',round(zmax,2),'non-manifold',sum(1 for e in bmesh.from_edit_mesh(me).edges if not e.is_manifold) if me.is_editmode else '')
v0=np.array([v.co[:] for v in me.vertices],'f4'); f0=[tuple(p.vertices) for p in me.polygons]
if LESS!=1:
    for p in o.data.vertices: p.co*=LESS
# the dish: a shallow steel plate; what does not stay on it runs over the edge
v,f=lathe([(0,-.05),(.60,-.05),(.64,-.03),(.66,.035),(.635,.04),(.61,.0),(0,0)],64); dish=add('dish',v,f)
for p in o.data.vertices: p.co.z+=.012
m=dish.modifiers.new('f','FLUID'); m.fluid_type='EFFECTOR'; m.effector_settings.effector_type='COLLISION'; m.effector_settings.surface_distance=.0
m=o.modifiers.new('f','FLUID'); m.fluid_type='FLOW'; m.flow_settings.flow_type='LIQUID'; m.flow_settings.flow_behavior='GEOMETRY'; m.flow_settings.surface_distance=0
lo,hi=-.62,zmax+.12; dom=box((0,0,(lo+hi)/2),(1.72,1.52,hi-lo)); bpy.context.view_layer.objects.active=dom; dom.select_set(True); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
m=dom.modifiers.new('f','FLUID'); m.fluid_type='DOMAIN'; d=m.domain_settings; d.domain_type='LIQUID'; d.resolution_max=RES; d.use_mesh=True; d.mesh_scale=2; d.mesh_concave_upper=3.5; d.mesh_concave_lower=.4; d.mesh_particle_radius=1.6; d.particle_radius=1.0
d.use_viscosity=True; d.viscosity_value=SPEC['visc']; d.time_scale=.55; d.use_collision_border_bottom=False; d.use_flip_particles=True; d.particle_number=2; d.particle_randomness=.05
cache=os.path.abspath(f'{OUT}/cache_{NAME}'); shutil.rmtree(cache,ignore_errors=True); d.cache_directory=cache; d.cache_type='ALL'; d.cache_frame_start=1; d.cache_frame_end=SPEC['n']; sc.frame_start=1; sc.frame_end=SPEC['n']
t0=time.time(); bpy.ops.object.select_all(action='DESELECT'); dom.select_set(True); bpy.context.view_layer.objects.active=dom
with bpy.context.temp_override(object=dom,active_object=dom): print(bpy.ops.fluid.bake_all())
print('baked in',round(time.time()-t0),'s'); V=[v0+np.array([0,0,.012],'f4')]; F=[f0]
for fr in range(1,SPEC['n']+1):
    sc.frame_set(fr)
    if fr%SPEC['keep']: continue
    e=dom.evaluated_get(bpy.context.evaluated_depsgraph_get()); q=e.to_mesh(); a=np.empty(len(q.vertices)*3,'f4'); q.vertices.foreach_get('co',a); a=a.reshape(-1,3)+np.array(dom.location,'f4'); lt=np.empty(len(q.polygons),'i4'); q.polygons.foreach_get('loop_total',lt); li=np.empty(len(q.loops),'i4'); q.loops.foreach_get('vertex_index',li); e.to_mesh_clear()
    a[:,2]-=.012; u=min(1,fr/(SPEC['n']*.6)); a*=1/LESS+(1-1/LESS)*u*u*(3-2*u); a[:,2]+=.012
    V.append(a); F.append((lt,li))
out={'n':len(V)}
for i,(a,b) in enumerate(zip(V,F)):
    lt,li=(np.array([len(x) for x in b],'i4'),np.array([k for x in b for k in x],'i4')) if isinstance(b,list) else b; out[f'v{i}']=np.round(a*8192).astype('i2') ; out[f't{i}']=lt.astype('u1'); out[f'l{i}']=li.astype('i4')
np.savez_compressed(f'{OUT}/melt_{NAME}.npz',**out); shutil.rmtree(cache,ignore_errors=True); print('SAVED',NAME,[len(a) for a in V[::12]],os.path.getsize(f'{OUT}/melt_{NAME}.npz')//1024,'KB')
