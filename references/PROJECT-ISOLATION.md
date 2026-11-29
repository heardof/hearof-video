# 视频项目隔离规范（每视频一个独立目录）

## 铁律

**一个视频 = 一个完全独立的项目目录。所有素材、源码、依赖、配置、产物只为该视频服务。**
不同视频之间零共享、零污染——避免改一个视频影响另一个。

## 自动初始化

```bash
python scripts/00-init.py "主题名"                    # 自动建 <WORKSPACE>/videos/<时间戳-主题>/
python scripts/00-init.py "主题名" --from <已有项目>   # 顺便复制 node_modules 加速
python scripts/00-init.py "主题名" --dir <完整路径>    # 指定目录
```

脚本自动产出：
- `<视频目录>/config/theme.json` —— 该视频专属配置（含 `_runtime.isolated=true`）
- `<视频目录>/src/` `public/`（backgrounds/audio/icons/voice）`out/` `research/` —— 专属目录
- `<视频目录>/scripts/` `templates/` `references/` —— skill 工具副本
- `<视频目录>/ISOLATION.md` —— 人类可读的隔离声明
- `<视频目录>/src/isolation-report.json` —— 机器校验报告

## 目录结构

```
<WORKSPACE>/videos/20261129-150904-我的主题/
├── ISOLATION.md            # 隔离声明
├── config/theme.json       # 专属配置
├── src/                    # 专属源码（Scene/Composition/Root/plan/subtitles...）
├── public/
│   ├── backgrounds/        # 专属背景图
│   ├── audio/              # 专属音效+配音
│   ├── icons/              # 专属图标
│   └── voice/              # 专属逐句配音
├── node_modules/           # 专属依赖（--from 复制）
├── out/                    # 专属产物（MP4/截图）
└── research/               # 专属调研资料
```

## 总检验专家检查项

CI 在 Step0 检查：`isolation-report.json` 的 `isolated=true` 且各子目录齐全，否则 VETO。

## 注意

- 目录名用 ASCII（时间戳-主题），中文主题名会转成 `-`
- 不共享 `node_modules`（除非用 `--from` 复制副本，仍不共享原项目）
- 所有后续步骤（素材/配音/字幕/导出）都读 `config/theme.json` 的 `_runtime.workdir`，天然隔离
