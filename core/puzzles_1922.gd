extends RefCounted
## Evidence corroboration and a two-point projected frame mark; no timed input.
const CLAIMS=[
 ["门口是谁","门响并不是丈夫归来，而是院方有人送来消息。"],
 ["来信以后","这户人家往后的日子只剩一个人。"]
]
const EVIDENCE={
 "seal":["公函封口","旧病院的院印，地址与雨夜封套吻合。"],
 "print":["门槛水痕","陌生单人湿鞋印；并非田埂上宽底缺角的鞋。"],
 "grain":["购粮记录","二十四日晚来信，二十五日晨只购一份粮。"],
 "cup":["空置的第二套","另一只杯子只有旧茶渍，大雨衣积着灰。"],
 "photo":["较早的照片","十月廿三，两人曾在同一张桌前。"],
 "fragment":["受潮的残字","送别、已确认、勿待；没有写寄信人的姓名。"]
}
const EXPECT=[["seal","print"],["grain","cup"]]
const SLIDES=[-2,-1,0,1,2]
const ANGLES=[-40,-20,0,20,40]
const TARGET_POINTS=[Vector2(368.0,315.0),Vector2(413.105,298.583)]
static func initial(id:String)->Dictionary:
 if id=="truth":return {"assignments":[[],[]],"claim":0}
 if id=="exitlight":return {"slide":0,"angle":4}
 return {}
static func solution(id:String)->Dictionary:
 if id=="truth":return {"assignments":[["seal","print"],["grain","cup"]],"claim":0}
 if id=="exitlight":return {"slide":3,"angle":1}
 return {}
static func valid_index(p:Dictionary,k:String,n:int)->int:
 var v=p.get(k,-1)
 if typeof(v) not in [TYPE_INT,TYPE_FLOAT] or v!=int(v):return -1
 return int(v) if v>=0 and v<n else -1
static func valid_truth(p:Dictionary)->bool:
 var a=p.get("assignments",[])
 if not a is Array or a.size()!=2:return false
 var used:Array=[]
 for j in 2:
  if not a[j] is Array or a[j].size()>2:return false
  for e in a[j]:
   if not e is String or not EVIDENCE.has(e) or used.has(e):return false
   used.append(e)
 return valid_index(p,"claim",2)>=0
static func plate_center(p:Dictionary)->Vector2:
 var i=valid_index(p,"slide",5)
 return Vector2(238+float(SLIDES[i])*28.0,137) if i>=0 else Vector2(-1,-1)
static func plate_points(p:Dictionary)->PackedVector2Array:
 var k=valid_index(p,"angle",5);var c=plate_center(p)
 if k<0 or c.x<0:return PackedVector2Array()
 var half=Vector2(24,0).rotated(deg_to_rad(float(ANGLES[k])))
 return PackedVector2Array([c-half,c+half])
static func projection(p:Dictionary)->PackedVector2Array:
 # Two rays of the same directional light pass through a marked glass plate.
 # Its visible real-plane projection is translated by the fixed depth displacement.
 var q=plate_points(p)
 if q.size()!=2:return PackedVector2Array()
 return PackedVector2Array([q[0]+Vector2(124.5525,169.7915),q[1]+Vector2(124.5525,169.7915)])
static func check(id:String,p:Dictionary)->bool:
 if id=="truth":
  if not valid_truth(p):return false
  for j in 2:
   if p.assignments[j].size()!=2:return false
   for e in p.assignments[j]:
    if not EXPECT[j].has(e):return false
  return true
 if id=="exitlight":
  var q=projection(p)
  if q.size()!=2:return false
  return q[0].distance_to(TARGET_POINTS[0])<1.2 and q[1].distance_to(TARGET_POINTS[1])<1.2
 return false
static func mutate(id:String,p:Dictionary,key:String,delta:int)->Dictionary:
 var nxt=p.duplicate(true)
 if id=="exitlight" and key in ["slide","angle"]:
  nxt[key]=clampi(int(nxt.get(key,0))+delta,0,4)
 return nxt
