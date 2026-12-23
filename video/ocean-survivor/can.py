# Cloth simulation of a thin sealed can crushed from outside. Writes vertex positions per frame to <out>.npz (1 unit = 10 cm).
# blender -b --factory-startup --python can.py -- <out> <pressure> <bending> <tension> <frames> <segments around> <segments up> <dent seed> <air damping>
# used in the video: can 18 150 800 30 40 36 .4 8
import bpy, math, sys, numpy as np, random
from mathutils import Vector, noise
A=sys.argv[sys.argv.index('--')+1:]; OUT=A[0]; PRES=float(A[1]); BEND=float(A[2]); TENS=float(A[3]); FR=int(A[4]); NR=int(A[5]); NM=int(A[6]); SEED=float(A[7]); AIR=float(A[8])
sc=bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
S=3.0; R=.33*S; H=1.22*S; n=NR; m=NM
prof=[]                                   # (radius, z) from bottom rim to top rim, real can silhouette
for i in range(m+1):
    z=i/m; r=1.0
    if z<.07: r=.80+.20*math.sin(z/.07*math.pi/2)
    if z>.90: r=1-.20*(1-math.cos((z-.90)/.10*math.pi/2))
    prof.append((r*R,(z-.5)*H))
v=[];f=[]
for r,z in prof:
    for j in range(n): t=2*math.pi*j/n; d=1-.035*max(0,1-((math.atan2(math.sin(t-SEED),math.cos(t-SEED))/.75)**2+((z/H-.08)/.20)**2))-.02*max(0,1-((math.atan2(math.sin(t-SEED-2.3),math.cos(t-SEED-2.3))/.6)**2+((z/H+.18)/.16)**2))+.004*noise.noise(Vector((math.cos(t)*1.5+SEED,math.sin(t)*1.5,z))); v.append((r*math.cos(t)*d,r*math.sin(t)*d,z))
for i in range(m):
    for j in range(n): f.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
def cap(k,zoff,flip):
    base=k*n; rings=[(.93,-.10*zoff),(.80,-.16*zoff),(.55,-.13*zoff),(.28,-.11*zoff)]; prev=base; r0=prof[k][0]; z0=prof[k][1]
    for q,dz in rings:
        s=len(v)
        for j in range(n): t=2*math.pi*j/n; v.append((r0*q*math.cos(t),r0*q*math.sin(t),z0+dz*S*.35))
        for j in range(n):
            a=(prev+j,prev+(j+1)%n,s+(j+1)%n,s+j); f.append(a if not flip else a[::-1])
        prev=s
    c=len(v); v.append((0,0,z0+rings[-1][1]*S*.35))
    for j in range(n): a=(prev+j,prev+(j+1)%n,c); f.append(a if not flip else a[::-1])
cap(m,1,False); cap(0,-1,True)
me=bpy.data.meshes.new('can'); me.from_pydata(v,[],f); me.update(); me.shade_smooth()
o=bpy.data.objects.new('can',me); sc.collection.objects.link(o)
g=o.vertex_groups.new(name='pin')           # rims are stiff in a real can: hold them loosely
for i,p in enumerate(v):
    z=abs(p[2])/(H/2); g.add([i],1.0 if z>.86 else 0.0,'REPLACE')
c=o.modifiers.new('c','CLOTH'); s=c.settings
s.quality=12; s.mass=.4; s.air_damping=AIR; s.tension_stiffness=TENS; s.compression_stiffness=TENS; s.shear_stiffness=TENS*.6; s.bending_stiffness=BEND; s.bending_model='ANGULAR'
s.tension_damping=8; s.compression_damping=8; s.shear_damping=8; s.bending_damping=1
s.use_pressure=True; s.uniform_pressure_force=0; s.effector_weights.gravity=0
c.collision_settings.use_self_collision=True; c.collision_settings.self_distance_min=.012; c.collision_settings.collision_quality=4
s.vertex_group_bending='pin'; s.bending_stiffness_max=BEND*60; s.vertex_group_structural_stiffness='pin'; s.tension_stiffness_max=TENS*6; s.compression_stiffness_max=TENS*6; s.vertex_group_shear_stiffness='pin'; s.shear_stiffness_max=TENS*5
sc.frame_start=1; sc.frame_end=FR; c.point_cache.frame_start=1; c.point_cache.frame_end=FR
s.uniform_pressure_force=0; s.keyframe_insert('uniform_pressure_force',frame=1); s.uniform_pressure_force=-PRES; s.keyframe_insert('uniform_pressure_force',frame=8)
P=[]
for fr in range(1,FR+1):
    sc.frame_set(fr); e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); a=np.empty(len(v)*3,np.float32); e.data.vertices.foreach_get('co',a); P.append(a.reshape(-1,3))
P=np.array(P); np.savez_compressed(OUT+'.npz',v=P/S,f=np.array([x if len(x)==4 else (*x,x[-1]) for x in f]))
d=np.linalg.norm(P-P[0],axis=2).max(1); print('max move per frame',np.round(d,2)); print('nan',np.isnan(P).any())
