# 绘境解谜 V0.9 · 完整序章（开发归档，尚未批准发布）

V0.9 包含油画主菜单、序章十八分镜、旧档延续、道具反馈、旧 Safari 兼容改造；保留 V0.8 原发布与回退。新版测试见 tests/v09_test.gd 和 tests/web_playtest_v09.py。

# 绘境解谜 · V0.8 序章扩展篇

Godot 4.8 stable / GDScript / Compatibility。保持六幅原始油画场景与四条谜题链，画中世界只为序章第六镜的待续节点；完整序章规划十八镜。

- 点击画面本身探索；左下角打开随身道具栏，点击图像选用，再点目标；查看与已用道具均从左下角背包打开，选择后自动收起。
- 玛拉会随调查进度、选中道具给出不同对白；已解锁场景可返回。钥匙、信封、玻璃、寄存卡均为独立图像。
- 菜单提供提示与重来确认；保留旧存档格式。V0.1/V0.2 独立分支和线上版本保留。
- 模块：core/story_state.gd 数据动作、谜题与对白；core/save_store.gd 存档；content/mvp.json 场景数据；ui/palette.gd 共用组件；ui/inventory_view.gd 道具界面；ui/scene_effects.gd 环境动效；ui/main.gd 场景编排；assets/items 道具美术。
- 网页导出：Godot 4.8 Web 非线程模板；导出为 painted-v080.html 后运行 python web/postprocess.py <输出目录> painted-v080 0.8.0，生成 index.html 与 PWA 缓存。稳定引擎文件跨版本复用，启动缓存提前注册，配乐点击后按需加载；首次引擎下载仍受网络限制。iOS 主屏幕独立模式与真实设备需用户验收。
- 自动化测试：godot --headless --path . --script tests/state_test.gd；godot --headless --path . --script tests/v02_test.gd；tests/web_playtest.py 使用 Playwright+Pillow。
- 设计原则：模块化、禁止无意义的重复造轮子；保留后续剧情接口；不新增章节。
- Noto Serif CJK 字体子集 OFL 许可证见 font/LICENSE-NOTO.txt。

- V0.3：已用铜钥匙和寄存卡进入已用道具档案；原信件和蓝玻璃仍有剧情用途。菜单可调节音乐/音效和全屏，iOS Safari 需添加至主屏幕独立运行。
- NPC 表演配置位于 content/mvp.json，ui/npc_performance.gd 通用嘴部开合/眨眼；core/audio_library.gd 管理章节音乐和材质音效，素材来源见 assets/audio/SOURCES.md。原始绘画保留，网页游戏包纹理高质量压缩。
- 全局谜题开发规范：docs/story/Puzzle_Design_Standard.md。完整序章十八分镜；第六镜只是待续入口。

- V0.4：道具观察支持正反、放大和材料对照；寄存卡背面的褪色颜料通过蓝玻璃显现，为画室谜题提供跨分镜视觉线索。已用道具仍可回查。环境细节、玛拉隐晦对白和灯光过渡加强。原配乐与六张原画保持。独立网页 App 启动模式已配置，iPhone 系统栏须实机验证。详见 docs/V0.4-Design.md。

- V0.5：统一背包与已用道具；角落仅一个小图标，自动避开所有场景互动矩形，六镜等比适配；第六镜保留原画全部边缘，新增两幅独立外延笔触，不裁切原画。详见 docs/V0.5-Design.md。

- V0.6：背包为唯一道具入口。铜钥匙使用后退出玩家可见道具；寄存卡在画室谜题解决后才归为已完成线索。选中材料可对照物件，线索笔记只记录已发现信息，保留实际探索前置条件。自然交互光泽以及外围笔触柔化，不改变原画与剧情。详见 docs/V0.6-Design.md。

- V0.7：独立道具观察不再提示组合；背包内通用两槽组合台，任意当前物件可选，错误配对统一无变化，正确配方可揭线索或获得新物件。每个有向场景切换以文字与淡入淡出交代路径；车站/旅店/寄存柜画面修正；新增六镜叙事审核与难度节奏规范。详见 docs/V0.7-Design.md。

- V0.8：序章现有十二个分镜（01–12），第十二镜留有后续巷口入口；新剧情细稿与六章伏笔见 docs/story/Prologue_Detailed_V0.8.md。增加通用旋转机关和组合配方、六张油画式分镜、赫尔曼与相册故事，首次iPhone可跳过全屏指导；原画完整与序章配乐保持。第十三至十八镜仅为后续预案。
