extends RefCounted
## Reconstruct the continuous walking direction of two physical sets of shoes.
## Eight recorded alternatives, four distinct cards and their orientation.
const STAGES=["画框入口","风车坡道","木桥对岸","小屋田埂"]
const FACTS=["入口泥土：宽鞋后跟缺角、浅鞋前端内斜；向麦田。","坡道粉土：两人并排绕过风车，沿坡向前。","桥后湿泥：相同鞋底重新出现，朝小屋。","田埂泥地：两个脚印边缘固定，围栏斜影会动。"]
# Each strip is a possible trace reconstruction, not an extra physical object.
const CARDS=[
 ["湿泥","缺角宽鞋","内斜浅鞋",0],
 ["坡地","整块宽跟","浅鞋外斜",0],
 ["入口泥","缺角宽鞋","内斜浅鞋",0],
 ["田埂","细长斜影","无鞋底纹",0],
 ["湿泥","整块宽跟","内斜浅鞋",0],
 ["坡地","缺角宽鞋","内斜浅鞋",1],
 ["入口泥","整块宽跟","浅鞋外斜",1],
 ["田埂","缺角宽鞋","内斜浅鞋",1],
]
const ORDER=[2,5,0,7]
const TURNS=[0,1,0,1]
static func initial(id:String)->Dictionary:
 return {"order":[-1,-1,-1,-1],"turns":[0,0,0,0]} if id=="trail_deduction" else {}
static func solution(id:String)->Dictionary:
 return {"order":ORDER.duplicate(),"turns":TURNS.duplicate()} if id=="trail_deduction" else {}
static func valid(p:Dictionary)->bool:
 var order=p.get("order");var turns=p.get("turns")
 if not order is Array or not turns is Array or order.size()!=4 or turns.size()!=4:return false
 var seen=[]
 for i in 4:
  var c=order[i];var t=turns[i]
  if typeof(c) not in [TYPE_FLOAT,TYPE_INT] or int(c)!=c or c< -1 or c>=CARDS.size():return false
  if typeof(t) not in [TYPE_FLOAT,TYPE_INT] or int(t)!=t or t<0 or t>1:return false
  if c>=0:
   if seen.has(int(c)):return false
   seen.append(int(c))
 return true
static func check(id:String,p:Dictionary)->bool:
 if id!="trail_deduction" or not valid(p):return false
 for i in 4:
  if int(p.order[i])!=ORDER[i] or int(p.turns[i])!=TURNS[i]:return false
 return true
static func place(p:Dictionary,slot:int,card:int)->Dictionary:
 var q=p.duplicate(true)
 if not valid(p) or slot<0 or slot>=4 or card<0 or card>=CARDS.size():return q
 var previous=q.order.find(card)
 if previous>=0:q.order[previous]=-1;q.turns[previous]=0
 q.order[slot]=card;q.turns[slot]=0
 return q
static func flip(p:Dictionary,slot:int)->Dictionary:
 var q=p.duplicate(true)
 if valid(p) and slot>=0 and slot<4 and q.order[slot]>=0:q.turns[slot]=1-int(q.turns[slot])
 return q
