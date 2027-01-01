# Switch2-cheats

Nintendo Switch 2 Edition 游戏的 Atmosphère 格式金手指合集（面向 [MacNativeGames](https://github.com/ly05010419/MacNativeGames) 一键下载与 Switch 2 / 兼容模拟器使用）。

> 本仓库仅包含纯文本金手指文件（`.txt`）与通用格式校验脚本，不包含任何受版权保护的游戏文件、二进制或资产。

## 已收录游戏

| 游戏 | 版本 | Title ID | Build ID | 文件路径 | 验证状态 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 塞尔达传说：旷野之息 Nintendo Switch 2 Edition | v1.9.0 | `04007EF00011E000` | `417ADA05F4C747CD` | [`cheats/botw2/417ADA05F4C747CD.txt`](cheats/botw2/417ADA05F4C747CD.txt) | 已完成反汇编对照、MNG 引擎全量回归与真机实测 |

## 路径约定（供 MacNativeGames 一键下载接入）

```text
https://raw.githubusercontent.com/NicolasV15/Switch2-cheats/main/cheats/<game>/<BUILD_ID>.txt
```

例如《旷野之息 NS2 版》：

```text
https://raw.githubusercontent.com/NicolasV15/Switch2-cheats/main/cheats/botw2/%s.txt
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

## 本地校验

```bash
python3 scripts/validate_cheats.py
```

## 致谢

- 原版 BotW 1.9.0 金手指制作：Gamerjin
- Switch 1 中文整理分类参考：[banwe1/Switch1-cheats](https://github.com/banwe1/Switch1-cheats)
- MacNativeGames 运行时与金手指引擎：[ly05010419/MacNativeGames](https://github.com/ly05010419/MacNativeGames)
