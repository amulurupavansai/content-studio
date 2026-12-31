# blender -b --factory-startup --python look.py -- out.png      a test picture of the cast: our own blocky figures with a rank above each head
import bpy, sys, math
OUT=sys.argv[sys.argv.index('--')+1]; D=bpy.data
for o in list(D.objects): D.objects.remove(o)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=48; sc.render.resolution_x=1080; sc.render.resolution_y=1920
def mat(name,col,rough=.45,glow=0):
    m=D.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough
    if glow: b.inputs['Emission Color'].default_value=(*col,1); b.inputs['Emission Strength'].default_value=glow
    return m
def box(loc,size,m,r=.12,parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.scale=size; bpy.ops.object.transform_apply(scale=True)
    b=o.modifiers.new('b','BEVEL'); b.width=r*min(size); b.segments=6; bpy.ops.object.shade_smooth(); o.data.materials.append(m); o.parent=parent; return o
def ball(loc,s,m,parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,location=loc); o=bpy.context.object; o.scale=s; bpy.ops.object.shade_smooth(); o.data.materials.append(m); o.parent=parent; return o
WHITE=mat('w',(.95,.95,.95),.3); INK=mat('ink',(.01,.01,.015),.2)
def figure(x,y,skin,shirt,legs,rank,glow,h=1.0,hood=None,turn=0):
    bpy.ops.object.empty_add(location=(x,y,0)); e=bpy.context.object; e.scale=(h,h,h); e.rotation_euler[2]=turn
    S,T,L=mat('s',skin),mat('t',shirt),mat('l',legs)
    box((-.17,0,.26),(.26,.30,.52),L,.25,e); box((.17,0,.26),(.26,.30,.52),L,.25,e)                 # legs
    box((0,0,.86),(.70,.40,.72),T,.22,e)                                                           # body, wider at nothing: a soft brick
    box((-.47,0,.88),(.20,.24,.62),T,.35,e); box((.47,0,.88),(.20,.24,.62),T,.35,e)                # arms
    ball((-.47,0,.52),(.12,.13,.12),S,e); ball((.47,0,.52),(.12,.13,.12),S,e)                      # hands
    box((0,0,1.60),(.82,.70,.66),S,.38,e)                                                          # head: wide and soft
    for sx in(-1,1): ball((.19*sx,-.345,1.63),(.075,.03,.13),WHITE,e); ball((.19*sx,-.365,1.61),(.045,.02,.08),INK,e)   # tall eyes, no mouth
    if hood: box((0,.03,1.66),(.92,.80,.74),mat('h',hood,.8),.38,e)
    bpy.ops.object.text_add(location=(0,0,2.28)); t=bpy.context.object; t.data.body=rank; t.data.align_x='CENTER'; t.data.size=.42; t.data.extrude=.03; t.rotation_euler[0]=math.pi/2; t.data.materials.append(mat('r',glow,.3,9)); t.parent=e
    return e
figure(0,-.6,(1,.80,.55),(.10,.32,.85),(.12,.13,.18),'0',(1,.25,.2))                              # Kip
figure(1.25,.3,(.98,.72,.60),(.80,.10,.35),(.95,.95,.97),'91',(1,.78,.15),1.03,turn=-.35)         # Vessa
figure(-1.3,.5,(.75,.58,.45),(.25,.22,.30),(.18,.16,.2),'?',(.5,.9,1),.95,hood=(.22,.18,.28),turn=.4)   # Tamsin
for i,(x,y,r) in enumerate([(-2.6,3,'43'),(-.8,3.6,'67'),(1.0,3.3,'58'),(2.7,2.8,'36')]): figure(x,y,(.9,.75,.6),(.3+.15*i,.55,.45),(.2,.2,.25),r,(.4,1,.6),.92)
bpy.ops.mesh.primitive_plane_add(size=60); bpy.context.object.data.materials.append(mat('g',(.16,.17,.24),.8))
w=D.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.05,.06,.14,1); w.node_tree.nodes['Background'].inputs[1].default_value=.6
for loc,en,col in(((-3,-5,6),900,(1,.92,.8)),((4,3,4),500,(.6,.7,1)),((0,-6,1.5),250,(1,1,1))):
    l=D.lights.new('a','AREA'); l.energy=en; l.size=4; l.color=col; o=D.objects.new('a',l); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=((-o.location).to_track_quat('-Z','Y')).to_euler()
c=D.cameras.new('c'); c.lens=40; co=D.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co; co.location=(0,-8.2,1.7); co.rotation_euler=(math.radians(88),0,0)
sc.render.filepath=OUT; bpy.ops.render.render(write_still=True)
