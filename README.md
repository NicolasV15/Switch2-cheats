# Switch2-cheats

Nintendo Switch 2 Edition 游戏的 Atmosphère 格式金手指合集（面向 [MacNativeGames](https://github.com/ly05010419/MacNativeGames) 一键下载与 Switch 2 / 兼容模拟器使用）。

> 本仓库仅包含纯文本金手指文件（`.txt`）与通用格式校验脚本，不包含任何受版权保护的游戏文件、二进制或资产。

## 已收录游戏

| 游戏 | 版本 | Title ID | Build ID | 文件路径 | 验证状态 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 塞尔达传说：旷野之息 Nintendo Switch 2 Edition | v1.9.0 | `04007EF00011E000` | `417ADA05F4C747CD` | [`cheats/botw2/417ADA05F4C747CD.txt`](cheats/botw2/417ADA05F4C747CD.txt) | 已完成反汇编对照、MNG 引擎全量回归与真机实测 |
| 塞尔达传说：王国之泪 Nintendo Switch 2 Edition | v1.4.3 | `0400F2C0115B6001` | `6FC84352F8FF2990` | [`cheats/totk2/6FC84352F8FF2990.txt`](cheats/totk2/6FC84352F8FF2990.txt) | 已完成反汇编对照、MNG 引擎全量回归与实机热切换/截图实测 |

## 路径约定（供 MacNativeGames 一键下载接入）

```text
https://raw.githubusercontent.com/NicolasV15/Switch2-cheats/main/cheats/<game>/<BUILD_ID>.txt
```

例如《旷野之息 NS2 版》与《王国之泪 NS2 版》：

```text
https://raw.githubusercontent.com/NicolasV15/Switch2-cheats/main/cheats/botw2/%s.txt
https://raw.githubusercontent.com/NicolasV15/Switch2-cheats/main/cheats/totk2/%s.txt
```

## 旷野之息 NS2 Edition (`417ADA05F4C747CD`) 移植说明

基于 Switch 1 1.9.0（`CD57B23FA4BBAD65`，原作者 Gamerjin、由 [banwe1/Switch1-cheats](https://github.com/banwe1/Switch1-cheats) 整理翻译）逐条反汇编对齐移植至 Switch 2 Edition 1.9.0，并针对 NS2 与 MacNativeGames 引擎做了以下修复与增强：

1. **NS2 结构体偏移与寄存器重编译适配**：
   - `№22 按 X 自动游泳`：适配 NS2 浮点寄存器分配（`s10 -> s11`）。
   - `№34 米法技能无冷却`：适配 NS2 `Player` 结构体偏移（`#0x1e1c -> #0x1e34`）。
   - `№37 蓄力旋转攻击 Lv.3`：适配 NS2 `Player` 结构体偏移（`#0x1f94 -> #0x1fac`）。
   - `№27 炸弹冷却极短`：适配 NS2 指令重排（落入 `ret` 时 `s0 = 1.0` 已就位）。
2. **修复原版不安全/不兼容条目**：
   - **全量原指令字预检（`14050000`）**：全部 39 个代码/填充区写入站点均在写入前原子预检原版零售指令字（按住键切换项预检原字与合法补丁态），确保文件即使被误用于其他版本构建也绝不误覆盖代码。
   - `№6 卢比 999999（按 ZR）` / `№6b（常驻）`：原版直接改写通用 `FlagS32::setValue` 且误写 `w8` 寄存器；NS2 版改为通过 `GameDataMgr::sInstance` 与 `CurrentRupee` 缓存句柄的精确指针链，仅修改卢比且带未初始化/越界保护。
   - `№13 物品获得999`：统一指令立即数为 `999`（`0x3e7`），与名称一致。
   - `№14 装备耐久不减`：移除原版跳出 `main` 的越界 code cave（会触发 MNG 拒载且导致砍倒的树干无法劈柴），改用无副作用原地双字补丁（同时合并原版重复的 `№15`）。
   - `№30 静止符文永久（按 ↓ 取消）` 与所有按住键金手指（`№1`、`№16`、`№20`、`№21`）：补齐 Atmosphère `21000000` (`ELSE`) 分支与状态预检，实现按住生效、松手即还原（`№30` 默认 `0.0` 永久静止，按 `↓` 立刻解除）。
   - `№36 沙漠/极寒/极热环境抗性`：重算 NS2 `.text` 对齐填充区内的 `LDR S0, #label` PC 相对编码（`-9999.0f` / `+9999.0f`），并合并原版重复的 `№39`。
   - `一键还原` / `№23 关闭自动游泳`：保留给实机 Atmosphère / 模拟器用户（并带补丁态预检）；**在 MacNativeGames 中关闭对应金手指开关即会自动还原原字节，无需开启还原项**（同时开启会与原启用项触发同址冲突提示）。
   - 清理原版残缺调试条目 `№41 数据追踪`。

## 王国之泪 NS2 Edition (`6FC84352F8FF2990`) 移植说明

基于 Switch 1 1.4.3（`277178B7DBA1B6D4`，来源 [Arch9SK7/MyNXCheats](https://github.com/Arch9SK7/MyNXCheats)）全部 71 条有效金手指（外加 `Restore Code`，共 88 个 section）逐条反汇编对齐移植至 Switch 2 Edition 1.4.3，保留标准英文节名（兼容 Switch 2 Atmosphère 与 MacNativeGames `cheat_names_zh.h` 完整中文映射），并针对 NS2 重编译代码与 PAC / ABI 做了以下适配与修复：

1. **NS2 重编译指令、寄存器分配与 PAC 适配**：
   - `№29. Items x999`：适配 NS2 寄存器分配变更（`w3 -> w2`，`add w2, w5, w2` -> `mov w2, #999`）。
   - `№37. Inf. Amiibo Usage`：NS2 反转分支方向并在 fallthrough 增加了额外检查，改为无条件跳转 `b #0x201917c`（替代原版 `NOP`）。
   - `№38. Show All Shrine and Cave Locations`：NS2 函数入口含 `pacibsp` 指针认证，将 `mov w0, #1; ret` 精准写入入口前两条指令（在 `pacibsp` 签名 `x30` 之前直接返回，PAC 安全）。
   - `№54–60` 时间控制（停止/恢复/快进/倒流/天数倍长）：适配 NS2 浮点寄存器分配变更（`s9 -> s8`），`№54 Time Stop` 改用确定性 `fmov s8, wzr`。
   - `№18–21` 滑翔伞加速：定位 NS2 `.rodata` 常量池中的 `1/30`（`0x3D088889` @ `main+0x02E01A5C`）。
2. **修复原版 NS1 缺陷与 Code Cave 安全性**：
   - `№35. Inf. Food Items`：修正原版 NS1 跳过 `ldp x20, x19` 的差 1 条尾声跳转（`17FFFFF2 -> 17FFFFF1`）。
   - `№43 / №47 / №48` 地图图标（恶魔像 / 大妖精 / 米斯可的宝藏）：修正原版 NS1 将 `#47` 地址复制粘贴给 `#48` 的错误，逐一通过状态偏移（`+0x104` / `+0x108` / `+0xfc`）精确区分三个独立函数。
   - 4 个 Code Cave（`№1`、`№31`、`№36`、`№61`）迁入 NS2 `.text` 尾部零填充区（`0x02C9BF80..0x02C9BFE0`，位于 `main_rx = 0x2c9c000` 之内，与 `main.rewritten-words` 及 MNG 运行时 veneer 零碰撞）；其中 `№61` 改为仅使用调用者保存寄存器（`w9, s1, s2`），消除原版破坏 `w21, s10, s11` 的 ABI 风险。
3. **动态指针链重定位与实机验证**：
   - `№17. Hold (X) Moon Jump`：重定位 NS2 `.bss` 链表头 `main+0x03C24898`（7 级指针链实机解析验证直指林克垂直速度，按住 X 实机升空 140 次写入零崩溃）。
   - `№62–69` 掌机/底座分辨率覆写：重定位 NS2 `.bss` 单例 `main+0x03C18ED8`（实机验证直指 `{2048, 1152}` 实时画布分辨率）。
4. **零碰撞与全量回滚保障**：
   - 全部 63 个代码/常量区写入站点经 `tk2` `main.rewritten-words`（42,823 字）及运行时补丁零碰撞核验；MNG 实机 C 引擎回归 97/97 条目 100% 逐字无损恢复。

## 本地校验

```bash
python3 scripts/validate_cheats.py
```

## 致谢

- 原版 BotW 1.9.0 金手指制作：Gamerjin
- Switch 1 BotW 中文整理分类参考：[banwe1/Switch1-cheats](https://github.com/banwe1/Switch1-cheats)
- Switch 1 TotK 1.4.3 金手指来源：[Arch9SK7/MyNXCheats](https://github.com/Arch9SK7/MyNXCheats)（All Credited）
- MacNativeGames 运行时与金手指引擎：[ly05010419/MacNativeGames](https://github.com/ly05010419/MacNativeGames)
