# hearof-video · 通用科普动画生成器

把任意主题变成一支**专业配音 + 动态图表 + 音画严格同步**的科普动画。

这是给 AI Agent 用的 Agent Skill（Agent Skills 标准格式）：你给一个主题，AI 按 8 步引导式工作流生成完整视频。**专家团自治、总导演一票否决、总检验专家逐步签字、你只在关键节点拍板**。

## 特性

- 🎬 **专家团自治**：领域专家 / 编剧 / 分镜 / 动画 / 素材 / 审美 / 字幕 / 同步 / 渲染 9 类专家团
- 🎯 **总导演 + 总检验专家**：全程把关，每一步签字才解锁下一步，一票否决
- 🔒 **4+1 道机器闸门**：素材落地 / 元素落地 / 审核可信 / 时钟一致 / 字幕带清洁——杜绝"写了没实现"
- 🧠 **讲解焦点**：讲到哪，哪突出；其他弱化冻结
- 🔗 **音画严格同步**：配音是唯一主轴，画面按语音真实边界驱动（ffprobe 精确时长）
- 📁 **项目隔离**：每生成一个视频新建独立目录，素材/源码/依赖/产物零共享
- 🌐 **Studio 一键中文化**：生成的视频项目 Studio 界面自动中文化

## 安装

### 作为 Agent Skill 使用（Claude Code / Cursor / DSH 等）

把整个目录放进你的 Agent 的 skills 目录：
```bash
# Claude Code
cp -r hearof-video ~/.claude/skills/

# DSH（需插件壳，见 INSTALL-DSH.md）
# 放到 <profile>/node_modules/<plugin>/skills/hearof-video/
```

### 依赖

```bash
pip install edge-tts imageio-ffmpeg pymupdf pillow
node -v   # 20+
npx remotion --version  # 4.x
```

无需 API key（TTS 和素材均用免费渠道）。

## 快速开始

```
你：「用 hearof-video 做一个 XX 主题的科普动画」
AI：读 SKILL.md → 00-init.py 建独立项目 → 问你主题 → ... → 交付 MP4
```

或手动跑脚本链：
```bash
python scripts/00-init.py "主题名"          # 第0步：建独立项目
python scripts/01-outline.py               # 内容专家团 prompt
python scripts/02-data.py                  # 数据核实清单
python scripts/02b-voice-lines.py          # 口播行
python scripts/03-assets.py                # 素材采购
python scripts/03b-scene-gen.py            # 画面骨架
python scripts/05a-screen-text.py          # 画面文字审核（你拍板）
python scripts/04-voice.py                 # 配音
python scripts/05-plan.py                  # 精确时间轴
python scripts/06-subtitles.py             # 字幕
python scripts/15-chief-inspector.py all   # 总检验
python scripts/07-export.py                # 导出
```

## 文档

| 文档 | 内容 |
|---|---|
| `SKILL.md` | skill 入口 + 8 步工作流 |
| `references/GUIDE.md` | 逐步引导手册 |
| `references/PROJECT-ISOLATION.md` | 项目隔离规范 |
| `references/STORYBOARD.md` | 分镜详案规范 |
| `references/ANIMATION-DIRECTORS.md` | 动画专家团（过程演示） |
| `references/FOCUS-DIRECTING.md` | 讲解焦点规范 |
| `references/SCREEN-TEXT.md` | 画面文字审核 |
| `references/VISUAL-EXCELLENCE.md` | 5类画面专家 |
| `references/VOICE.md` / `SUBTITLE.md` / `DATA-RULE.md` / `ASSETS.md` / `ANIMATION.md` / `EXPORT.md` | 各环节规则 |

## 质量闸门

| 闸门 | 脚本 | 检查 |
|---|---|---|
| G-ASSET-USE | 12-asset-usage-audit.py | 下载素材引用率 100% |
| G-ELEM-LAND + G-TRANS | 11-landing-audit.py | 分镜元素落地率≥80% + 转场 |
| G-AUDIT-TRUTH | 13-audit-truth.py | APPROVED 有机器证据 |
| G-CLOCK | 14-clock-audit.py | 演示动画时钟一致（不循环重播） |
| 总检验 | 15-chief-inspector.py | 每步签字 + 字幕带清洁 |

## License

MIT — 随便用，改了记得说一声。
