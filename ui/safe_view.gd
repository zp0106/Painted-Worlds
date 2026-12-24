extends RefCounted
## Map iOS CSS safe-area insets into Godot coordinates.
static func read(canvas_size:Vector2)->Dictionary:
	var result={"l":0.0,"r":0.0,"t":0.0,"b":0.0,"ios":false,"standalone":false}
	if not OS.has_feature("web"):return result
	var raw=JavaScriptBridge.eval("typeof window.pwSafeArea==='function'?window.pwSafeArea():'{}'")
	var data=JSON.parse_string(str(raw))
	if not data is Dictionary:return result
	var ratio=canvas_size.x/maxf(1.0,float(data.get("w",canvas_size.x)))
	for edge in ["l","r","t","b"]:result[edge]=maxf(0.0,float(data.get(edge,0))*ratio)
	result.ios=data.get("ios",false);result.standalone=data.get("standalone",false)
	return result
static func fullscreen():
	if OS.has_feature("web"):JavaScriptBridge.eval("window.pwFullscreen && window.pwFullscreen()")
	else:DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN)
