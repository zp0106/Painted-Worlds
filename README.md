# 绘境解谜 · V0.1 最小可玩版

使用 Godot 4.8 stable / GDScript / Compatibility renderer。原创短笔触程序绘画，最后一镜采用项目已留存的《麦田尽头的月光》概念图。此版仅验证六镜头、四道谜题的序章节选，不是正式完整序章（十六幅分镜、十二道谜题）。
- 运行源码：Godot 4.8 打开 project.godot，按 F5。
- 鼠标与手机横屏：点选道具，再点场景使用。提示可选，重来需确认。自动本机存档。
- 核心：core/story_state.gd（数据动作、谜题、背包与状态）；core/save_store.gd（持久化）；content/mvp.json（剧情与交互配置）；ui/main.gd（共用交互界面）；art/generate_scene_art.py（可重建的背景绘制源）。
- 网页导出：安装官方 Godot 4.8 网页导出模板，选择 Web 预设导出；本版非线程 Web，Compatibility，需 HTTP(S) 服务。网页导出也不等于正式发布。
- 测试：godot --headless --path . --script tests/state_test.gd；网页点击回归见 tests/web_playtest.py（Playwright、Pillow，QA_CHROMIUM 可选）。
- 正式序章文档位于仓库 docs/story；本 MVP 只是缩小样本，不能替代完整细纲。
- 项目设计原则：模块化开发、禁止无意义的重复造轮子。

美术说明：6幅试验构图为临时美术基线，未通过最终美术验收。未制作角色行走、正式对白配音、音乐，不新增其他章节。版权：Godot 使用 MIT 许可；嵌入的 Noto Serif CJK 字体子集依据原 OFL 许可证，参见 font/LICENSE-NOTO.txt。游戏内容及程序化美术由项目自有。
