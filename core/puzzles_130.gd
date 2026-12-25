extends RefCounted
## Two short scene-specific reasoning exercises, using the actual story's evidence.
## Choices are validated together, not one answer at a time.
const CASES={
 "deposit_deduction":{
  "title":"寄存簿 · 谁留下的东西",
  "facts":["委托信没有署名；蜡印左缘缺了一角。","玛拉：寄存物只交给印记相符的人，不凭姓名。","柜上记录：左缺月牙＝秋日匿名寄存；右缺月牙＝署名寄存；六芒星＝另一份匿名寄存。"],
  "questions":[["哪一组登记与来信对应？",["右缺月牙","六芒星","左缺月牙"]],["为什么不能只看是否匿名？",["匿名记录不止一条","所有记录都有署名","印记方向没有区别"]]],
  "answer":[2,0],"feedback":"还不能同时吻合印记和寄存方式。"
 },
 "trail_deduction":{
  "title":"田埂 · 两个人的足迹",
  "facts":["画框至风车：深鞋印后跟缺一角，另一双鞋印浅、前端向内。","风车维修页：雨停后沿木桥回家，晚饭别凉了。","桥后的泥痕边缘不动；围栏斜影随枝叶晃动，并与木栏相接。"],
  "questions":[["哪组痕迹与画框边的鞋底吻合？",["完整鞋跟＋向外的浅印","缺角鞋跟＋向内的浅印","缺角鞋跟＋反向的浅印"]],["什么证据支持他们当时是往家走？",["月亮照向同一方向","木栏投下完整的长影","维修页与足尖朝小屋一致"]]],
  "answer":[1,2],"feedback":"判断必须同时符合鞋印形状、方向与维修页。"
 }
}
static func initial(id:String)->Dictionary:
 return {"choices":[-1,-1]} if CASES.has(id) else {}
static func solution(id:String)->Dictionary:
 return {"choices":CASES[id].answer.duplicate()} if CASES.has(id) else {}
static func valid(id:String,p:Dictionary)->bool:
 if not CASES.has(id):return false
 var a=p.get("choices")
 if not a is Array or a.size()!=2:return false
 for v in a:
  if typeof(v) not in [TYPE_INT,TYPE_FLOAT] or int(v)!=v or v< -1 or v>2:return false
 return true
static func check(id:String,p:Dictionary)->bool:
 if not valid(id,p):return false
 for i in range(2):
  if int(p.choices[i])!=int(CASES[id].answer[i]):return false
 return true
static func change(id:String,p:Dictionary,row:int,index:int)->Dictionary:
 var q=p.duplicate(true)
 if valid(id,p) and row in [0,1] and index>=0 and index<=2:q.choices[row]=index
 return q
