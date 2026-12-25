extends SceneTree
const S=preload("res://core/story_state.gd")
const GM=preload("res://core/gm_fixture.gd")
const M=preload("res://core/puzzles_1112.gd")
var fails=0
func _initialize():call_deferred("run")
func check(ok:bool, msg:String):
 print("PASS " if ok else "FAIL ",msg)
 if not ok:fails+=1
func run():
 var s=S.new();s.setup("res://content/mvp.json")
 var g=GM.new();var e=g.build(s.data)
 check(e.size()==42 and g.failure.is_empty(),"full route "+g.failure)
 for i in 4:
  var perms=[[0,1,2,3],[2,0,3,1],[3,2,1,0],[1,3,0,2]]
  check(M.check("postmark",{"pieces":perms[i],"turns":[i,i,i,i]}),"complete postmark rotation "+str(i))
 check(not M.check("postmark",{"pieces":[1,0,2,3],"turns":[0,0,0,0]}),"disconnected pieces rejected")
 s.restore(e.cabinet);s.act("ledger")
 var model=preload("res://core/puzzles_130.gd")
 check(s.complete_puzzle("deposit_deduction",model.solution("deposit_deduction")).ok,"cabinet unlock")
 check(not s.has_item("key") and not s.has_item("card") and not s.has_item("glass"),"no automatic cabinet grants")
 check(not s.act("street").ok,"uncollected cabinet contents")
 check(s.act("take_card").ok and s.has_item("card"),"explicit card pickup")
 check(s.act("take_key").ok and s.has_item("key"),"explicit key pickup")
 check(s.act("take_glass").ok and s.has_item("glass"),"explicit glass pickup")
 check(not s.combine_pair("card","glass").ok,"unseen card back blocks combination")
 s.inspect_item("card","back");check(s.combine_pair("card","glass").ok,"card back enables meaningful combo")
 check(s.act("street").ok and not s.flags.has("signs"),"door numbers must be revealed")
 s.select("glass");check(s.act("lamp_post").ok and s.flags.has("signs"),"glass reveals lamp numbers")
 if e.has("c1_hiddenroom"):
  s.restore(e.c1_hiddenroom);s.act("hidden_curtain");s.combine_pair("wet_notice","blotter");s.act("hidden_matches");s.select("matchbox");s.act("hidden_lamp")
  check(not s.act("hidden_lamp").text.contains("没有燃烧"),"lit lamp observation reflects status")
  s.select("dry_notice");check(s.act("hidden_lamp").ok and s.flags.has("c1_words_found"),"user screenshot route: selected dry letter on lit lamp")
  check(s.act("truth").get("kind","")=="puzzle","blocked route now continues")
 var old=s.snapshot();old.rules_version="1.3";old.scene="c1_hiddenroom";old.inventory=["letter","old_photo","dry_notice"];old.archived=["glass","blotter","wet_notice","matchbox"];old.flags=["c1_curtain_open","c1_lamp_lit","c1_notice_dried","c1_rain_letter","c1_rain_print","c1_timetable_proven","c1_photo_matched","ring_found"]
 check(s.restore(old),"existing blocked V1.3 save survives migration")
 s.select("dry_notice");check(s.act("hidden_lamp").ok and s.flags.has("c1_words_found") and s.act("truth").get("kind","")=="puzzle","old stuck checkpoint immediately resumes to evidence")
 var physical_count=0
 for sid in s.data.scenes:
  for h in s.data.scenes[sid].hotspots:
   if h.get("gain",[]).is_empty():continue
   check(not h.has("puzzle_id") and not h.has("check_mechanism") and not h.has("goto"),"no implicit scene puzzle award: "+sid+"/"+h.id)
   if str(h.id).begins_with("take_"):
    physical_count+=1
    check(h.gain.size()==1 and h.has("visible_when") and h.has("visible_unless") and s.data.scenes[sid].get("props",[]).any(func(p):return p.item==h.gain[0] and p.rect==h.rect),"visible single item matches pickup zone "+h.id)
 check(physical_count==13,"13 distinct explicit pickups")
 quit(fails)
