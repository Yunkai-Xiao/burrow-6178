import bpy as b,sys,math,csv,json
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from collections import Counter
s=b.context.scene;objs=s.objects;deps=b.context.evaluated_depsgraph_get()
def group(name,labels):
 return [o for o in b.data.collections[name].objects if o.name.split('.')[0] in labels.split()]
def grade(x):
 u=x-1.75
 return 0 if u<=0 else .245*u*u/5.2 if u<2.6 else .245*(x-3.05)
def points(o):
 o=o.evaluated_get(deps);me=o.to_mesh();a=[o.matrix_world@v.co for v in me.vertices];o.to_mesh_clear();return a
def tree(o):
 o=o.evaluated_get(deps);me=o.to_mesh();tr=BVHTree.FromPolygons([o.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);o.to_mesh_clear();return tr
m='CH_Maple';i='CH_Scarab'
cheeks=group(m,'Cheek Cap Milk_mask')
jaw=group(i,'Antler Fork')
be=group(i,'Antler Fork Antenna Helmet Hinge Goggles')+ [o for o in b.data.collections[i].objects if o.name.startswith('Antenna pearl')]
face=cheeks+group(m,'Bean Bib')+[o for o in b.data.collections[m].objects if o.name.startswith(('Button nose','Milk mask','Sleeve','Palm','Finger'))]
feet=group(i,'Tarsus');shoes=group(m,'Slipper')
print('targets',[o.name for o in face],[o.name for o in be],flush=True)
rows=[];hits=Counter();span={}
def mark(k,f):
 hits[k]+=1;span.setdefault(k,[]).append(f)
for f in range(1,433):
 s.frame_set(f)
 assert s.camera==max((m for m in s.timeline_markers if m.frame<=f),key=lambda m:m.frame).camera
 if not 169<=f<=312:continue
 helmet=tree(objs['Shield'])
 def gap(o):
  pts=points(o)
  return min(helmet.find_nearest(v)[3] for v in pts)
 a,b2=map(gap,group(m,'Palm-1 Palm1'))
 if f>=188 and f<=312 and max(a,b2)>.001:mark('gap',f)
 def bottom(o):
  return min(v.z-grade(v.x) for v in points(o))
 beetfeet=sorted(map(bottom,feet));mafeet=sorted(map(bottom,shoes))
 rows.append([f,a,b2,*beetfeet,*mafeet])
 tr={o:tree(o) for o in face+be}
 for o in face:
  for z in be:
   if tr[o].overlap(tr[z]):mark(o.name+' X '+z.name,f)
for k,v in span.items():print(k,len(v),min(v),max(v))
print('min max',[(round(min(x),6),round(max(x),6)) for x in list(zip(*rows[19:144]))],flush=True)
with open(str(Path(b.data.filepath).parent.parent/'08_preview/contact.csv'),'w',newline='') as fp:
 w=csv.writer(fp);w.writerow(['frame','palm_A_m','palm_B_m',*['beetle_sorted_'+str(i) for i in range(6)],'hind_min','hind_max']);w.writerows(rows)



locked=rows[19:]
report=dict(start=188,end=312,locked_frames=len(locked),
            max_gap_mm=max(max(row[1:3]) for row in locked)*1000,
            max_support_error_beetle_mm=max(abs(row[3]) for row in locked)*1000,
            max_support_error_mother_mm=max(abs(row[-2]) for row in locked)*1000,
            checked_pairs_per_frame=len(face)*len(be),intersection_frames=span)
print(report)
assert len(locked)==125 and report['max_gap_mm']<1 and not hits
out=Path(b.data.filepath).parent.parent/'08_preview/reports'
out.mkdir(parents=True,exist_ok=True)
(out/'contact.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')

