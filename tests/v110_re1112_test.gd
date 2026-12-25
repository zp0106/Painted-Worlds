extends SceneTree
var failures:=0
var checks:=0
func check(n:String, ok:bool):
 checks+=1
 if not ok:
  failures+=1
  print("FAIL ",n)
 else:print("PASS ",n)
func perms(a:Array)->Array:
 if a.is_empty():return [[]]
 var out:Array=[]
 for j:int in a.size():
  var b:Array=a.duplicate()
  var v:Variant=b.pop_at(j)
  for row:Array in perms(b):out.append([v]+row)
 return out
func _initialize():call_deferred("_run")
func _run():
 var m:Script=load("res://core/puzzles_1112.gd")
 check("initial postmark not complete",not m.check("postmark",m.initial("postmark")))
 check("postmark solved order and orientation",m.check("postmark",{"pieces":[0,1,2,3],"turns":[0,0,0,0]}))
 check("rotated paper rejects",not m.check("postmark",{"pieces":[0,1,2,3],"turns":[0,1,0,0]}))
 check("wrong arrangement rejects",not m.check("postmark",{"pieces":[0,2,1,3],"turns":[0,0,0,0]}))
 check("forged duplicate piece rejects",not m.check("postmark",{"pieces":[0,0,2,3],"turns":[0,0,0,0]}))
 check("malformed state safe",not m.check("postmark",{"pieces":[]}))
 var post_count:=0
 for a:Array in perms([0,1,2,3]):
  for code:int in 256:
   var angles:Array=[code&3,(code>>2)&3,(code>>4)&3,(code>>6)&3]
   if m.check("postmark",{"pieces":a,"turns":angles}):post_count+=1
 check("four equivalent complete orientations among 6144 layouts",post_count==4)
 check("initial ledger is incomplete",not m.check("ledger",m.initial("ledger")))
 check("date and time inferred",m.check("ledger",{"dates":[23,24,25],"times":[19,21,7]}))
 check("same dates but wrong dinner time reject",not m.check("ledger",{"dates":[23,24,25],"times":[17,19,7]}))
 check("right times wrong dates reject",not m.check("ledger",{"dates":[24,23,25],"times":[19,21,7]}))
 check("duplicates rejected",not m.check("ledger",{"dates":[23,24,25],"times":[19,19,7]}))
 var led_count:=0
 for dates:Array in perms([23,24,25]):
  for t0:int in [7,17,19,21]:
   for t1:int in [7,17,19,21]:
    for t2:int in [7,17,19,21]:
     if m.check("ledger",{"dates":dates,"times":[t0,t1,t2]}):led_count+=1
 check("unique ledger across 384 assignments",led_count==1)
 for id:String in ["postmark","ledger"]:
  check("solution helper accepted "+id,m.check(id,m.solution(id)))
 check("unknown puzzle cannot complete",not m.check("unknown",{}))
 var u:Control=load("res://ui/puzzles_1112.gd").new()
 root.add_child(u)
 var mutations:Array=[]
 var completions:Array=[]
 u.changed.connect(func(id:String,p:Dictionary):mutations.append([id,p.duplicate(true)]))
 u.completed.connect(func(id:String,p:Dictionary):completions.append([id,p.duplicate(true)]))
 u.setup("postmark",Vector2(1000,560),m.initial("postmark"),{})
 u.submit()
 check("postmark UI does not emit completion for scramble",completions.is_empty())
 u.choose_post_slot(0);u.choose_post_slot(1)
 check("physical swap preserves moved piece angles",mutations.size()==1 and mutations[0][1].pieces==[0,2,3,1] and mutations[0][1].turns==[1,0,0,0])
 u.choose_post_slot(0);u.rotate_post(-1)
 check("rotation persisted after input",mutations.size()==2 and mutations[1][1].turns[0]==0)
 u.setup("postmark",Vector2(1000,560),m.solution("postmark"),{})
 u.submit()
 check("postmark valid emits completion once",completions.size()==1 and m.check("postmark",completions[0][1]))
 u.submit()
 check("postmark cannot emit completion twice",completions.size()==1)
 u.setup("ledger",Vector2(1000,560),m.initial("ledger"),{})
 u.assign_ledger(0,"dates",23);u.assign_ledger(0,"times",17)
 u.submit()
 check("ledger records mutations without grading cells",mutations.size()==4 and mutations[3][1].times[0]==17 and completions.size()==1)
 u.setup("ledger",Vector2(1000,560),m.solution("ledger"),{})
 u.submit()
 check("ledger valid emits only full solution",completions.size()==2 and m.check("ledger",completions[1][1]))
 u.queue_free()
 print("V110_RE1112_TEST_RESULT ",checks-failures,"/",checks)
 quit(0 if failures==0 else 1)
