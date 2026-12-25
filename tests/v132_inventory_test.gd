extends SceneTree
const I=preload("res://ui/inventory_view.gd")
const C=preload("res://ui/combination_view.gd")
const S=preload("res://core/story_state.gd")
var fails=0
func _initialize():call_deferred("run")
func check(ok:bool,name:String):
 print("PASS " if ok else "FAIL ",name)
 if not ok:fails+=1
func switches(n:Node)->Array:
 var result:Array=[]
 for child in n.get_children():
  if child is Button:result.append(child)
  result.append_array(switches(child))
 return result
func get_button(n:Node,id:String)->Button:
 for b in switches(n):
  if b.name==id:return b
 return null
func run():
 var state=S.new();state.setup("res://content/mvp.json")
 state.inventory=["letter","key","glass","card","old_photo","repair_key","lamp_lens","brass_ring","mirror_plate","optical_reflector"]
 var inv=I.new();root.add_child(inv)
 var modal=Control.new();root.add_child(modal)
 inv.sync(state.inventory,"",state.data.items,Vector2.ZERO,[])
 var picked=[];inv.choose.connect(func(id):picked.append(id))
 inv.populate(modal,Vector2(1000,560))
 var a=get_button(modal,"item_letter");check(a!=null,"visible grid card named for item")
 var nxt=get_button(modal,"page_next");check(nxt!=null,"inventory has explicit pagination")
 if nxt:
  nxt.pressed.emit()
  var b=get_button(modal,"item_optical_reflector");check(b!=null,"page two exposes tenth item")
  if b:b.pressed.emit()
 check(picked==["optical_reflector"],"off-first-page inventory item selected without horizontal scrolling")
 var combo=C.new();root.add_child(combo);combo.setup(state,Vector2(1000,560))
 var next_comb=get_button(combo,"page_next");check(next_comb!=null,"combination also has pagination")
 if next_comb:
  next_comb.pressed.emit()
  var b=get_button(combo,"item_optical_reflector")
  check(b!=null,"combination tenth item accessible")
  if b:b.pressed.emit()
  var previous=get_button(combo,"page_prev")
  if previous:previous.pressed.emit()
  var c=get_button(combo,"item_letter")
  if c:c.pressed.emit()
 check(combo.picked==["optical_reflector","letter"],"selection persists across pages")
 quit(fails)
