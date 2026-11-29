# 把这个 skill 装进 DSH（发布给别人的安装说明）

## 方式一：作为 DSH 插件安装（推荐，和 remotion-skills 一样）

1. 把整个 `general-science-video` 目录放到 `D:\动画\general-science-video-bundle\skills\general-science-video\`
2. 在 `D:\动画\general-science-video-bundle\` 下建 `package.json` 和 `cordis.patch.yml`：
   ```json
   {
     "name": "@local/general-science-video-bundle",
     "version": "1.0.0",
     "type": "module",
     "main": "index.js",
     "exports": { ".": "./index.js", "./cordis.patch.yml": "./cordis.patch.yml" },
     "dsh": { "bundle": { "patch": "./cordis.patch.yml" } }
   }
   ```
   ```yaml
   - insert:
       - id: general-science-video
         name: '@local/general-science-video-bundle'
   ```
   `index.js` 用 remotion-skills-bundle 的注册器（遍历 skills/ 目录读 SKILL.md 注册）
3. `plugin_manager install_bundle` 安装，`set_bundle` 激活
4. 会话目录出现 `general-science-video` 技能，用 `skill` 工具加载

## 方式二：直接作为 skill 目录使用

如果对方的 harness 支持从工作目录直接加载 `SKILL.md`（如 Claude Code / Cursor 的 `.claude/skills/`），把整个目录复制过去即可。

## 装完验证

```
用户：「用 general-science-video 做一个视频」
AI 应：读 SKILL.md → 读 GUIDE.md → 执行 00-init.py → 引导第1步定主题
```

## 依赖检查

```bash
python -c "import edge_tts, imageio_ffmpeg, fitz, PIL; print('OK')"
node -v   # 20+
npx remotion --version
```
