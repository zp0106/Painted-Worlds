extends RefCounted
## Independent puzzle states for the postal cabinet and ledger.
## Piece IDs follow original paper's NW, NE, SW, SE polygon seams (see SVG assets).
## Ledger rows: two-person dinner, letter received, single-person purchase.
## Dates are day of October; times whole hours on a 24-hour clock.
const POSTMARK:="postmark"
const LEDGER:="ledger"
const DAYS:=[23,24,25]
const HOURS:=[7,17,19,21]

static func initial(id:String)->Dictionary:
 if id==POSTMARK:return {"pieces":[2,0,3,1],"turns":[0,1,0,0]}
 if id==LEDGER:return {"dates":[0,0,0],"times":[0,0,0]}
 return {}

static func solution(id:String)->Dictionary:
 if id==POSTMARK:return {"pieces":[0,1,2,3],"turns":[0,0,0,0]}
 if id==LEDGER:return {"dates":[23,24,25],"times":[19,21,7]}
 return {}

## The JSON save roundtrip may turn integers into real numbers; only exact whole
## values from the permitted set are accepted. Incomplete ledger rows are legal
## local progress, never valid submissions.
static func _whole_from(v:Variant,allowed:Array)->bool:
 if typeof(v)!=TYPE_INT and typeof(v)!=TYPE_FLOAT:return false
 if float(int(v))!=float(v):return false
 return allowed.has(int(v))

static func valid_progress(id:String,p:Dictionary)->bool:
 if id==POSTMARK:
  var pieces:Variant=p.get("pieces")
  var turns:Variant=p.get("turns")
  if not pieces is Array or not turns is Array:return false
  if pieces.size()!=4 or turns.size()!=4:return false
  var used:Array=[]
  for i:int in 4:
   if not _whole_from(pieces[i],[0,1,2,3]) or not _whole_from(turns[i],[0,1,2,3]):return false
   if used.has(int(pieces[i])):return false
   used.append(int(pieces[i]))
  return true
 if id==LEDGER:
  var ds:Variant=p.get("dates")
  var ts:Variant=p.get("times")
  if not ds is Array or not ts is Array:return false
  if ds.size()!=3 or ts.size()!=3:return false
  for i:int in 3:
   if not _whole_from(ds[i],[0,23,24,25]) or not _whole_from(ts[i],[0,7,17,19,21]):return false
  return true
 return false

static func check(id:String,p:Dictionary)->bool:
 if not valid_progress(id,p):return false
 if id==POSTMARK:
  # The whole sheet may be turned; seams and ink must rotate together.
  var permutations=[[0,1,2,3],[2,0,3,1],[3,2,1,0],[1,3,0,2]]
  for rotation:int in 4:
   var matches=true
   for i:int in 4:
    if int(p.pieces[i])!=permutations[rotation][i] or int(p.turns[i])!=rotation:matches=false
   if matches:return true
  return false
 var dates:Array=p.dates
 var times:Array=p.times
 for v:Variant in dates:
  if int(v)==0:return false
 for v:Variant in times:
  if int(v)==0:return false
 if int(dates[0])==int(dates[1]) or int(dates[0])==int(dates[2]) or int(dates[1])==int(dates[2]):return false
 if int(times[0])==int(times[1]) or int(times[0])==int(times[2]) or int(times[1])==int(times[2]):return false
 # Clue constraints, not individually graded:
 # postmark identifies the letter date; dinner was earlier; purchase next morning.
 if int(dates[1])!=24:return false
 if int(dates[0])>=int(dates[1]) or int(dates[2])!=int(dates[1])+1:return false
 # The morning market closes before noon. Normal dinner is after 17:00 work end.
 if int(times[2])>=12 or int(times[0])<=17:return false
 # On the letter night she lit the candle at the previous dinner's clock time;
 # two one-hour wax marks had elapsed when it arrived.
 if int(times[1])!=int(times[0])+2:return false
 return true
