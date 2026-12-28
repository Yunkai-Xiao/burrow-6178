"""Blender 4.5.18. Checks are in memory only. Pass an output directory after --."""
import bpy as b, json, sys, csv
from pathlib import Path
from mathutils import Vector as V
root=Path(b.data.filepath).resolve().parents[1]
out=Path(sys.argv[sys.argv.index('--')+1])
out.mkdir(parents=True,exist_ok=True)
s=b.context.scene
arms=[a for a in s.objects if a.type=='ARMATURE']
shots=list(csv.DictReader((root/'shotlist.csv').open(encoding='utf8')))
assert not b.data.libraries and not b.utils.blend_paths(absolute=True,packed=False)
assert len(arms)==5
assert s.unit_settings.system=='METRIC' and s.unit_settings.scale_length==1
assert len(s.timeline_markers)==len(shots)==7
assert (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)==(1280,720,100)
assert s.render.fps==24 and s.render.fps_base==1
assert (s.frame_start,s.frame_end)==(1,432)
assert s.render.image_settings.color_depth=='16'
report={'blender':b.app.version_string,'external_files':0,'objects':len(s.objects),'materials':len(b.data.materials),'meshes':len(b.data.meshes),'armatures':{o.name:len(o.data.bones) for o in arms},'cameras':[]}
for shot in shots:
    a,z=int(shot['first_frame']),int(shot['last_frame'])
    s.frame_set(a)
    cam=s.camera
    old=cam.matrix_world.translation.copy()
    assert cam.name==shot['camera'] and s.timeline_markers[cam.name].frame==a
    s.frame_set(z)
    distance=(old-cam.matrix_world.translation).length
    assert s.camera==cam and distance>.01
    report['cameras'].append([cam.name,a,z,distance])
s.frame_set(202)
mom=s.objects['Maple']
deps=b.context.evaluated_depsgraph_get()
palm=s.objects['Palm-1']
def loc(o):return o.evaluated_get(deps).matrix_world.translation.copy()
def move(o):
    before=loc(palm)
    o.location.x+=.025
    b.context.view_layer.update()
    delta=(loc(palm)-before).length
    assert abs(delta-.025)<.0001
    return delta
report['palm_edit_m']=move(mom.pose.bones['Hand-1'])
def puff():
    return [k.key_blocks['Granary'].value for k in b.data.shape_keys if k.key_blocks.get('Granary')]
report['puff_initial']=puff()
mom.pose.bones['Puff'].location.x=.2
b.context.view_layer.update()
report['puff_edited']=puff()
assert len(puff())==2 and all(abs(x-.2)<.001 for x in puff())
assert all(x>.98 for x in report['puff_initial'])
s.frame_set(1)
assert max(puff())<.001
report['ik']=[c.name for p in mom.pose.bones for c in p.constraints if c.type=='IK' and c.is_valid]
assert len(report['ik'])==2
report['driver_count']=sum(len(a.animation_data.drivers) for a in list(s.objects)+list(b.data.shape_keys) if a.animation_data)
print(report)
(out/'edit.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
