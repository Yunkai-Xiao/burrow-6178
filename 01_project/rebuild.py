import bpy as b, math, random, sys
from math import sin,cos,pi,atan2,sqrt,radians
from mathutils import Vector as V, Quaternion as Q, Euler
from pathlib import Path
dest=Path(sys.argv[sys.argv.index('--')+1]).resolve()
if dest.exists() or dest.suffix!='.blend':raise ValueError('Select a new .blend path')
dest.parent.mkdir(parents=True,exist_ok=True)
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.world=b.data.worlds.new('Honey air');s.world.use_nodes=True
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.38,.45,.65,1)
s.world.node_tree.nodes['Background'].inputs[1].default_value=.36
s.render.engine='BLENDER_EEVEE_NEXT'
s.eevee.taa_render_samples=32;s.eevee.use_gtao=True;s.eevee.gtao_distance=.36
s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100;s.render.fps=24
s.frame_start=1;s.frame_end=432;s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='16'
s.render.image_settings.compression=25
s.render.filepath='//../04_render/Take_';s.render.use_stamp=False
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
b.context.preferences.filepaths.save_version=0
rng=random.Random(6178); U=rng.uniform; C=rng.choice
def col(n):
 global group
 group=b.data.collections.new(n);s.collection.children.link(group)
def obj(n,d=None,p=None,l=(0,0,0)):
 o=b.data.objects.new(n,d);group.objects.link(o);o.parent=p;o.location=l
 if not d:o.empty_display_size=.04
 return o
def rgb(h):
 return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
def mat(n,h,rough=.62,metal=0,glow=0,fiber=0):
 m=b.data.materials.new(n);m.diffuse_color=rgb(h);m.use_nodes=True
 t=m.node_tree;bs=t.nodes.get('Principled BSDF');a=bs.inputs
 a['Base Color'].default_value=rgb(h);a['Roughness'].default_value=rough;a['Metallic'].default_value=metal
 if glow:a['Emission Color'].default_value=rgb(h);a['Emission Strength'].default_value=glow
 if fiber:
  a['Sheen Weight'].default_value=.22 if fiber>32 else .04
  noise=t.nodes.new('ShaderNodeTexNoise');noise.location=(-620,-90)
  noise.inputs['Scale'].default_value=fiber;noise.inputs['Detail'].default_value=2.3
  bump=t.nodes.new('ShaderNodeBump');bump.location=(-280,-180);bump.inputs['Strength'].default_value=.15;bump.inputs['Distance'].default_value=.012 if fiber>32 else .052
  t.links.new(noise.outputs[0],bump.inputs['Height']);t.links.new(bump.outputs[0],a['Normal'])
  mix=t.nodes.new('ShaderNodeMixRGB');mix.location=(-300,170);mix.inputs[1].default_value=tuple(v*.48 for v in rgb(h));mix.inputs[2].default_value=tuple(v*1.26 for v in rgb(h))
  t.links.new(noise.outputs[0],mix.inputs[0]);t.links.new(mix.outputs[0],a['Base Color'])
 return m
fur=mat('Apricot velvet','DF823B',fiber=95);milk=mat('Vanilla','FFF0CA',fiber=100);light=mat('Shortbread','F5B958',fiber=70)
brown=mat('Cinnamon','A8512E',fiber=80);rose=mat('Rose paws','FF9886',fiber=45);blush=mat('Blush','F58070');ear=mat('Ear inside','D75D55')
eye=mat('Espresso crystal','251624',.17);line=mat('Ink','572533');spark=mat('Catchlight','FFFAE3',.22,0,.9);whisk=mat('Silk','FFDBAB')
shell=mat('Jade lacquer','166472',.26,.36);blue=mat('Peacock blue','204063',.31,.35);dark=mat('Midnight','172140',.39,.19);jade=mat('Aqua spots','5CDBC0',.33,.18)
gold=mat('Ochre trim','FFB446',.34,.26);seed=mat('Grain','FFC454',fiber=18);pale=mat('Oat tips','FFE196')
def mesh(n,verts,faces,m,smooth=True):
 d=b.data.meshes.new(n);d.from_pydata(verts,[],faces);d.materials.append(m)
 if smooth:d.polygons.foreach_set('use_smooth',[True]*len(faces))
 d.update();return d
cache={}
def sphere(m,N=24):
 k=(m.name,N)
 if k not in cache:
  vs=[(0,0,-1)];fs=[]
  for j in range(1,N//2):
   a=pi*j/(N//2)-pi/2
   for i in range(N):
    u=i*2*pi/N;vs.append((cos(a)*cos(u),cos(a)*sin(u),sin(a)))
  vs.append((0,0,1));e=len(vs)-1
  for i in range(N):
   a=1+i;v=1+(i+1)%N
   fs.extend([(0,v,a),(e,e-N+i,e-N+(i+1)%N)])
   for j in range(N//2-2):
    t=j*N;fs.append((a+t,v+t,v+t+N,a+t+N))
  cache[k]=mesh(m.name,vs,fs,m)
 return cache[k]
def ball(p,n,l,r,m,rot=None,N=24):
 o=obj(n,sphere(m,N),p,l);o.scale=r if type(r)!=float and type(r)!=int else (r,r,r)
 if rot:o.rotation_euler=rot
 return o
def tube(p,n,pts,r,m):
 d=b.data.curves.new(n,'CURVE');d.dimensions='3D';d.bevel_depth=r;d.bevel_resolution=2;d.resolution_u=8;d.use_fill_caps=True
 sp=d.splines.new('BEZIER');sp.bezier_points.add(len(pts)-1)
 for v,l in zip(sp.bezier_points,pts):
  v.co=l[:3];v.handle_left_type=v.handle_right_type='AUTO'
  if len(l)>3:v.radius=l[3]
 d.materials.append(m);return obj(n,d,p)
def vector(o,v):
 o.rotation_mode='QUATERNION';o.rotation_quaternion=V(v).to_track_quat('Z','Y')
def rod(p,n,x,y,r,m,N=16):
 a=V(x);v=V(y)-a;o=ball(p,n,a+v*.5,(r,r,v.length*.5+r*.55),m,N=N);vector(o,v);return o
def key(o,prop,x,f):
 setattr(o,prop,x);o.keyframe_insert(data_path=prop,frame=f)
def move(o,l,f):key(o,'location',l,f)
def rot(o,r,f):key(o,'rotation_euler',r,f)
def scale(o,r,f):key(o,'scale',r if isinstance(r,(tuple,V)) else (r,)*3,f)
def pose(o,f,l=None,r=None):
 if l is not None:move(o,l,f)
 if r is not None:rot(o,r,f)
def smooth(t):
 t=max(0,min(1,t));return t*t*(3-2*t)
def ramp(f,a,b):return smooth((f-a)/(b-a))
def interp(f,*pts):
 val=pts[0][1]
 for (a,x),(z,y) in zip(pts,pts[1:]):val+=(y-x)*ramp(f,a,z)
 return val
sign=(-1,1)
def rig(name,names,ik=False):
 data=b.data.armatures.new(name);ob=obj(name,data);b.context.view_layer.objects.active=ob
 b.ops.object.mode_set(mode='EDIT');eb=data.edit_bones
 for n in names:
  v=eb.new(n);v.head=(0,0,0);v.tail=(0,.11,0)
  if names[n]:v.parent=eb[names[n]]
 if ik:
  for j in sign:
   a=eb.new('Femur'+str(j));a.head=(j*.36,.06,.58);a.tail=(j*.45,-.18,.31)
   c=eb.new('Shin'+str(j));c.head=a.tail;c.tail=(j*.38,.01,.10);c.parent=a;c.use_connect=True
 b.ops.object.mode_set(mode='OBJECT');data.display_type='STICK'
 bones=ob.pose.bones;anchors={}
 for n in names:
  bones[n].rotation_mode='XYZ';o=obj(name+'.'+n,None,ob);o.parent_type='BONE';o.parent_bone=n;o.location.y=-.11;anchors[n]=o
 if ik:
  for j in sign:
   J=str(j);c=bones['Shin'+J].constraints.new('IK');c.target=ob;c.subtarget='Ankle'+J;c.chain_count=2;c.use_stretch=False
   for n in ['Femur','Shin']:
    h=ob.data.bones[n+J].length;o=ball(ob,'Hock', (0,-h*.5,0),(.167,h*.8,.168),fur);o.parent_type='BONE';o.parent_bone=n+J
 return ob,bones,anchors
def hamster(name,coat,sz,mom=False):
 col('CH_'+name);names={'Chest':None,'Face':'Chest','Tuft':'Face','Tail':'Chest','Puff':'Face'}
 for j in sign:
  for n in ('Ear','Lid','Ankle','Hand'):
   names[n+str(j)]='Face' if n in ('Ear','Lid') else None
 root,bo,A=rig(name,names,mom);root.scale=(sz,)*3
 body=A['Chest'];head=A['Face']
 ball(body,'Bean',(0,.04,.625),(.65,.595,.651),coat,N=48)
 ball(body,'Bib',(0,-.16,.574),(.577,.49,.545),milk,N=40)
 ball(A['Tail'],'Pom',(0,.082,0),(.117,.15,.106),milk)
 ball(head,'Cap',(0,0,0),(.778,.636,.639),coat,N=56)
 ball(head,'Milk mask',(0,-.134,-.17),(.765,.56,.496),milk,N=48)
 # curved blaze follows the forehead
 vs=[];fs=[]
 for k in range(25):
  a=-.19+k/24*1.63;w=.115+.03*cos(a*6)+.09*max(0,1-a*4)
  for i in range(9):
   u=w*(i/4-1);vs.append((.781*cos(a)*sin(u),-.641*cos(a)*cos(u),.644*sin(a)))
   t=k*9+i
   if k*i:fs.append((t-10,t-9,t,t-1))
 obj('Blaze',mesh('Blaze',vs,fs,milk),head)
 for i in range(3):
  tube(A['Tuft'],'Forelock',[(.05*i,0,0),(.08*i-.035,-.01,.09,.79),(.12*i-.15,.01,.16-.024*i,.03)],.06,coat)
 for j in sign:
  J=str(j);e=A['Ear'+J];a=A['Lid'+J];foot=A['Ankle'+J]
  ball(e,'Round ear',(0,0,0),(.223,.115,.235),coat,N=32)
  ball(e,'Rose lining',(0,-.049,0),(.17,.092,.176),ear,N=32)
  ball(e,'Inner light',(0,-.10,-.055),(.115,.045,.093),rose)
  lash=tube(a,'Doze'+J,[(-.113,-.093, .025,.18),(0,-.12,-.016),(.113,-.093,.025,.18)],.019,line)
  A['lash'+J]=lash
  ball(a,'Licorice',(0,0,0),(.117,.102,.138),eye,N=32)
  ball(a,'Reflection',(-.03,-.092,.05),.031,spark,N=16)
  ball(a,'Reflection',( .045,-.094,-.027),.012,spark,N=12)
  A['brow'+J]=tube(head,'Brow',[(j*-.082,-.036,-.013,.4),(0,0,.008),(j*.073,.04,-.014,.38)],.017,brown)
  ball(head,'Cheek',(j*.448,-.38,-.225),(.338,.283,.297),milk,N=36)
  pad=ball(head,'Rouge',(j*.52,-.631,-.15),(.093,.023,.045),blush,(0,0,j*.24))
  for q in range(2):
   tube(head,'Whisker',[(j*.55,-.6,-.2-q*.06),(j*.745,-.663,-.18-q*.089,.73),(j*(1.025-.055*q),-.69,-.14-.15*q,.08)],.009,whisk)
  if mom:

   puff=next(v for v in head.children if v.name.startswith('Cheek') and v.location.x*j>0)
   puff.data=puff.data.copy();puff.shape_key_add(name='Rest');sk=puff.shape_key_add(name='Granary')
   for v in sk.data:
    v.co.x=v.co.x*1.4+j*.31;v.co.y=v.co.y*1.27-.23;v.co.z=v.co.z*1.13-.144
   def drive(o,prop,expr,idx=-1):
    d=o.driver_add(prop,idx).driver;d.type='SCRIPTED';var=d.variables.new();var.name='p';var.type='TRANSFORMS';t=var.targets[0];t.id=root;t.bone_target='Puff';t.transform_type='LOC_X';t.transform_space='LOCAL_SPACE';d.expression=expr
   drive(sk,'value','p')
   drive(pad,'location',str(j)+'*(0.52+p*0.12)',0);drive(pad,'location','-0.637-p*0.151',1);drive(pad,'location','-0.15-p*0.073',2)
   for o in [v for v in head.children if v.name.startswith('Whisker') and v.data.splines[0].bezier_points[0].co.x*j>0]:
    drive(o,'location',str(j)+'*0.18*p',0);drive(o,'location','-0.139*p',1)
  ball(foot,'Slipper',(0,-.071,-.014),(.148,.232,.09),rose)
  for i in [-1,0,1]:ball(foot,'Toe',(i*.065,-.234,-.017),(.057,.084,.058),rose)
  h=A['Hand'+J]
  ball(h,'Palm'+J,(0,0,0),(.109,.107,.114),rose,N=32)
  for i in (-1,0,1):ball(h,'Finger',(i*.051,-.032,.071-.012*abs(i)),(.04,.052,.068),rose,N=16)
  ball(h,'Thumb',(j*-.075,-.017,.005),.055,rose)
  arm=ball(root,'Sleeve'+J,(0,0,0),(.138,.138,.23),coat)
  arm.rotation_mode='QUATERNION'
  A['arm'+J]=arm
  tube(head,'Smile',[(0,-.709,-.189),(j*.062,-.718,-.224),(j*.123,-.693,-.192,.28)],.013,line)
 A['mouth']=ball(head,'Oh',(0,-.707,-.242),(.087,.037,.071),line)
 ball(head,'Button nose',(0,-.711,-.133),(.085,.058,.058),line)
 ball(head,'Nose gleam',(-.018,-.765,-.113),(.022,.007,.009),rose)
 return root,bo,A
ma=hamster('Maple',fur,1,True)
kids=[hamster('Pip'+str(k+1),m,.33+.015*k) for k,m in enumerate([light,brown,fur])]
col('CH_Scarab')
insect,ib,ia=rig('Miso',{'Thorax':None,'Head':'Thorax','JawL':'Head','JawR':'Head','WingL':'Thorax','WingR':'Thorax',**{'Hip'+str(i)+str(j):None for i in range(3) for j in sign}})
thor=ia['Thorax'];helm=ia['Head']
ball(thor,'Chest plate',(.74,0,.625),(.414,.467,.396),blue,N=40)
ball(thor,'Ruff',(.805,0,.63),(.344,.48,.385),gold,N=40)
ball(thor,'Abdomen',(1.25,0,.572),(.69,.53,.409),dark,N=40)
ball(helm,'Helmet',(.33,0,0),(.33,.45,.346),shell,N=48)
# A broad, gently bevelled forehead for the push
b.ops.mesh.primitive_cube_add(size=1)
plate=b.context.object;plate.name='Shield';plate.dimensions=(.255,.65,.313);b.ops.object.transform_apply(location=False,rotation=False,scale=True)
plate.parent=helm;plate.location=(.1275,0,0);plate.data.materials.append(blue)
for c in list(plate.users_collection):c.objects.unlink(plate)
group.objects.link(plate)
bev=plate.modifiers.new('Rounded edges','BEVEL');bev.width=.075;bev.segments=5
for j in sign:
 J='L' if j==-1 else 'R';jaw=ia['Jaw'+J];wing=ia['Wing'+J]
 ball(wing,'Elytron',(.39,j*.19,.05),(.596,.349,.433),shell,(0,.13,0),40)
 for i in range(3):
  ball(wing,'Sun fleck',(.25+i*.2,j*.49,.22-i*.04),(.062,.036,.067),gold if i==0 else jade)
 for i in range(3):
  tube(wing,'Chitin',[(0,j*(.12+i*.115),.39-i*.044,.1),(.45,j*(.18+i*.115),.475-.039*i**1.6),( .87,j*(.09+i*.112),.232-i*.09,.12)],.012,jade)
 ball(helm,'Goggles',(.225,j*.37,.075),(.143,.112,.16),gold)
 ball(helm,'Beetle eye',(.198,j*.401,.082),(.121,.11,.142),eye)
 ball(helm,'Gem',(.143,j*.49,.14),.033,spark)
 tube(helm,'Antenna',[(.23,j*.255,.23),(.213,j*.39,.45),(.106,j*.48,.508,.57)],.019,dark)
 ball(helm,'Antenna pearl',(.106,j*.48,.508),(.073,.046,.046),gold)
 tube(jaw,'Antler',[(.04,0,0),(-.15,j*.12,.023,1.12),(-.38,j*.18,.102,.8),(-.55,j*.1,.25,.09)],.082,blue)
 tube(jaw,'Fork',[(-.27,j*.15,.06),(-.36,j*.05,.126,.73),(-.38,-j*.04,.167,.05)],.065,dark)
 ball(jaw,'Hinge',(0,0,0),.094,gold)
 for i in range(3):
  hip=ia['Hip'+str(i)+str(j)]
  rod(hip,'Coxa',(0,0,0),(.09*(i-1),j*.292,.093),.063,blue)
  ball(hip,'Knee',(.09*(i-1),j*.292,.093),.075,gold)
  ia['leg'+str(i)+str(j)]=ball(insect,'Tibia',(0,0,0),(.054,.054,.3),dark,N=16)
  ia['toe'+str(i)+str(j)]=ball(insect,'Tarsus',(0,0,0),(.107,.058,.045),blue,N=16)
def grade(x):
 u=x-1.75
 return 0 if u<=0 else .245*u*u/5.2 if u<2.6 else .245*(x-3.05)
def ang(x):return -math.atan(.245*min(1,max(0,(x-1.75)/2.6)))
def bugangle(x):return -math.atan((grade(x+1.76)-grade(x))/1.76)
def stepdist(x,j,period):
 phase=x/period+(0 if j<0 else .5)
 u=phase%1
 return period*(ramp(u,.5,1)-u+.25),(.5-.5*cos(4*pi*u)) if u>.5 else 0
def beet(f):
 return interp(f,(1,6.55),(49,5.96),(108,3.32),(153,2.65),(169,2.35),(178,2.16),(188,1.22),(194,.99),(204,1.06),(212,1.12),(226,1.57),(231,1.54),(240,1.86),(312,6.8))
def mama(f):
 if f<169:return interp(f,(1,-1.09),(48,-1.01),(110,-1.01),(131,-.88),(145,-.76),(156,-.37),(168,.02))
 if f<=188:return interp(f,(169,.02),(178,-.08),(188,-.031))
 return beet(f)-1.251
def slope(f,x):return 0 if f>312 else ang(x)
def roll(f):return ramp(f,335,357)
def pa(f):
 if f<=312:return V((mama(f),0,grade(mama(f))))
 if f<=384:return V((interp(f,(313,0),(323,.26),(332,.11),(341,-.02),(355,.17),(384,.26)),20,0))
 return V((interp(f,(385,-.19),(398,-.89),(406,-1.12),(432,-1.15)),0,0))
def pb(f):
 if f<=312:return V((beet(f),0,grade(beet(f))))
 return V((interp(f,(313,1.34),(325,2.36),(335,2.54),(358,3.68),(365,3.87),(384,7.6)),20,0))
def basez(f):
 return .645+interp(f,(1,0),(75,.038),(90,-.049),(107,.03),(169,.047),(186,0),(311,0),(332,.035),(345,0))+.019*sin(f*.47)*(1-ramp(f,178,187))
def tilt(f):return interp(f,(1,-.14),(68,-.24),(92,.065),(109,-.21),(177,-.23),(187,0),(317,0),(330,-.16),(342,0))
def yaw(f):
 return radians(interp(f,(1,6),(35,1),(49,15),(105,8),(114,30),(122,4),(138,3),(151,22),(165,67),(180,76),(189,90),(314,90),(327,66),(335,78),(380,71),(384,30),(385,-55),(400,-12),(412,8),(432,4)))
def puffs(f):return interp(f,(1,0),(118,0),(125,.37),(131,.33),(138,.72),(145,.69),(152,1),(323,1),(328,1),(341,0))
def rodpose(o,a,z,r,f):
 a=V(a);d=V(z)-a;move(o,a+d*.5,f);scale(o,(r,r,d.length*.5+r*.57),f)
 key(o,'rotation_quaternion',d.to_track_quat('Z','Y'),f)
def blink(f,points):return 1-.94*max([smooth(1-abs(f-i)/3) for i in points])
def walk(f):
 return max(0,min(1,(f-139)/8))* (1-ramp(f,160,168))+ramp(f,207,218)*(1-ramp(f,307,315))+ramp(f,385,386)*(1-ramp(f,396,404))
def bounce(f):return sin(pi*f/6)**2*walk(f)
def keyham(data,f,k=-1):
 root,bones,A=data;mother=k<0;z=sin(f*.131+k*1.6)
 if mother:
  pos=pa(f);a=yaw(f);alpha=slope(f,pos.x);q=Euler((0,alpha,0)).to_quaternion()@Q((0,0,1),a)
  pose(root,f,pos,q.to_euler('XYZ'))
  # avoid Euler branch at a vertical turn
  bend=interp(f,(1,.135),(32,.125),(49,-.04),(106,-.04),(114,.05),(124,-.11),(147,-.06),(158,.085),(181,.04),(191,-.095),(210,-.068),(240,-.02),(313,-.025),(324,.122),(333,-.085),(343,.13),(357,.03),(385,-.02),(404,.05),(426,.013))
  facez=1.22+.017*z+.053*bounce(f)+interp(f,(1,-.08),(40,-.1),(49,.02),(108,0),(116,.095),(123,-.044),(128,.009),(135,-.065),(142,.012),(152,.08),(167,.018),(179,.045),(191,-.075),(204,- .043),(221,.003),(313,0),(325,.103),(334,.035),(346,.14),(369,.01),(385,0),(404,.046),(422,.039))
  look=radians(interp(f,(1,0),(35,-9),(49,17),(108,11),(115,16),(123,-6),(141,3),(150,26),(165,8),(181,1),(188,-13),(246,-14),(316,-16),(329,-2),(340,-12),(374,-18),(385,2),(400,13),(427,-3)))
  puff=puffs(f);move(bones['Puff'],(puff,0,0),f)
  lid=blink(f,[24,45,116,129,145,187,207,246,299,326,337,362,395,408])*(1-.968*ramp(f,413,424))
 else:
  a=(-.32,.12,.38)[k]+.09*z;alpha=0
  xx=(-1.78,-1.16,-.54)[k];yy=(-.734,-.945,-.738)[k]
  crawl=ramp(f,390+k*3,409+k*3)
  pos=V((xx+.035*sin(f*.19+k)+(.081-k*.084)*crawl,yy+.027*z+.076*crawl,.012+(.102+.013*(k==1))*crawl+.032*abs(sin(.34*f))*ramp(f,386,398)*(1-ramp(f,412,421))))
  pose(root,f,pos,((.038-.121*crawl)*z*.42+.23*crawl,-.066*z,a))
  look=.22*z+.59*ramp(f,44,72)*(1-ramp(f,385,402));bend=-.055+.10*sin(f*.225+k);facez=1.23+.041*z
  lid=blink(f,[14+7*k,47,126+k*6,164,401+k*4])*(1-.97*ramp(f,413+k*2,424+k*2));puff=0
 mouth=.001
 if mother:
  mouth+=.68*ramp(f,40,48)*(1-ramp(f,109,115))+.89*ramp(f,320,326)*(1-ramp(f,338,344))+.53*ramp(f,111,117)*(1-ramp(f,140,148))*(.7+.29*sin(.52*f))
 scale(A['mouth'],V((.081,.039,.077))*mouth,f)
 lift=.015*z+(.032*bounce(f) if mother else 0)
 move(bones['Chest'],(0,0,lift),f);pose(bones['Face'],f,(0,-.167,facez-lift),(bend,.055*sin(.119*f+1+k),look))
 pose(bones['Tail'],f,(0,.54,.45),(0,.16*sin(f*.75),.31*sin(.63*f)))
 for j in sign:
  J=str(j)
  pose(bones['Ear'+J],f,(j*.52,.024,.474),(.12+.18*sin(.35*f+j)*(.25+.75*blink(f,[20])),.28*j+.1*sin(.36*f),j*.32))
  o=bones['Lid'+J];pose(o,f,(j*.342,-.549,.096),(.0,0,j*.37));scale(o,(1,.08+.92*min(1,max(0,(lid-.09)*3.5)),lid),f)
  scale(A['lash'+J],(.001,.001,.001) if lid>.31 else (1,1/(.08+.92*min(1,max(0,(lid-.09)*3.5))),1/max(.01,lid)),f)
  scowl=ramp(f,145,158)*(1-ramp(f,339,356)) if mother else 0
  pose(A['brow'+J],f,(j*.335,-.516-.034*scowl,.279-.029*scowl),(0,-j*.42*scowl,0))
  stride=(.35*f+(pi if j<0 else 0))
  w=walk(f) if mother else .25
  # place alternate feet back against the moving ground
  foot=(j*.36,.03+w*.17*cos(stride),.105+w*.10*max(0,sin(stride)))
  if mother and 189<=f<=312:
   dx,up=stepdist(pos.x,j,.644)
   wx=pos.x+dx-.047
   foot=q.inverted()@(V((wx,j*.36,grade(wx)+.104+.0028*ramp(wx,1.76,4.35)+.107*up))-pos)
  move(bones['Ankle'+J],foot,f)
  hand=V((j*.39,-.566,.624+.062*sin(.25*f+j)))
  if mother:
   feed=ramp(f,106,117)*(1-ramp(f,144,155))
   hand=hand.lerp(V((j*.151,-.899,.808+.196*(.5+.5*cos(.51*(f-123))))),feed)
   target=V((j*.211,-1.144,basez(f)))
   if 188<=f<=312:
    target=q.inverted()@(pb(f)-pos+Q((0,1,0),bugangle(pb(f).x))@V((-.107,j*.211,basez(f))))
   hand=hand.lerp(target,ramp(f,167,187)*(1-ramp(f,312,322)))
   if f>384:hand=V((j*.643,-.63,.38+.029*z))
  if mother and f<60:hand=V((j*.687,-.591,.39+.033*z))
  move(bones['Hand'+J],hand,f)
  rodpose(A['arm'+J],(j*.439,-.221,.658+lift),hand,.136,f)
def keybug(f):
 pos=pb(f);angle=bugangle(pos.x) if f<=312 else 0;r=roll(f);spin=ramp(f,355,366)
 if f>384:pos=V((12,20,0))
 q=Q((0,0,1),pi*spin)@Q((0,1,0),angle+2*pi*r)
 cen=V((.89,0,.59));pos+=V((0,0,1.45*4*r*(1-r)))+Q((0,1,0),angle)@cen-q@cen
 move(insect,pos,f);key(insect,'rotation_quaternion',q,f)
 t=f*.53
 move(ib['Thorax'],(0,0,0.0),f)
 pose(ib['Head'],f,(0,0,basez(f)),(0,tilt(f),0))
 for j in sign:
  J='L' if j==-1 else 'R'
  pose(ib['Jaw'+J],f,(.124,j*.36,-.118),(0,-.64*ramp(f,161,185)*(1-ramp(f,315,332)),j*(.135*sin(.28*f)-.235)))
  pose(ib['Wing'+J],f,(.854,0,.606),(j*.34*sin(pi*r),-.56*sin(pi*r),j*.08*sin(pi*r)))
  for i in range(3):
   name=str(i)+str(j);u=t+pi*((i+(j==1))%2);d=i-1
   h=V((.932+.418*d,j*.31,.44+.024*sin(t)));rotZ=.35*cos(u);pose(ib['Hip'+name],f,h,(0,0,rotZ))
   knee=h+Q((0,0,1),rotZ)@V((.09*d,j*.292,.093))
   foot=V((.918+.57*d+.17*cos(u),j*(.689+ .043*sin(u)),.041+.153*max(0,sin(u))))
   if f<=312:
    dx,up=stepdist(pos.x,j*(-1)**i,.551)
    wx=pos.x+.91+.567*d+dx
    foot=q.inverted()@(V((wx,j*.713,grade(wx)+.046+.132*up))-pos)
   elif f<335 or f>366:
    dx,up=stepdist(pos.x,j*(-1)**i,.551)
    foot=V((.918+.57*d+(dx if f<335 else -dx),j*.713,.044+.12*up))
   rodpose(ia['leg'+name],knee,foot,.046,f);move(ia['toe'+name],foot,f)
insect.rotation_mode='QUATERNION'
for f in range(1,433):
 keyham(ma,f)
 if f<=169 or f>=384:
  for k,data in enumerate(kids):keyham(data,f,k)
 if f<=386:keybug(f)
print('Cast ready',flush=True)

col('SET_RootCellar')
soil=mat('Ginger earth','8B4833',fiber=13);sand=mat('Cocoa powder','B56940',fiber=19);umber=mat('Deep clay','532939',fiber=9);stone=mat('Warm flint','693442',fiber=8);straw=mat('Rye','DD8C35',fiber=25);rust=mat('Root','763128')
leaf=mat('Sage','708344',fiber=18);lime=mat('New leaf','BEC354');moss=mat('Pine','24554E')
lantern=mat('Apricot caps','FF7131',.39,0,.43);dots=mat('Lantern lights','FFD068',.42,0,2.0)
def surface(n,fn,m,nx,ny):
 vs=[fn(i/nx,j/ny) for i in range(nx+1) for j in range(ny+1)];fs=[]
 for i in range(nx):
  for j in range(ny):
   k=i*(ny+1)+j;fs.append((k,k+ny+1,k+ny+2,k+1))
 return obj(n,mesh(n,vs,fs,m))
def floor(u,v):
 x=-7+u*20;y=-6+v*10
 return (x,y,grade(x)-.002+.017*sin(7*x+3*y)*cos(y*11)*ramp(abs(y),.8,1.4))
surface('Packed earth',floor,sand,180,60)
def wall(u,v):
 x=-8+u*22;z=grade(x)+v*6-.24
 return (x,2.36+.17*cos(3*x+z)+.15*sin(z*4+x)-.16*(z-grade(x)-1)**2,z)
surface('Vault',wall,umber,140,46)
# pebble clusters, bedding and chaff
batches={}
def bead(l,r,m,N=8,rot=None):
 key=(m,N);vs,fs=batches.setdefault(key,([],[]));D=sphere(m,N)
 a=len(vs);q=Euler(rot).to_quaternion() if isinstance(rot,tuple) else rot
 for v in D.vertices:
  t=V((v.co.x*r[0],v.co.y*r[1],v.co.z*r[2]));vs.append((q@t if q else t)+V(l))
 fs.extend(tuple(i+a for i in f.vertices) for f in D.polygons)
def twig(x,y,r,m,N=8):
 d=V(y)-V(x);bead(V(x)+d/2,(r,r,d.length*.52),m,N,d.to_track_quat('Z','Y'))
def flush():
 for (m,N),(vs,fs) in batches.items():obj('Cluster '+m.name,mesh('Scatter',vs,fs,m))
 batches.clear()
for i in range(270):
 x=U(-5,10);z=U(-.26,4.0);r=U(.14,.64)
 bead((x,2.15,z+grade(x)),(1.48*r,.57*r,r),C([soil,stone,umber,umber]),10,(0,U(-.4,.4),0))
for i in range(1360):
 x=U(-5,10);y=U(-3,1.98);r=U(.009,.075)*(.42 if abs(y)<.83 else 1)
 bead((x,y,grade(x)),(1.42*r,.78*r,r*.66),C([soil,soil,stone,straw,sand]),8)
for i in range(360):
 t=U(0,2*pi);v=U(.77,1.28);x=-1.15+1.28*cos(t)*v;y=sin(t)*v
 z=.028+U(0,.124)*max(.23,sin(t)+.6);r=U(.1,.4)
 bead((x,y,z),(.022,r,.018),C([seed,straw,straw,brown,light]),8,(U(-.23,.23),0,t+U(-.47,.47)))
for i in range(240):
 t=U(-2.83,-.28);v=U(.87,1.13)
 x=-1.133+1.036*cos(t)*v;y=1.13*sin(t)*v
 z=U(.038,.176)*max(.38,-sin(t))
 bead((x,y,z),(.028,U(.102,.289),.023),C([seed,straw,straw,light]),8,(U(-.238,.238),0,t+U(-.435,.435)))
for i in range(85):
 x=U(-4,8);y=C([U(1,1.8),U(-2.7,-1.48)])
 bead((x,y,grade(x)+.044),(.029,U(.118,.47),.024),C([straw,seed]),8,(0,0,U(-3,3)))
for i in range(84):
 t=U(0,pi);r=U(.15,.45)
 x=-1.05+3.23*cos(t);z=.22+2.66*sin(t)
 if x>.6 and z<2.38:continue
 bead((x,.67,z),(r*1.4,1.6*r,r),C([soil,stone,sand]),10,(0,-t,0))
for i in range(41):
 x=U(2.14,9.7);r=U(.25,.49)
 bead((x,.64,grade(x)+2.74+U(0,.26)),(.59,.85,r),C([soil,stone,umber]),10)
for i in range(42):
 x=U(-4.1,9);y=U(1.15,1.74);z=grade(x)
 for j in sign:
  h=U(.12,.59);bead((x+j*.098,y,z+h*.46),(.11,.047,h*.54),C([moss,leaf,lime]),10,(U(-.24,.24),j*.43,U(-.22,.22)))
for i in range(25):
 x=U(-3.68,8);z=grade(x)+(2.86 if x<2 else 2.56);y=U(.13,1.54)
 tube(None,'Hanging root',[(x,y,z),(x+.17,y-.06,z-.26,.53),(x-.03,y-.09,z-U(.45,.79),.03)],U(.016,.063),rust)
for x,y,h in [(-2.53,.39,.6),(-2.91,.23,.33),(.57,.89,.46),(.91,1,.25),(3.43,1.31,.5),(3.91,1.37,.29),(6.11,1,.38),(6.57,1.26,.65)]:
 z=grade(x)
 bead((x,y,z+.38*h),(.136*h,.136*h,h*.42),milk,16)
 bead((x,y,z+.73*h),(.49*h,.49*h,h*.105),dots,20)
 bead((x,y,z+.85*h),(.5*h,.5*h,.305*h),lantern,20)
 for i in range(8):
  t=i*pi/4;bead((x+cos(t)*h*.419,y+sin(t)*h*.419,z+h*.999),(.064*h,)*3,milk,8)
for i in range(54):
 x=U(-.61,.11);y=U(-1.13,-.74)
 bead((x,y,U(.026,.104)),(.042,.091,.04),seed,10,(0,U(0,1),U(-2,2)))
flush()
col('SET_AmberField')
sky=mat('June sky','66B9DA',.7,0,.83)
cloud=mat('Cream clouds','FFF1D2',.8,0,.83)
red=mat('Poppy silk','E53926',.5,0,.12)
ball(None,'Sky',(2,30,4),(32,1,14),sky)
ball(None,'Hill',(4,24,-.1),(17,9,.103),straw,N=64)
for x,z in [(-4,3.26),(1.46,4.38),(7.45,3.76),(10,4.72)]:
 for j in range(7):
  bead((x+U(-1.42,1.42),28+U(-.4,.4),z+U(-.22,.18)),(U(.48,1.13),.61,U(.36,.77)),cloud,20)
for i in range(10):
 bead((-9+2.83*i,26,U(-.65,-.18)),(3.94,1.2,U(1.78,2.43)),C([leaf,lime,light]),24)
def wheat(x,y,z,h):
 v=U(-.19,.19);g=V((x,y,z));top=g+V((v,.01,1))*h
 twig(g,top,.018,straw)
 for j in sign:
  d=g.lerp(top,.42+.115*j);twig(d,d+V((.284*j,.06,.38)),.059,C([leaf,lime,seed]))
  for k in range(5):
   t=top+V((v,0,1))*(.098*k-.12)
   twig(t,t+V((.092*j+.016,0,.21)),.049,C([seed,pale,straw]))
   twig(t+V((.082*j,0,.16)),t+V((.127*j+.057,0,.424)),.006,pale,6)
for i in range(174):
 x=U(-7,13);y=U(21.9,25.3);h=U(.73,1.92)
 if .04<x<4.6:h*=.15
 wheat(x,y,-.08,h)
for i in range(7):
 bead((i*.987-.82,24.72,-.61),(1.65,.71,1.88+.15*cos(i)),C([leaf,moss]),28)
for i in range(30):wheat(C([U(-3.5,-1.19),U(5.1,7.7)]),U(18,21.1),0,U(.83,2.63))
for i in range(57):
 x=U(-4,10);y=U(21.76,23.8);h=U(.41,.8)
 if .11<x<4.4:h*=.22
 twig((x,y,-.04),(x,y,h),.012,leaf)
 for j in range(5):
  t=j*2*pi/5;bead((x+.083*cos(t),y+.047*sin(t),h+.068*sin(t)),(.078,.041,.071),red,10)
 bead((x,y-.047,h),(.042,)*3,line,10)
for i in range(480):
 x=U(-3,9);y=U(17,22);r=U(.012,.081)
 bead((x,y,0),(r,r*.57,r*.52),C([seed,sand,light,soil]),8)
for i in range(70):
 x=U(-4,7);y=U(17.54,18.77);h=U(.059,.316)
 bead((x,y,h*.325),(.048,.028,h*.6),C([moss,leaf,lime,straw]),8,(.2,U(-.69,.69),0))
flush()
col('FX_GoldenHour')
for i in range(64):
 x=U(-3.2,8);z=U(.251,2.24)+grade(x);y=U(-.14,1.74)
 o=ball(None,'Pollen',(x,y,z),U(.004,.017),dots,N=8)
 for f in (1,145,289,432):move(o,(x+f*.0011,y,z+.26*cos(f*.014+i)),f)
for i in range(23):
 f0=49+i;dur=U(13,20);x=U(3.45,5.09);y=U(-.78,.67);r=U(.027,.081)
 o=ball(None,'Crumble',(0,0,0),(r,r*.83,r*.69),C([soil,stone,straw]),N=10)
 for f in range(f0-1,f0+40,2):
  dt=(f-f0)/dur;x1=x+.23*dt;dz=max(0,2.31*(1-dt**2)) if dt<1 else max(0,sin((dt-1)*8))*.29*max(0,2-dt)
  pose(o,f,(x1,y,grade(x1)+r+dz),(dt*4,dt*2,0))
 scale(o,.0001,119);scale(o,.0001,312)
for i in range(16):
 start=111+i*2;o=ball(None,'Morsel',(0,0,0),(.047,.093,.041),seed,N=16)
 for f in range(start-1,start+12):
  t=ramp(f,start,start+9)
  pose(o,f,(-.36-.515*t+.057*sin(i*4),-1.35+.303*t,.08+.926*t+.088*sin(pi*t)),(t*6,0,i))
  scale(o,V((.047,.093,.041))*max(.001,1-ramp(f,start+7,start+10)),f)
husk=mat('Toasted kernels','F68517',.47,.17,.10)
for i in range(28):
 start=326+i//3;end=start+8+i%3;o=ball(None,'Kernel',(0,0,0),.01,husk if i%3 else gold,N=16)
 h=U(-.16,.16);y=U(-.21,.18)
 for f in range(start-1,381):
  u=min(1,max(0,(f-start)/(end-start)));dt=max(0,f-end)/24
  xx=1.022+1.765*u-dt*(1.36+.46*sin(i));zz=1.019+.214*sin(pi*u)-.282*u+h*u+dt*(2.31+sin(i)*1.1)-5.9*dt*dt
  pose(o,f,(xx,19.63+y*u-.33*dt*sin(i),max(.036,zz)),(0,5*u+8*min(dt,.71),i))
  scale(o,V((.104,.056,.056))*(.001 if f<start else 1),f)
for i in range(65):
 start=194+int(i*1.75);x=mama(start)-U(.03,.21);y=U(-.48,.24)
 o=ball(None,'Scuff',(0,0,0),.001,C([soil,sand,seed]),N=8);v=U(.14,.44);r=U(.012,.046)
 for a in range(0,14,2):
  t=a/12;xx=x-t*v;move(o,(xx,y-.16*t,grade(xx)+.018+4*t*(1-t)*v*.424),start+a)
  scale(o,.00001+r*sin(pi*t),start+a)
for i in range(12):
 t=i*pi/6;x=2.76;y=19.75;z=.898
 o=ball(None,'Pop',(x,y,z),.0001,dots,N=12)
 for j in range(0,10):
  u=j/9;r=.22+.53*u
  pose(o,333+j+i%3,(x+r*cos(t),y,z+r*sin(t)),(0,pi/2-t,0))
  scale(o,V((.021,.021,.132))*max(.001,sin(pi*u)),333+j+i%3)
def lightat(n,x,to,energy,size,color,typ='AREA'):
 d=b.data.lights.new(n,typ);d.energy=energy;d.color=color
 if typ=='AREA':d.shape='DISK';d.size=size
 else:d.shadow_soft_size=size
 o=obj(n,d,None,x);o.rotation_euler=(V(to)-V(x)).to_track_quat('-Z','Y').to_euler();return o
col('LIGHT_LateSummer')
for x in [-1.35,3.16,6.6]:
 z=grade(x)
 lightat('Honey',(x-1.54,-2.31,z+3.04),(x,0,z+.57),133,2.91,(1,.696,.415))
 lightat('Velvet edge',(x+.31,1.36,z+2.186),(x,0,z+.61),126,1.66,(1,.544,.235))
 lightat('Bounce',(x+1,-2.86,z+1.42),(x,0,z+1),43,3,(.56,.74,1))
for x in [-2.66,.62,3.46,6.4]:
 lightat('Embers',(x,.63,grade(x)+.49),(0,0,0),5,.37,(1,.28,.05),'POINT')
lightat('Sun',(0,17,5),(3,20,0),678,4,(1,.844,.56))
lightat('Warm edge',(4,21,4),(2,20,0),780,3,(1,.74,.31))
lightat('Skylight',(5,17,2),(0,20,1),235,4,(.57,.8,1))
col('CAM_Coverage')
cuts=[1,49,109,169,241,313,385,433]
def view(i,f):
 u=(f-cuts[i])/(cuts[i+1]-cuts[i])
 if i==0:return (-.63+u*.3,-.18,1.095-.09*u),(.33,-1,.18),6.03-.95*u,49
 if i==1:return (beet(f)+.819,0,grade(beet(f))+.711),(-.639+.28*u,-1,.204),3.79-.49*u,55
 if i==2:return (-.89+.84*ramp(f,139,168),-.32,1.01),(.29,-1,.122),4.02+.19*u,49
 if i==3:return (interp(f,(169,1.24),(188,1.083),(201,1.045),(240,1.876)),0,.886),(.097+.20*u,-1,.128),5.11-.72*sin(pi*u),55
 if i==4:return (beet(f)+.024,0,grade(beet(f))+.88),(.661-.823*u,-1,.28-.21*u),5.12+.34*sin(pi*u),46
 if i==5:return (1.869+1.05*ramp(f,336,374),20,1.20+.59*sin(pi*roll(f))),(-.124,-1,.046),6.12+1.23*u,41
 return (-.793-.30*u,-.361,.968),(.34-.28*u,-1,.238-.094*u),4.16-.50*u,54
for i in range(7):
 n='S%02d_'%(i+1)+['Cradle','Visitor','Stockpile','Stand','Climb','Volley','Home'][i]
 d=b.data.cameras.new(n);o=obj(n,d);m=s.timeline_markers.new(n,frame=cuts[i]);m.camera=o
 if i==0:s.camera=o
 d.dof.use_dof=True;d.dof.aperture_fstop=1.43 if i!=5 else .64;d.clip_start=.05
 for f in range(cuts[i],cuts[i+1]):
  aim,direction,w,lens=view(i,f);dist=w*lens/36;offset=V(direction).normalized()*dist
  pose(o,f,V(aim)+offset,(-offset).to_track_quat('-Z','Y').to_euler())
  d.lens=lens;d.dof.focus_distance=dist-.27;d.dof.keyframe_insert(data_path='focus_distance',frame=f)
s.render.engine='CYCLES';s.cycles.samples=48;s.cycles.max_bounces=4;s.cycles.use_denoising=True;s.cycles.use_adaptive_sampling=False;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_use_gpu=True;s.cycles.device='GPU';s.render.use_persistent_data=True
s.frame_set(1)
for screen in b.data.screens:
 for ar in screen.areas:
  if ar.type=='VIEW_3D':
   ar.spaces.active.region_3d.view_perspective='CAMERA';ar.spaces.active.overlay.show_overlays=False;ar.spaces.active.shading.color_type='MATERIAL'
for screen in b.data.screens:
 for area in screen.areas:
  for sp in area.spaces:
   if sp.type=='FILE_BROWSER' and sp.params:
    sp.params.directory=b'//'+b'_'*220
    sp.params.directory=b'//'
b.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
print('Saved',len(s.objects),flush=True)

