"""Temporary inspection cameras. Render without storing changes to the master."""
import bpy as b,sys
from pathlib import Path
from mathutils import Vector as V
out=Path(sys.argv[sys.argv.index('--')+1]).resolve();out.mkdir(parents=True,exist_ok=True)
prefs=b.context.preferences.addons['cycles'].preferences
try:
 prefs.compute_device_type='OPTIX'
 prefs.refresh_devices()
 for dev in prefs.devices:dev.use=dev.type=='OPTIX'
except (TypeError,RuntimeError):pass
s=b.context.scene
s.cycles.samples=36
s.timeline_markers.clear()
s.render.image_settings.color_depth='8'
s.render.resolution_x=960;s.render.resolution_y=540
for f,offset in [(198,(-.35,-2.35,-.24)),(244,(-.03,1.28,-.16)),(276,(.44,-2.58,.26))]:
 s.frame_set(f)
 d=b.data.cameras.new('Inspection');o=b.data.objects.new('Witness',d)
 s.collection.objects.link(o);s.camera=o
 target=s.objects['Shield'].matrix_world.translation.copy();target.x-=.22
 o.location=target+V(offset);o.rotation_euler=(-V(offset)).to_track_quat('-Z','Y').to_euler()
 d.lens=30 if f==244 else 56
 s.render.filepath=str(out/f'paws-{f}.png')
 b.ops.render.render(write_still=True)



