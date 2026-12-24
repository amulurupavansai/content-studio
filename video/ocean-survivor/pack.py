# blender -b --factory-startup --python pack.py -- <folder> <first> <last> <out.mp4>
# Joins the numbered frames in <folder>/fr/ into one high-quality video, so they are quick to move between machines.
import bpy,sys
D,a,b,out=sys.argv[sys.argv.index('--')+1:]; a,b=int(a),int(b); sc=bpy.context.scene; R=sc.render
sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'; R.resolution_x,R.resolution_y,R.resolution_percentage,R.fps=1080,1920,100,30
im=bpy.data.images.load(f'{D}/fr/{a:04d}.png'); R.resolution_x,R.resolution_y=im.size
ed=sc.sequence_editor_create(); st=ed.strips.new_image('fr',f'{D}/fr/{a:04d}.png',1,1)
for f in range(a+1,b+1): st.elements.append(f'{f:04d}.png')
sc.frame_start,sc.frame_end=1,b-a+1; st.frame_final_duration=b-a+1; R.use_sequencer=True
R.image_settings.media_type='VIDEO'; R.image_settings.file_format='FFMPEG'; f=R.ffmpeg; f.format='MPEG4'; f.codec='H264'; f.constant_rate_factor='PERC_LOSSLESS'; f.ffmpeg_preset='GOOD'; f.gopsize=15; f.audio_codec='NONE'
R.filepath=f'{D}/{out}'; R.use_file_extension=False; bpy.ops.render.render(animation=True); print('PACKED',b-a+1)
