# 绘境解谜 · 后续机制储备库
状态：候选灵感与原型储备，不等于已批准开发，也不要求一章全部使用。新增分镜前重新搜索多个项目、核验来源、评估叙事适配及难度曲线，逐批择用。严禁直接复制其他项目的关卡、素材、剧情或音乐。代码复用必须另行核验许可和兼容性。

## 已制作的原型储备（V1.1 暂不启用）
- 证词对证（两个主张与多份证据关联）、视域计算（三个观察参数与遮挡）、水路模拟（分流与可见因果）、光影几何（投影对齐）。原型文件保留在 `core/puzzles_0910.gd`、`core/puzzles_1314.gd`、`core/puzzles_1516.gd` 及相应 UI；正式关卡注册表只有本批四个题型。
- V1.1 当前使用：实体残纸复原、时间/事件约束表、滑轨机械联动、情境重演，其他四镜为轻探索。

## 实读参考与拓展方向
| 机制族 | GitHub 参考（读取 README / 项目规则） | 原创转换思路 |
|---|---|---|
| 约束与唯一模型 | [Griductive-Solver](https://github.com/hyt2434/Griductive-Solver) | 多事实互斥、事件属性与唯一推断 |
| 证据网络/时间线 | [NoShitSherlock](https://github.com/DevInfinix/NoShitSherlock) | 矛盾证词、时间线、物件证据关系；其案件内容保留全部版权，不复制 |
| 规则组合与状态 | [PuzzleScript](https://github.com/increpare/puzzlescript) | 通过有限规则产生新状态、可逆实验 |
| 连线、网络与滑动 | [Simon Tatham's Portable Puzzle Collection Android 镜像](https://github.com/chrisboyle/sgtpuzzles) | 取其网络连通、滑行、约束规则思想，非复刻关卡 |
| 反射与逆推 | [Reflect](https://github.com/tomwhite/reflect) | 根据观察到的光路推断隐藏物件，注意等价解 |
| 物件连锁及空间 | [Puzzle Dungeon](https://github.com/mig0/puzzle-dungeon) | 传送、推移、滑动、状态联动、资源关系；适合画中空间 |
| 连接不交叉 | [Link-Logic](https://github.com/AxonCog/Link-Logic) | 在织物、纹路或画面上研究连续路线的相互限制 |
| 桥与全网连通 | [Game of Bridges](https://github.com/alicefrary/game-of-bridges) | 既匹配局部邻接条件又验证全网连通；不是明示图案配对 |
| 折叠与透印 | [orifude](https://github.com/nuggocto/orifude) | 通过纸折层次、透墨图案、展开后结果推理，Apache-2.0 项目；不挪用其关卡 |
| 折纸空间 | [PaperFolding](https://github.com/dotsquid/PaperFolding) | 正反场景折叠产生连接；参考仅为概念演示，并非完整已实现游戏 |
| 记录与回放 | [TimeClonePuzzle](https://github.com/Saurabh281097/TimeClonePuzzle) | 让画中此前的动作形成可见记忆回声，与当前场景互相影响 |
| 物体时间独立改变 | [TimeArchitect](https://github.com/nRn-World/TimeArchitect) | 同一场景中不同物体处在不同时刻，恢复因果顺序；源码许可注明非商业教育用途，绝不直接复用 |
| 时间借用/可解性 | [BorrowedSeconds](https://github.com/nearbycoder/BorrowedSeconds) | 引入有约束的时间状态与确定性可解路线，学习分级测试 |
| 资源改变动线 | [A Key(s) Path](https://github.com/geegaz/A-Key-s-Path) | 操作本身消耗或改变后续可用动作，通过前瞻规划解决；不照搬其具体设计 |
| 逆向生成与难度 | [Sokoban-Level-Generator](https://github.com/RobertG2N/Sokoban-Level-Generator) | 从合法解反向构造难度等级，防止无解或假难 |

## 其他待进一步研究的方向
- 视角重合/错位、图形拓扑、面积与比例、图层遮罩、资源守恒、规则自变、递归空间、跨场景信息差、听觉节奏（始终有视觉等价线索）、环境时间回溯、观察后推证、路径因果的多步组合。
- 这些是候选类别，不声称全部实现或检验。必须先用该批次真实场景和剧情筛选；避免为增加种类把绘画叙事变成独立策略小游戏合集。
