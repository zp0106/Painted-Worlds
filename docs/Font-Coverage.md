# 序章中文缺字修复

真实 V0.9.3 手机试玩过场中“前厅”的“厅”成为方框。当前两份 Noto Serif CJK SC 字体子集缺少16个源文本非ASCII字符，其中有真实UI文本也有描述和注释。补充字体使用同一家族、同版本的 OFL 字体，保留所有旧字形，只增加缺失字形：产制厅受摊本械电缆虎钮钳铭铸际预。主字体及叙事不变，补充字体21,120字节。

自动验收：`godot --headless --script tests/v093_test.gd` 扫描 content、ui、core 以及 project.godot 的源文本；725个非ASCII字符全部有随包字形。修复前同测试缺16字，修复后0字。未来任何新增文字导致缺字时，发布工作流的此条测试会失败；使用 `python font/update_subset.py /path/to/NotoSerifCJK-Regular.ttc` 补齐再测试。字体许可仍为原 `font/LICENSE-NOTO.txt`。

此分支仅修补字体和测试，不直接发布，不改变正式 V0.9.3。待负责人决定是否随下一版一并上线。
