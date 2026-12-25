extends Control
const State=preload("res://core/story_state.gd")
const PuzzleRegistry=preload("res://core/puzzle_registry.gd")
const GMFixture=preload("res://core/gm_fixture.gd")
const GMPanel=preload("res://ui/gm_panel.gd")
const SaveStore=preload("res://core/save_store.gd")
const P=preload("res://ui/palette.gd")
const Inventory=preload("res://ui/inventory_view.gd")
const Effects=preload("res://ui/scene_effects.gd")
const Npc=preload("res://ui/npc_performance.gd")
const Audio=preload("res://core/audio_library.gd")
const Layout=preload("res://ui/layout_policy.gd")
const Combine=preload("res://ui/combination_view.gd")
const Transition=preload("res://ui/scene_transition.gd")
const ChapterTitle=preload("res://ui/chapter_title.gd")
const Mechanisms=preload("res://ui/mechanism_view.gd")
const Notes=preload("res://ui/notebook.gd")
const Inspector=preload("res://ui/item_inspector.gd")
const SafeView=preload("res://ui/safe_view.gd")
const TitleScreen=preload("res://ui/title_screen.gd")
const SceneHitbox=preload("res://ui/scene_hitbox.gd")
const ClickFeedback=preload("res://ui/click_feedback.gd")
const BASE=Vector2(1000,560)
var state=State.new()
var scene_layer:Control
var art:TextureRect
var surround:Array=[]
var effects:Control
var npc:Control
var mechanism_layer:Control
var audio:Node
var safe:Dictionary={}
var marks:Control
var hotspots:Control
var click_feedback:Control
var exit_screen:Control
var hud:Control
var tray:Control
var notice_panel:Panel
var notice_label:Label
var modal:Control
var active_puzzle_id:=""
var busy:=false
var hints:=false
var current_notice:=""
var notice_seq:=0
var scene_origin:=Vector2.ZERO
var scene_scale:=1.0
var title_screen:Control
var has_save:=false
var gm_active:=false
var gm_free:=true
var gm_normal_state
var gm_normal_has_save:=false
var gm_fixture
var gm_entrances:Dictionary={}
var gm_solved:Dictionary={}
# Every save call is routed here, including combination/inspection callbacks.
# GM mode is session-only and cannot touch the production save path.
func _persist()->bool:
	return true if gm_active else SaveStore.save(state)

func _ready():
	var t=Theme.new();t.default_font=load("res://font/NotoSerifSC_subset.otf");t.default_font.fallbacks=[load("res://font/V091_extra.otf")];t.default_font_size=23;theme=t
	state.setup("res://content/mvp.json")
	has_save=SaveStore.load_into(state)
	audio=Audio.new();add_child(audio);audio.setup(state.data.get("audio",{}))
	# The expanded canvas preserves the original art geometry. Reflected outer art
	# fills additional aspect-ratio space while all puzzle objects remain in frame.
	for i in 8:
		var r=P.texture(self,null,Vector2.ZERO,BASE);r.stretch_mode=TextureRect.STRETCH_SCALE;surround.append(r)
	scene_layer=Control.new();scene_layer.size=BASE;scene_layer.mouse_filter=Control.MOUSE_FILTER_IGNORE;add_child(scene_layer)
	art=P.texture(scene_layer,null,Vector2.ZERO,BASE);art.stretch_mode=TextureRect.STRETCH_SCALE
	effects=Effects.new();effects.size=BASE;effects.mouse_filter=Control.MOUSE_FILTER_IGNORE;scene_layer.add_child(effects)
	npc=Npc.new();npc.size=BASE;npc.mouse_filter=Control.MOUSE_FILTER_IGNORE;scene_layer.add_child(npc)
	marks=Control.new();marks.mouse_filter=Control.MOUSE_FILTER_IGNORE;scene_layer.add_child(marks)
	mechanism_layer=Mechanisms.new();mechanism_layer.size=BASE;mechanism_layer.mouse_filter=Control.MOUSE_FILTER_IGNORE;scene_layer.add_child(mechanism_layer)
	# Visible collectibles must sit above the opened compartment artwork.
	scene_layer.move_child(marks,mechanism_layer.get_index())
	hotspots=Control.new();hotspots.size=BASE;hotspots.mouse_filter=Control.MOUSE_FILTER_IGNORE;scene_layer.add_child(hotspots)
	click_feedback=ClickFeedback.new();click_feedback.size=BASE;scene_layer.add_child(click_feedback)
	hud=Control.new();hud.mouse_filter=Control.MOUSE_FILTER_IGNORE;add_child(hud)
	tray=Inventory.new();tray.mouse_filter=Control.MOUSE_FILTER_IGNORE;add_child(tray)
	tray.choose.connect(_select);tray.inspect.connect(_inspect);tray.open_requested.connect(_bag);tray.close_requested.connect(_close_modal);tray.journal_requested.connect(_notebook);tray.combine_requested.connect(_combine)
	notice_panel=P.panel(self,Vector2.ZERO,Vector2(690,75),Color("#14212bed"),Color("#9c80554d"))
	notice_label=P.label(notice_panel,"",Vector2(17,4),Vector2(656,66),23)
	notice_label.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	notice_label.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	resized.connect(_layout)
	_render()
	if state.flags.has("complete") and state.scene=="painting": _say("画中的声音仍在等待。",false)
	else: _say(state.notice,false)
	_show_title()
func _show_title():
	if gm_active:_gm_restore_normal()
	_close_modal();notice_panel.hide();npc.stop()
	if is_instance_valid(title_screen):title_screen.queue_free()
	title_screen=TitleScreen.new();add_child(title_screen);title_screen.setup(size,has_save,SafeView.read(size))
	title_screen.begin_new.connect(_new_game)
	title_screen.resume.connect(_resume_game)
	title_screen.options.connect(_title_settings)
	title_screen.exit_requested.connect(_exit_game)
	title_screen.gm_requested.connect(_gm_activate)
func _new_game():
	if busy or gm_active:return
	if has_save:
		var d=ConfirmationDialog.new();d.title="开始新游戏";d.dialog_text="覆盖现有存档，从车站重新开始？";d.ok_button_text="开始新游戏";d.cancel_button_text="取消";add_child(d)
		d.confirmed.connect(func():d.queue_free();_start_game())
		d.canceled.connect(d.queue_free);d.popup_centered()
	else:_start_game()
func _start_game():
	state.reset();has_save=_persist();_enter_game(true)
func _resume_game():
	if busy or gm_active:return
	if has_save:_enter_game(false)
func _enter_game(fresh:bool):
	if busy:return
	busy=true;audio.activate(state.chapter());_close_modal();_render()
	notice_panel.hide()
	if not fresh:
		ChapterTitle.migrate_resume(state)
		# Persist canonical scene and migrated flags before the player takes another action.
		has_save=_persist() or has_save
	var cover=title_screen;title_screen=null
	if fresh:
		# The chapter heading gets its own non-interactive, cinematic card.
		ChapterTitle.mark_seen(state,state.chapter());has_save=_persist() or has_save
		var card=ChapterTitle.new();add_child(card)
		await card.present(state.chapter())
		if is_instance_valid(cover):cover.queue_free()
		var bridge=Transition.new();add_child(bridge)
		await bridge.begin(size,"深秋，列车驶入无人迎接的站台。我手里只有一封委托信。")
		card.queue_free()
		await bridge.finish()
	elif is_instance_valid(cover):
		var tw=create_tween();tw.tween_property(cover,"modulate:a",0.0,.85);await tw.finished;cover.queue_free()
	_say(state.current().get("intro",state.notice),false);busy=false
	if state.scene=="c1_realinn" and state.flags.has("c1_chapter_done"):_checkpoint()
func _title_settings():
	if busy or gm_active:return
	_close_modal();_open_modal();var at=(size-Vector2(540,305))/2
	P.panel(modal,at,Vector2(540,362 if SafeView.desktop() else 305),Color("#1b2934"),P.GOLD)
	var l=P.label(modal,"设置",at+Vector2(15,10),Vector2(510,44),27,P.GOLD);l.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	P.button(modal,"音乐："+("开" if audio.music_on else "关"),at+Vector2(25,75),Vector2(235,48)).pressed.connect(func():audio.toggle_music();_title_settings())
	P.button(modal,"音效："+("开" if audio.effects_on else "关"),at+Vector2(280,75),Vector2(235,48)).pressed.connect(func():audio.toggle_effects();_title_settings())
	P.button(modal,"全屏",at+Vector2(150,140),Vector2(240,48)).pressed.connect(func():SafeView.fullscreen())
	P.button(modal,"返回主菜单",at+Vector2(150,229),Vector2(240,48)).pressed.connect(_close_modal)
	if SafeView.desktop():P.button(modal,"退出游戏",at+Vector2(150,286),Vector2(240,48)).pressed.connect(_exit_game)
func clear(parent:Node):
	for child in parent.get_children(): parent.remove_child(child);child.queue_free()
func _layout():
	safe=SafeView.read(size)
	var fit=Layout.fit(size,BASE)
	scene_scale=fit.scale;scene_origin=fit.origin
	scene_layer.position=scene_origin
	scene_layer.scale=Vector2.ONE*scene_scale
	# Painting has an original 756×560 image centered within the logical scene;
	# extend only outside that exact rectangle, never crop or distort the art.
	var art_bounds=Rect2(scene_origin+art.position*scene_scale,art.size*scene_scale)
	var idx=0
	for y in [-1,0,1]:
		for x in [-1,0,1]:
			if x==0 and y==0:continue
			var r:TextureRect=surround[idx];idx+=1
			var left=art_bounds.position.x;var top=art_bounds.position.y
			var right=art_bounds.end.x;var bottom=art_bounds.end.y
			var dim=Vector2(left if x<0 else (art_bounds.size.x if x==0 else size.x-right),top if y<0 else (art_bounds.size.y if y==0 else size.y-bottom)).max(Vector2.ZERO)
			r.position=Vector2(0 if x<0 else (left if x==0 else right),0 if y<0 else (top if y==0 else bottom))
			r.size=dim;r.modulate=Color.WHITE
			r.visible=dim.x>0.01 and dim.y>0.01
			if not r.visible:continue
			var edge=AtlasTexture.new();edge.atlas=art.texture
			var tw=art.texture.get_width();var th=art.texture.get_height()
			edge.region=Rect2(0 if x<=0 else tw-10,0 if y<=0 else th-10,tw if x==0 else 10,th if y==0 else 10)
			r.texture=edge
			if y==0 and x!=0:
				var side:="left" if x<0 else "right"
				var variant_name=str(state.current().get("art",state.scene+".jpg")).get_basename()
				var path="res://assets/margins/"+variant_name+"-"+side+".jpg"
				if not ResourceLoader.exists(path):path="res://assets/margins/"+state.scene+"-"+side+".jpg"
				if ResourceLoader.exists(path):
					var side_tex:Texture2D=load(path)
					var crop_w=minf(side_tex.get_width(),dim.x/scene_scale)
					var crop=AtlasTexture.new();crop.atlas=side_tex
					crop.region=Rect2(side_tex.get_width()-crop_w if x<0 else 0,0,crop_w,side_tex.get_height())
					r.texture=crop
			# Peripheral extensions overlap the central art by two viewport units,
			# avoiding a dark seam caused by fractional pixel rounding. Central art
			# remains above the extensions, with its original dimensions unchanged.
			if x!=0:
				r.size.x+=2.0
				if x>0:r.position.x-=2.0
			if y!=0:
				r.size.y+=2.0
				if y>0:r.position.y-=2.0
	clear(hud)
	var hits=Layout.hotspot_rects(state.current().get("hotspots",[]),scene_origin,scene_scale)
	var bag_rect=Layout.corner(size,safe,Inventory.SIZE,hits,false)
	var settings_rect=Layout.corner(size,safe,Vector2(62,48),hits+[bag_rect],true)
	var settings=P.button(hud,"···",settings_rect.position,settings_rect.size,28)
	settings.pressed.connect(_menu);settings.tooltip_text="菜单"
	if gm_active:
		var gm_rect=Layout.corner(size,safe,Vector2(146,47),hits+[bag_rect,settings_rect],false)
		var g=P.button(hud,"GM · 选关",gm_rect.position,gm_rect.size,19)
		g.add_theme_stylebox_override("normal",P.style(Color("#5e392ddb"),Color("#ecc892")))
		g.pressed.connect(_gm_open_panel)
	tray.sync(state.inventory,state.selected,state.data.items,bag_rect.position,state.archived)
	# For the studio, keep subtitles above the color pads rather than over them.
	var notice_y=maxf(10.0,float(safe.t)+7.0) if state.scene!="painting" else size.y-92-float(safe.b)
	var chapter_landscape=state.scene in ["c1_entry","c1_fork","c1_mill","c1_bridge","c1_path","c1_house","c1_returnpath","c1_exitframe"]
	var notice_width=520.0 if state.scene=="painting" else (570.0 if chapter_landscape else 690.0)
	notice_panel.size.x=notice_width;notice_label.size.x=notice_width-34
	_fit_notice()
	if state.scene=="painting":notice_y=size.y-notice_panel.size.y-17-float(safe.b)
	var notice_x=(size.x-notice_width)/2
	if chapter_landscape:
		# Keep the moon and warm window unobstructed. The path scene's moon sits at left.
		notice_x=maxf(12.0,float(safe.get("l",0))+8.0)
		if state.scene=="c1_path":notice_x=size.x-notice_width-maxf(12.0,float(safe.get("r",0))+8.0)
	notice_panel.position=Vector2(notice_x,notice_y)
	if is_instance_valid(modal):
		var changed_size=modal.size!=size
		modal.position=Vector2.ZERO;modal.size=size
		if changed_size and not active_puzzle_id.is_empty():call_deferred("_resize_puzzle",active_puzzle_id)
	if is_instance_valid(title_screen):title_screen.setup(size,has_save,safe)
	if is_instance_valid(exit_screen):_draw_exit_screen()
func _mark_text(value:String,pos:Vector2,dim:Vector2,fs:=24):
	var l=P.label(marks,value,pos,dim,fs,Color("#332c25"));l.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER;l.vertical_alignment=VERTICAL_ALIGNMENT_CENTER;l.mouse_filter=Control.MOUSE_FILTER_IGNORE
func _mark_items():
	var cabinet=P.panel(marks,Vector2(405,178),Vector2(166,244),Color("#3a302a"),Color("#b99565"),3)
	P.panel(cabinet,Vector2(11,12),Vector2(144,219),Color("#26292b"),Color("#83644c"),2)
	P.panel(cabinet,Vector2(12,108),Vector2(142,5),Color("#96734e"),Color("#816448"),0)
	# Physical open door on hinge. Inventory objects are removed from the shelf upon pickup.
	P.panel(marks,Vector2(374,181),Vector2(32,238),Color("#72513a"),Color("#b38a5e"),3)
func _render():
	var s=state.current()
	var tex:Texture2D=load("res://art/"+str(s.get("art","station.jpg")))
	if state.scene=="painting":
		var painting=AtlasTexture.new()
		painting.atlas=tex;painting.region=Rect2(122,0,756,560)
		art.texture=painting
		art.position=Vector2(122,0);art.size=Vector2(756,560)
		art.stretch_mode=TextureRect.STRETCH_SCALE
	else:
		art.texture=tex
		art.position=Vector2.ZERO;art.size=BASE
		art.stretch_mode=TextureRect.STRETCH_SCALE
	clear(marks);clear(hotspots)
	effects.configure(state.scene,state.flags,state.sequence,s.get("guide_points",[]))
	npc.configure(s.get("npc_profiles",{}))
	mechanism_layer.configure(s,state)
	if state.scene=="cabinet" and state.flags.has("deposit"):_mark_items()
	if state.scene=="street" and state.flags.has("signs"):
		for pair in [[369,239,"11"],[581,222,"17"],[811,236,"21"]]:
			_mark_text(pair[2],Vector2(pair[0],pair[1]),Vector2(50,28),22)
	if state.scene in ["studio","c1_realstudio"]:
		if not state.flags.has("painting_ready"):
			P.panel(marks,Vector2(748,386),Vector2(49,23),Color("#765f3e"),P.GOLD,4)
		else:
			P.panel(marks,Vector2(797,394),Vector2(39,13),Color("#765f3e"),P.GOLD,4)
	# Small collectible props placed on genuine scene surfaces. The background
	# painting is untouched; only the acquired prop disappears.
	for prop in s.get("props",[]):
		if prop.has("when") and not state.flags.has(prop.when):continue
		if prop.has("unless") and state.flags.has(prop.unless):continue
		var rr:Array=prop.rect
		var icon=P.texture(marks,tray.item_icon(prop.item),Vector2(rr[0],rr[1]),Vector2(rr[2],rr[3]))
		icon.mouse_filter=Control.MOUSE_FILTER_IGNORE
	for object in s.get("hotspots",[]):
		if object.get("gain",[]).is_empty():continue
		if object.has("once") and state.flags.has(object.once):continue
		var r:Array=object.rect
		var rr=Rect2(r[0],r[1],r[2],r[3])
		for prop in s.get("props",[]):
			if prop.item==object.gain[0]:
				var pr:Array=prop.rect;rr=Rect2(pr[0],pr[1],pr[2],pr[3]);break
		var shimmer=load("res://ui/pickup_glint.gd").new()
		shimmer.position=rr.get_center()+Vector2(minf(22.,rr.size.x*.24),-minf(18.,rr.size.y*.24));shimmer.mouse_filter=Control.MOUSE_FILTER_IGNORE;marks.add_child(shimmer)
	var scene_hotspots:Array=s.get("hotspots",[]).duplicate()
	scene_hotspots.sort_custom(func(a,b):return not str(a.id).begins_with("take_") and str(b.id).begins_with("take_"))
	for object in scene_hotspots:
		if object.has("visible_when") and not state.flags.has(object.visible_when):continue
		var id:String=object.id
		var r:Array=object.rect
		var b:Button
		if object.get("nav",false) or hints:
			b=P.button(hotspots,"",Vector2(r[0],r[1]),Vector2(r[2],r[3]))
			if object.get("nav",false):
				b.text=object.get("nav_text","‹ 返回" if id.begins_with("back") else "旧街 ›")
				b.add_theme_stylebox_override("normal",P.style(Color("#405346ed") if state.flags.has(object.get("unlocked_flag","")) else Color("#302c27dc"),Color("#e3c17e") if state.flags.has(object.get("unlocked_flag","")) else Color("#b89665")))
			else:
				b.text=object.label;b.add_theme_stylebox_override("normal",P.style(Color("#182839aa"),P.GOLD))
			b.pressed.connect(_click.bind(id,Vector2(r[0]+r[2]/2.0,r[1]+r[3]/2.0)))
		else:
			var hit=SceneHitbox.new()
			hit.position=Vector2(r[0],r[1]);hit.size=Vector2(r[2],r[3]);hotspots.add_child(hit)
			hit.pressed.connect(func():
				if not busy and not is_instance_valid(modal):
					click_feedback.pulse(hit.position+hit.click_at)
					_click(id,hit.position+hit.size/2))
	_layout()
func _fit_notice():
	# Font line metrics include wrapped lines as well as explicit newlines.
	# Keep all feedback inside the panel at any supported aspect ratio.
	var lines=maxi(1,notice_label.get_line_count())
	var needed=float(lines*notice_label.get_line_height())+20.0
	notice_panel.size.y=maxf(75.0,needed)
	notice_label.size.y=notice_panel.size.y-12.0
	if state.scene=="painting":notice_panel.position.y=size.y-notice_panel.size.y-17-float(safe.get("b",0))
func _say(value:String,temporary:=true,person:=""):
	npc.stop()
	if not person.is_empty():npc.speak(person,clampf(value.length()*.11,3.5,8.5))
	current_notice=value
	notice_seq+=1
	var stamp=notice_seq
	notice_label.text=value
	_fit_notice()
	notice_panel.visible=not value.is_empty()
	if temporary:
		await get_tree().create_timer(clampf(value.length()*.11,3.5,8.5)).timeout
		if stamp==notice_seq:notice_panel.hide();npc.stop()
func _select(id:String):
	if busy:return
	_close_modal()
	state.select(id)
	audio.item(id)
	tray.sync(state.inventory,state.selected,state.data.items,tray.position,state.archived)
	if not state.selected.is_empty():
		_say(str(state.data.items[id].name)+" · 已选中。点击场景使用，背包内可查看。",true)
	else:notice_panel.hide()
func _click(id:String,pos:Vector2):
	if busy or is_instance_valid(modal):return
	if gm_active and gm_free:
		for object in state.current().get("hotspots",[]):
			if object.id==id and gm_entrances.has(object.get("goto","")):
				_gm_jump(object.goto,true);return
	busy=true
	audio.activate(state.chapter())
	npc.stop()
	hints=false
	var previous=state.scene;var previous_chapter=state.chapter();var item=state.selected;var old_inv=state.inventory.duplicate()
	var result:Dictionary=state.act(id)
	has_save=_persist() or has_save
	if result.ok and result.kind=="puzzle":
		busy=false;_open_puzzle(str(result.puzzle_id));return
	if result.ok:
		audio.action(id)
		if not item.is_empty() and item!=state.selected:
			var target=pos
			if id=="lamp_post":target=Vector2(187,173)
			elif id=="lamp":
				var use_target:Array=state.data.scenes.station.get("letter_target",[194,253])
				target=Vector2(use_target[0],use_target[1])
			elif id=="door17":target=Vector2(645,362)
			var sprite=P.texture(scene_layer,tray.item_icon(item),(tray.position-scene_origin+Vector2(30,0))/scene_scale,Vector2(110,88))
			sprite.pivot_offset=Vector2(55,44)
			var tween=create_tween().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
			tween.tween_property(sprite,"position",target-Vector2(55,44),.42)
			if id=="door17":tween.tween_property(sprite,"rotation",PI/3,.23)
			if id=="lamp_post" or id=="lamp":tween.tween_interval(.22)
			tween.tween_property(sprite,"modulate:a",0.0,.28)
			await tween.finished;sprite.queue_free()
		var new_items=state.inventory.filter(func(id):return not old_inv.has(id))
		if not new_items.is_empty():
			if id.begins_with("take_"):
				_render()
			if previous=="cabinet" and id=="box_left":
				_mark_items()
				var atlas=AtlasTexture.new();atlas.atlas=art.texture;atlas.region=Rect2(403,177,172,243)
				var door=P.texture(scene_layer,atlas,Vector2(403,177),Vector2(172,243))
				door.stretch_mode=TextureRect.STRETCH_SCALE
				var opening=create_tween().set_trans(Tween.TRANS_CUBIC)
				opening.tween_property(door,"scale:x",.08,.5);await opening.finished;door.queue_free()
			var gather=create_tween().set_parallel(true)
			var sprites:Array=[]
			for i in new_items.size():
				var new_id:String=new_items[i]
				var begin=Vector2(430,184+i*65) if previous=="cabinet" and id=="box_left" else pos-Vector2(55,40)+Vector2(i*24,0)
				var sprite=P.texture(scene_layer,tray.item_icon(new_id),begin,Vector2(110,78))
				sprites.append(sprite)
				gather.tween_property(sprite,"position",(tray.position-scene_origin)/scene_scale,.68).set_delay(.16+float(i)*.14)
				gather.tween_property(sprite,"modulate:a",0.0,.2).set_delay(.84+float(i)*.14)
			await gather.finished
			for sprite in sprites:sprite.queue_free()
		if id=="door17" and previous=="street":
			P.panel(marks,Vector2(559,280),Vector2(94,152),Color("#152125"),Color("#705b43"),1)
			var atlas=AtlasTexture.new();atlas.atlas=art.texture;atlas.region=Rect2(559,280,94,152)
			var door=P.texture(scene_layer,atlas,Vector2(559,280),Vector2(94,152));door.stretch_mode=TextureRect.STRETCH_SCALE
			var opening=create_tween().set_trans(Tween.TRANS_CUBIC)
			opening.tween_property(door,"scale:x",.08,.46);await opening.finished;door.queue_free()
		if id=="green" and state.flags.has("painting_ready") and previous=="studio" and not result.text.contains("已经"):
			var latch=P.panel(scene_layer,Vector2(748,386),Vector2(49,23),Color("#765f3e"),P.GOLD,3)
			var unlock=create_tween();unlock.tween_property(latch,"position",Vector2(797,394),.35)
			await unlock.finished;latch.queue_free()
		if previous!=state.scene:
			notice_panel.hide()
			var bridge=Transition.new();add_child(bridge)
			var narrative=state.transition_text(previous,state.scene)
			state.remember_transition(previous,state.scene);_persist()
			audio.activate(state.chapter())
			var route_preview:=""
			if previous=="c1_realstudio" and state.scene=="c1_realinn" or previous=="c1_realinn" and state.scene=="c1_realstudio":route_preview="street.jpg"
			elif previous=="c1_hiddenroom" and state.scene=="c1_farewell":route_preview="c1_clock_rain.jpg"
			elif previous=="c1_farewell" and state.scene=="c1_returnpath":route_preview="c1_porch_departed.jpg"
			elif previous=="c1_returnpath" and state.scene=="c1_exitframe":route_preview="c1_mill_free.jpg"
			await bridge.begin(size,narrative,route_preview)
			_render()
			var next_chapter=state.chapter()
			if next_chapter!=previous_chapter and ChapterTitle.should_show(state,next_chapter):
				ChapterTitle.mark_seen(state,next_chapter);has_save=_persist() or has_save
				# Replace the already opaque narrative bridge with a separate title.
				var card=ChapterTitle.new();add_child(card)
				# Leave the bridge under the intro's fade; remove it before revealing art.
				await card.present(next_chapter)
				bridge.queue_free()
				await card.finish()
			else:await bridge.finish()
			result.text=state.current().get("intro",result.text)

	_render()
	var feedback:String=result.get("feedback","")
	if result.ok and not item.is_empty() and item!=state.selected and previous==state.scene and feedback.is_empty():
		feedback="道具已使用 · "+str(state.data.items[item].name)+("仍保留" if state.has_item(item) else "已安放")
	var prefix={"missing_clue":"线索不足","missing_item":"未选道具","wrong_item":"道具不匹配","wrong_order":"顺序不符","wrong_target":"目标不符"}.get(result.get("kind",""),"")
	_say((str(prefix)+" · " if not str(prefix).is_empty() else "")+result.text+("\n"+feedback if not feedback.is_empty() and not result.text.contains(feedback) else ""),true,id if state.current().get("npc_profiles",{}).has(id) else "")
	busy=false
	if not gm_active and state.scene=="c1_realinn" and state.flags.has("c1_chapter_done") and id=="chapter1_done":
		_checkpoint()
func _open_modal():
	if is_instance_valid(modal):modal.queue_free()
	modal=Control.new();modal.size=size;modal.mouse_filter=Control.MOUSE_FILTER_STOP;add_child(modal)
	var shade=ColorRect.new();shade.color=Color(0.03,.05,.08,.75);shade.size=size;modal.add_child(shade)
func _close_modal():
	active_puzzle_id=""
	if is_instance_valid(modal):modal.queue_free();modal=null
func _resize_puzzle(id:String):
	if active_puzzle_id==id and is_instance_valid(modal):_open_puzzle(id)
func _open_puzzle(id:String):
	var script=PuzzleRegistry.view(id)
	if script==null:
		_close_modal();_say("机关暂不可用。",true);return
	var puzzle_action=state._puzzle_action(id)
	if not state._puzzle_requirements_met(puzzle_action):return
	_close_modal();notice_panel.hide();npc.stop();_open_modal();active_puzzle_id=id
	var view=script.new();modal.add_child(view)
	view.changed.connect(func(puzzle_id:String,progress:Dictionary):
		if active_puzzle_id==puzzle_id and state.update_puzzle(puzzle_id,progress):has_save=_persist() or has_save)
	view.completed.connect(func(puzzle_id:String,progress:Dictionary):
		if active_puzzle_id!=puzzle_id:return
		var result=state.complete_puzzle(puzzle_id,progress)
		if result.ok:
			has_save=_persist() or has_save
			audio.action(str(puzzle_action.get("id","")))
		else:
			if state.update_puzzle(puzzle_id,progress):has_save=_persist() or has_save
		_close_modal();_render();_say(result.text,true))
	view.closed.connect(func():
		if active_puzzle_id==id:_close_modal())
	var context={"flags":state.flags.duplicate(),"journal":state.journal.duplicate(true),"facts":state.journal.duplicate(true),"title":puzzle_action.get("label",state.current().get("title",""))}
	view.setup(id,size,state.puzzle_state(id),context)

func _bag():
	if busy:return
	audio.activate(state.chapter());npc.stop();notice_panel.hide()
	_open_modal()
	tray.sync(state.inventory,state.selected,state.data.items,tray.position,state.archived)
	tray.populate(modal,size)
func _combine():
	_open_modal()
	var bench=Combine.new();modal.add_child(bench)
	bench.done.connect(_bag);bench.changed.connect(func():_persist());bench.combined.connect(func(item:String):audio.item(item))
	bench.setup(state,size)
func _notebook():
	_open_modal()
	var notes=Notes.new();modal.add_child(notes)
	notes.setup(state.journal,size);notes.done.connect(_bag)
func _inspect(id:String):
	if busy or not state.can_inspect(id):return
	_open_modal()
	var inspector=Inspector.new();modal.add_child(inspector)
	inspector.done.connect(_bag)
	inspector.changed.connect(func():_persist())
	inspector.setup(state,id,size)
	_persist()
func _menu():
	if busy:return
	if gm_active:_gm_open_panel();return
	audio.activate(state.chapter());npc.stop()
	_open_modal()
	var at=(size-Vector2(540,370))/2
	P.panel(modal,at,Vector2(540,370),Color("#1b2934"),P.GOLD)
	var l=P.label(modal,"绘境解谜 · V"+str(ProjectSettings.get_setting("application/config/version")),at+Vector2(15,10),Vector2(510,44),27,P.GOLD);l.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	P.button(modal,"查看提示",at+Vector2(25,65),Vector2(235,48)).pressed.connect(func():
		_close_modal();hints=true;_render();_say(state.current().hint,false))
	P.button(modal,"操作说明",at+Vector2(280,65),Vector2(235,48)).pressed.connect(func():
		_close_modal();_say("左下角背包：选择道具后点击场景；组合区可选择两件物品；已发现线索可查阅笔记。",false))
	P.button(modal,"音乐："+("开" if audio.music_on else "关"),at+Vector2(25,123),Vector2(235,48)).pressed.connect(func():audio.toggle_music();_menu())
	P.button(modal,"音效："+("开" if audio.effects_on else "关"),at+Vector2(280,123),Vector2(235,48)).pressed.connect(func():audio.toggle_effects();_menu())
	P.button(modal,"全屏",at+Vector2(25,182),Vector2(235,48)).pressed.connect(func():
		_close_modal()
		if bool(safe.ios) and not bool(safe.standalone):_say("当前是 Safari 网页。分享 → 添加到主屏幕，并作为网页 App 打开。",false)
		elif bool(safe.ios):_say("已进入独立网页 App，横屏可使用全部游戏区域。",true)
		else:SafeView.fullscreen())
	P.button(modal,"重新开始",at+Vector2(280,182),Vector2(235,48)).pressed.connect(_confirm_reset)
	P.button(modal,"返回主菜单",at+Vector2(25,248),Vector2(235,44)).pressed.connect(_show_title)
	P.button(modal,"继续探索",at+Vector2(280,248),Vector2(235,44)).pressed.connect(_close_modal)
	if SafeView.desktop():P.button(modal,"退出游戏",at+Vector2(150,304),Vector2(240,44)).pressed.connect(_exit_game)
func _confirm_reset():
	_close_modal()
	var d=ConfirmationDialog.new();d.title="重新开始";d.dialog_text="清除当前试玩进度，返回车站？";d.ok_button_text="重新开始";d.cancel_button_text="取消";add_child(d)
	d.confirmed.connect(func():d.queue_free();hints=false;_start_game())
	d.canceled.connect(d.queue_free);d.popup_centered()
func _checkpoint():
	notice_panel.hide()
	_open_modal()
	var at=(size-Vector2(660,280))/2
	P.panel(modal,at,Vector2(660,280),Color("#12202dee"),P.GOLD)
	var l=P.label(modal,"第一章 · 完",at+Vector2(20,22),Vector2(620,54),34,P.GOLD);l.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	l=P.label(modal,"我终于明白，她不愿遗忘的是谁。",at+Vector2(20,88),Vector2(620,42),24);l.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	l=P.label(modal,"第二章 · 画室里的契约（待续）",at+Vector2(20,143),Vector2(620,42),22,P.GOLD);l.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	P.button(modal,"返回主菜单",at+Vector2(122,211),Vector2(190,45)).pressed.connect(_show_title)
	P.button(modal,"继续探索",at+Vector2(348,211),Vector2(190,45)).pressed.connect(_close_modal)

func _exit_game():
	if busy or not SafeView.desktop() or is_instance_valid(exit_screen):return
	if gm_active:_gm_restore_normal()
	# Progress is saved at every completed action/inspection. Do not replace
	# a valid saved game with a new empty state just because title Exit was used.
	_close_modal();notice_panel.hide();npc.stop();notice_seq+=1
	audio.stop_playback()
	SafeView.leave_fullscreen()
	if not OS.has_feature("web"):
		get_tree().quit();return
	if is_instance_valid(title_screen):title_screen.queue_free();title_screen=null
	scene_layer.hide();hud.hide();tray.hide()
	exit_screen=Control.new();exit_screen.mouse_filter=Control.MOUSE_FILTER_STOP;add_child(exit_screen)
	_draw_exit_screen()
func _draw_exit_screen():
	clear(exit_screen);exit_screen.size=size
	var bg=ColorRect.new();bg.color=Color("#101b29");bg.size=size;bg.mouse_filter=Control.MOUSE_FILTER_IGNORE;exit_screen.add_child(bg)
	var at=(size-Vector2(440,220))/2
	var panel=P.panel(exit_screen,at,Vector2(440,220),Color("#1b2934"),Color("#ad9065"),10)
	var l=P.label(panel,"游戏已退出",Vector2(20,24),Vector2(400,52),30,P.GOLD);l.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	l=P.label(panel,"可返回主菜单，继续探索。",Vector2(20,82),Vector2(400,44),22);l.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	P.button(panel,"返回主菜单",Vector2(105,151),Vector2(230,46)).pressed.connect(func():
		exit_screen.queue_free();exit_screen=null
		scene_layer.show();hud.show();tray.show();_show_title())

func _gm_activate():
	if busy or gm_active or not is_instance_valid(title_screen):return
	gm_fixture=GMFixture.new();gm_entrances=gm_fixture.build(state.data);gm_solved=gm_fixture.solved
	if gm_entrances.is_empty():
		push_warning("GM fixture replay failed: "+gm_fixture.failure);return
	if not gm_fixture.failure.is_empty():push_warning("GM partial fixture replay: "+gm_fixture.failure)
	gm_normal_state=state;gm_normal_has_save=has_save
	state=State.new();state.data=gm_normal_state.data;state.restore(gm_entrances[state.data.get("start","station")].duplicate(true))
	gm_active=true;gm_free=true;hints=false
	_gm_open_panel()
func _gm_open_panel():
	if busy or not gm_active:return
	_close_modal();_open_modal()
	var panel=GMPanel.new();modal.add_child(panel)
	panel.setup(size,state.data,gm_entrances,gm_solved,state.scene,gm_free)
	panel.jump_requested.connect(_gm_jump)
	panel.preview_requested.connect(_gm_preview)
	panel.exit_requested.connect(_show_title)
	panel.close_requested.connect(func():
		if is_instance_valid(title_screen):_show_title()
		else:_close_modal())
func _gm_jump(scene:String,free:bool):
	if busy or not gm_active or not gm_entrances.has(scene):return
	var fixture:Dictionary=gm_solved.get(scene,gm_entrances[scene]) if free else gm_entrances[scene]
	if not state.restore(fixture.duplicate(true)):return
	gm_free=free;hints=false
	_close_modal()
	if is_instance_valid(title_screen):title_screen.queue_free();title_screen=null
	audio.activate(state.chapter());_render();_say(state.current().get("intro",""),false)
func _gm_preview(chapter:String):
	if busy or not gm_active:return
	busy=true;_close_modal();notice_panel.hide()
	var card=ChapterTitle.new();add_child(card)
	await card.present(chapter)
	await card.finish()
	busy=false;_gm_open_panel()
func _gm_restore_normal():
	# No GM data has ever been written through _persist; return to exact original
	# State instance and original Continue availability, even with no save.
	state=gm_normal_state;has_save=gm_normal_has_save
	gm_normal_state=null;gm_active=false;gm_free=true;gm_entrances={};gm_solved={};gm_fixture=null
	hints=false;audio.stop_playback();_render()
