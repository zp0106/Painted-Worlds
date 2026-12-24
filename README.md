# 绘境解谜 · V0.2 沉浸式样板间

Godot 4.8 stable / GDScript / Compatibility。保持六幅原始油画场景与四条谜题链，画中世界只为序章第六镜的待续节点；完整序章规划十八镜。

- 点击画面本身探索；左下角打开随身道具栏，点击图像选用，再点目标；已选道具可再次点击查看。
- 玛拉会随调查进度、选中道具给出不同对白；已解锁场景可返回。钥匙、信封、玻璃、寄存卡均为独立图像。
- 菜单提供提示与重来确认；保留旧存档格式。V0.1 独立分支和线上版本不受影响。
- 模块：core/story_state.gd 数据动作、谜题与对白；core/save_store.gd 存档；content/mvp.json 场景数据；ui/palette.gd 共用组件；ui/inventory_view.gd 道具界面；ui/scene_effects.gd 环境动效；ui/main.gd 场景编排；assets/items 道具美术。
- 网页导出：Godot 4.8 Web 非线程模板；导出为 painted-v020.html 后运行 python web/postprocess.py <输出目录> painted-v020 0.2.0，生成 index.html 与 PWA 缓存。首次引擎下载仍受网络限制。iOS 主屏幕独立模式与真实设备需用户验收。
- 自动化测试：godot --headless --path . --script tests/state_test.gd；godot --headless --path . --script tests/v02_test.gd；tests/web_playtest.py 使用 Playwright+Pillow。
- 设计原则：模块化、禁止无意义的重复造轮子；保留后续剧情接口；不新增章节。
- Noto Serif CJK 字体子集 OFL 许可证见 font/LICENSE-NOTO.txt。
