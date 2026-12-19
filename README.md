# K7–12 数理化知识图谱游戏工坊 (STEAM Hub)

在线访问（GitHub Pages）：<https://cautonwong.github.io/steam/>  
仓库地址：<https://github.com/cautonwong/steam>

## 当前进度

- **已完成节点 / 游戏**：**1 / 135**（`m-g7s1-01` 《极地潜艇压载舱》）
- **学科分布**：数学 52 · 物理 51 · 化学 32（共 12 学期 `g7s1`–`g12s2`，540 个 L1–L4 层级，193 条 DAG 先修边）
- **下一计划节点**：按拓扑序 `data/progress.json` 的 `nextQueue` 推进（`m-g7s1-04` 几何图形初步 等）

## 「单款 ≥ 30 分钟深度沉浸版」硬性标准

1. **真实学科引擎**：以真实数学结构、物理定律或化学守恒驱动玩法与胜负后果，不做选择题或问答卡片。
2. **16–20 关递进战役**：覆盖 `L1` 基础 → `L2` 进阶变式 → `L3` 强基最优解 → `L4` 奥赛与章节 Boss，数值与最优解经 Python 验算。
3. **三星评定与两级提示**：每关提供 par 步数/能耗目标、两级渐进提示与同步实时可视化画布。
4. **独立自由实验室 (`sandbox`)**：支持自由调参、实时曲线与实验复位。
5. **完整存档与工程契约**：`localStorage` 自动存档（每关星数、通关、近 5 次记录、一键重置）、Web Audio 合成音效与静音、中英双语 `zh-CN`/`en`、键盘/触控双操作、`window.__GA__` v1 与 `window.__GA_READY__ = true`。
6. **GitHub Pages 纯相对路径**：全站零外部 CDN 依赖、零根绝对路径，开箱即用。

## 本地校验

```bash
python3 scripts/validate_repo.py
```
