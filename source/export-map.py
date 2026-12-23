import gzip
import math,json,xml.etree.ElementTree as ET
from shapely.geometry import LineString,Polygon,Point,box
from shapely.ops import unary_union
r=ET.parse(gzip.open('osm-input.xml.gz', 'rb')).getroot(); tag=lambda e:{t.get('k'):t.get('v') for t in e.findall('tag')}
a0,b0=32.079728,34.773839; meter=111195; xmeter=meter*math.cos(math.radians(a0)); project=lambda a,b:((float(b)-b0)*xmeter,(a0-float(a))*meter)
ns={n.get('id'):(project(n.get('lat'),n.get('lon')),tag(n)) for n in r.findall('node')}
def xy(p):return [round(p[0],2),round(p[1],2)]
def get_polys(g):
 if g.is_empty:return []
 if g.geom_type=='Polygon':return [[list(map(xy,list(g.exterior.coords)[:-1])),*[list(map(xy,list(h.coords)[:-1])) for h in g.interiors]]]
 return sum([get_polys(x) for x in g.geoms if x.geom_type in ('Polygon','MultiPolygon')],[]) if hasattr(g,'geoms') else []
world=box(-112,-108,112,110); clip=world.buffer(10)
road_ids={204396768:6.55,229938809:6.38,229938810:5.1,229938812:7.65,24637620:3.15,30779615:2.95,35160252:3.2,35169708:2.8}
primary={204396768,229938809,229938810,229938812}
roads=[]; hulls=[]; bld=[]; paths=[]
for w in r.findall('way'):
 t=tag(w); ident=int(w.get('id')); coords=[ns[j.get('ref')][0] for j in w.findall('nd') if j.get('ref') in ns]
 if len(coords)<2:continue
 if ident in road_ids:
  ll=LineString(coords); h=road_ids[ident]; clipped=ll.intersection(clip);
  # Estimate the single-lane west leg curb offsets separately so its
  # south sidewalk fits between the road and the theatre footprint.
  if ident==229938810: hulls.extend([clipped.buffer(4.58,single_sided=True,join_style='round'),clipped.buffer(-1.62,single_sided=True,join_style='round')]);
  else: hulls.append(clipped.buffer(h,join_style='round',cap_style='flat'));
  roads.append(dict(id=ident,pts=list(map(xy,coords)),w=h,main=ident in primary)); continue
 if t.get('highway')=='cycleway' and LineString(coords).intersects(clip):paths.append(dict(id=ident,pts=list(map(xy,coords))))
 if coords[0]==coords[-1] and len(coords)>3 and ('building' in t or 'building:part' in t):
  p=Polygon(coords).buffer(0); typ=t.get('building'); part='building:part' in t
  if p.area<9 or not p.intersects(clip):continue
  lvl=t.get('building:levels'); h=t.get('height');
  try:lvl=float(lvl)
  except:lvl=None
  try:h=float(h)
  except:h=None
  if part and ident!=321121819 and not lvl:continue
  bld.append(dict(id=ident,pts=list(map(xy,coords[:-1])),lvl=lvl,ht=h,typ=typ,part=part))
g=unary_union(hulls).buffer(1.55,quad_segs=8,join_style='round').buffer(-1.55,quad_segs=8,join_style='round')
road=g.intersection(world); walk=g.buffer(3.9,join_style='round').intersection(world).difference(road).simplify(.04)
points=[]
for node,(p,tags) in ns.items():
 if not clip.contains(Point(p)):continue
 if tags.get('highway') in ['crossing','traffic_signals'] or tags.get('footway')=='crossing':points.append(dict(id=node,p=xy(p),typ=tags.get('highway') or tags.get('footway')))
data=dict(origin=[a0,b0],bounds=[-112,-108,112,110],road=get_polys(road.simplify(.03)),walk=get_polys(walk),buildings=bld,roads=roads,cycle=paths,points=points)
open('../docs/osm-scene.json','w').write(json.dumps(data,separators=(',',':')))
print(f'{len(bld)} buildings and building parts, {len(roads)} roads, crossings {points}')
