extends SceneTree
const M=preload("res://core/puzzles_trail132.gd")
const V=preload("res://ui/puzzles_trail132.gd")
var fails=0
func _initialize():call_deferred("run")
func check(ok:bool,label:String):
 print("PASS " if ok else "FAIL ",label)
 if not ok:fails+=1
func run():
 var accepted=0
 for a in 8:
  for b in 8:
   for c in 8:
    for d in 8:
     if [a,b,c,d].size()!=4 or a==b or a==c or a==d or b==c or b==d or c==d:continue
     for mask in 16:
      if M.check("trail_deduction",{"order":[a,b,c,d],"turns":[mask&1,(mask>>1)&1,(mask>>2)&1,(mask>>3)&1]}):accepted+=1
 check(accepted==1,"one continuous valid route among 26880 distinct placements and orientations")
 var view=V.new();root.add_child(view);view.setup("trail_deduction",Vector2(1212,560),M.initial("trail_deduction"),{})
 var successes=[];view.completed.connect(func(id,p):successes.append(p))
 view._pick(1);view._place(0);view._submit()
 check(successes.is_empty(),"wrong trace cannot be accepted")
 var sol=M.solution("trail_deduction")
 for i in 4:
  view._pick(sol.order[i]);view._place(i)
  if sol.turns[i]==1:view._flip(i)
 view._submit()
 check(successes.size()==1 and M.check("trail_deduction",successes[0]),"actual pick/place/turn interface validates correct reconstruction")
 view.queue_free();quit(fails)
