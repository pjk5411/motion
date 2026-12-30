# 그림 + 소리 -> mp4 (블렌더만으로)
import bpy,sys,os
a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
D,WAV,OUT=a[:3]; fs=sorted(f for f in os.listdir(D) if f.startswith('f_') and f.endswith('.png'))
need=int(a[3]) if len(a)>3 else 864; FP=int(a[4]) if len(a)>4 else 24
if len(fs)!=need: print('그림이 모자라요:',len(fs),'/',need); sys.exit(1)
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; r=s.render
im=bpy.data.images.load(os.path.join(D,fs[0])); r.resolution_x,r.resolution_y=im.size; r.resolution_percentage=100; r.fps=FP; s.frame_start=1; s.frame_end=need
s.view_settings.view_transform='Standard'; s.view_settings.look='None'
se=s.sequence_editor_create(); st=se.strips.new_image('v',os.path.join(D,fs[0]),1,1); [st.elements.append(f) for f in fs[1:]]
se.strips.new_sound('a',WAV,2,1)
if hasattr(r.image_settings,'media_type'): r.image_settings.media_type='VIDEO'
r.image_settings.file_format='FFMPEG'; f=r.ffmpeg; f.format='MPEG4'; f.codec='H264'; f.constant_rate_factor='NONE'; f.video_bitrate=11000; f.maxrate=14000; f.buffersize=16000; f.gopsize=24; f.audio_codec='AAC'; f.audio_bitrate=192; f.audio_mixrate=48000; f.audio_channels='STEREO'
r.filepath=OUT; r.use_file_extension=False; bpy.ops.render.render(animation=True); print('JOINED',os.path.getsize(OUT))
