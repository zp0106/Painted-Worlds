extends RefCounted
# The original photo_left.svg seam and complementary photo_right.svg seam.
# Decoy edges do not match the geometry; rotated pieces do not present their left edge.
const LEFT=[122,115,127,116,124,111,123]
const EDGES=[[115,127,116,124,111,123,122],[122,115,127,116,124,111,123],[122,129,113,124,111,129,123]]
static func initial(_id:String)->Dictionary:return {"piece":0,"turn":1}
static func solution(_id:String)->Dictionary:return {"piece":1,"turn":0}
static func valid(p:Dictionary)->bool:
 for k in ["piece","turn"]:
  var v=p.get(k,-1)
  if typeof(v) not in [TYPE_INT,TYPE_FLOAT] or v!=int(v) or v<0 or v>=(3 if k=="piece" else 4):return false
 return true
static func check(_id:String,p:Dictionary)->bool:
 if not valid(p) or int(p.turn)!=0:return false
 return EDGES[int(p.piece)]==LEFT
