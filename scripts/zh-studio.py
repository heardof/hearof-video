# -*- coding: utf-8 -*-
"""Remotion Studio 中文化补丁（持久、安全、可逆）v2
策略：
- 显示键（label/children/aria-label/accessibilityLabel...）后的字符串：按词典替换
- 含空格的独特 UI 短语：直接按字面量替换（不会是变量名/逻辑值）
- 绝不碰纯变量名和无空格短词的非显示位置

用法：
  python scripts/zh-studio.py apply     # 打补丁（自动备份）
  python scripts/zh-studio.py restore   # 还原英文原版
"""
import os, re, shutil, sys

# 从工作目录读 node_modules（工作目录由 config/theme.json 的 _runtime.workdir 指定）
try:
    from common import workdir
    PROJECT = workdir()
except Exception:
    PROJECT = os.path.join(os.path.dirname(__file__), "..")
STUDIO = os.path.join(PROJECT, "node_modules", "@remotion", "studio", "dist")

# 显示键：这些键后紧跟的字符串字面量会显示在界面上（支持 : 和 = 两种赋值）
DISPLAY_KEYS = [
    "label", "children", "aria-label", "ariaLabel", "accessibilityLabel",
    "description", "title", "placeholder", "text", "helpText", "tooltip",
    "subtitle", "valueLabel", "optionLabel", "emptyMessage",
]

# 英文 -> 中文 词典
DICT = {
    "Compositions": "合成列表", "Composition": "合成", "Assets": "素材",
    "Settings": "设置", "Render": "导出", "Help": "帮助", "View": "视图",
    "File": "文件", "Tools": "工具", "Collapse left sidebar": "收起左侧栏",
    "Collapse right sidebar": "收起右侧栏", "Expand left sidebar": "展开左侧栏",
    "Expand right sidebar": "展开右侧栏", "Open in default editor": "用默认编辑器打开",
    "Open in...": "打开方式…", "Search...": "搜索…", "Search... Ctrl+K": "搜索… Ctrl+K",
    "More composition actions": "更多合成操作", "More asset actions": "更多素材操作",
    "More actions": "更多操作", "Jobs": "任务", "Component": "组件",
    "Copy context for agents": "复制给 AI 的上下文", "Config": "配置",
    "Width": "宽度", "Height": "高度", "Duration": "时长", "Frame Rate": "帧率",
    "Choose width preset": "选择宽度预设", "Choose height preset": "选择高度预设",
    "Choose duration preset": "选择时长预设", "Choose frame rate preset": "选择帧率预设",
    "Actions": "操作", "Add Solid": "添加纯色", "Add text": "添加文字",
    "Add asset...": "添加素材…", "Add composition...": "添加合成…",
    "Generate with agent...": "用 AI 生成…", "Browse Elements": "浏览元素",
    "Zoom": "缩放", "Fit": "适应", "Playback rate": "播放速度", "Loop": "循环",
    "Mute video": "静音", "Unmute video": "取消静音", "In point": "入点", "Out point": "出点",
    "Go to beginning": "回到开头", "Go back 1 frame": "后退一帧",
    "Play": "播放", "Pause": "暂停", "Go forward 1 frame": "前进一帧",
    "Show transparency as checkerboard": "棋盘格显示透明", "Disable snapping": "关闭吸附",
    "Enable snapping": "开启吸附", "View options": "视图选项",
    "Enter fullscreen preview": "全屏预览", "Exit fullscreen preview": "退出全屏预览",
    "Export the current composition": "导出当前合成", "Select render type": "选择导出类型",
    "Timeline": "时间轴", "Show <AbsoluteFill>": "显示 <AbsoluteFill>",
    "Collapse children of": "折叠子项", "Expand children of": "展开子项",
    "Show timeline ticks as frames": "时间轴刻度显示帧", "Zoom out timeline": "缩小时间轴",
    "Zoom in timeline": "放大时间轴", "Timeline zoom": "时间轴缩放",
    "Timeline labels width": "时间轴标签宽度", "Drag to trim start": "拖动裁剪起点",
    "Drag to change duration": "拖动调整时长", "Drag to adjust source start": "拖动调整素材起点",
    "Left sidebar width": "左侧栏宽度", "Right sidebar width": "右侧栏宽度",
    "Preview area width": "预览区宽度", "Inspector source location": "检查器源码位置",
    "Update available": "有更新", "Bugfixes available": "有修复更新",
    "Close PhishingAwareness tab": "关闭标签页", "Open in...": "打开方式…",
    "6 other programmatically duplicated instances are hidden": "另有 6 个程序化重复实例已隐藏",
    "other programmatically duplicated instances are hidden": "个程序化重复实例已隐藏",
    "Reload Studio": "重新加载 Studio", "Studio could not start": "Studio 无法启动",
    "Render": "导出", "Rendering": "导出中", "Queue": "队列",
    "Fit": "适应", "Preview height": "预览区高度", "Settings": "设置",
    "Pause": "暂停", "Play": "播放", "Jobs": "任务",
    # 设置面板
    "Back to Studio": "返回 Studio", "Search settings": "搜索设置",
    "Defaults": "默认值", "Shortcuts": "快捷键", "Skills": "技能",
    "Models": "模型", "Apps": "应用", "License": "授权", "Updates": "更新",
    "Interface": "界面", "Interactivity enabled": "启用交互编辑",
    "Allow interactive Studio actions that edit your project code.": "允许在 Studio 中执行编辑项目代码的交互操作。",
    "Composition Tabs": "合成标签页", "Show a tab interface above the canvas.": "在画布上方显示标签页界面。",
    "Accessibility": "无障碍", "High contrast": "高对比度",
    "Increase the contrast of Studio controls and text.": "提高 Studio 控件和文字的对比度。",
    "Layer Frame Counters": "图层帧计数", "Show the internal time of each clip as a small label.": "以小标签显示每个片段的内部时间。",
    "Indicate Premounting": "显示预加载标记", "Show in the timeline when a layer is mounted invisibly.": "在时间轴中显示图层被不可见预加载的时机。",
    "Learn more": "了解更多", "Visualize unmounted components": "显示未挂载组件",
    "Affects how many items you see in the timeline at once.": "影响时间轴中一次显示的条目数量。",
    "Reset unmounted component visualization limit to Infinity": "重置未挂载组件显示上限为无限",
    "Playback": "播放", "Preserve pitch": "保持音调",
    "Keep audio pitch unchanged when adjusting the Studio playback speed.": "调整 Studio 播放速度时保持音频音调不变。",
    "Default Premount": "默认预加载", "How early layer is loaded before playback.": "播放前多早加载图层。",
    "Use default (2 sec)": "使用默认值（2 秒）",
    "Audio latency hint": "音频延迟提示", "Affects latency for after you press play.": "影响按下播放后的延迟。",
    "Number of shared audio tags": "共享音频标签数量",
    "For <Html5Audio>. Activate audio tags to combat autoplay restrictions.": "用于 <Html5Audio>。启用音频标签以应对自动播放限制。",
    "Use default (0)": "使用默认值（0）",
    "Development": "开发", "Bundler": "打包器", "Changing this setting restarts Studio.": "更改此设置会重启 Studio。",
    "Cross-site isolation": "跨站隔离",
    "Needed for faster @mediabunny/prores and @remotion/whisper-web. Media from other websites may not load.": "加快 @mediabunny/prores 和 @remotion/whisper-web 所需。其他网站的媒体可能无法加载。",
    "Log level": "日志级别", "Verbosity of console output.": "控制台输出的详细程度。",
    "Default (Info)": "默认（信息）", "Debug": "调试", "Show diagnostics": "显示诊断信息",
    "Diagnose playback issues due to buffering and media loading.": "诊断因缓冲和媒体加载导致的播放问题。",
    "Changes save to": "更改保存到", "2 sec": "2 秒", "Infinity": "无限",
    "Reset unmounted component visualization limit to Infinity": "重置未挂载组件显示上限为无限",
    "Use default (2 sec)": "使用默认值（2 秒）", "Use default (0)": "使用默认值（0）",
    "Default (Playback)": "默认（播放）", "Default (Info)": "默认（信息）",
    "Open in default editor": "用默认编辑器打开", "Rspack": "Rspack",
    "New composition...": "新建合成…", "New folder...": "新建文件夹…",
    "Import OpenTimeline...": "导入 OpenTimeline…", "Open in": "打开于",
    "New composition": "新建合成",
    "New folder": "新建文件夹",
    "Import OpenTimeline": "导入 OpenTimeline",
    "Open in File Explorer": "在文件管理器中打开",
    "Open in new window": "在新窗口打开",
    "Open in Folder": "在文件夹中打开",
    "Open in Remotion Convert": "在 Remotion Convert 中打开",
    "Open in": "打开于",
    "Add Element Library": "添加元素库",
    "Add Studio guide": "添加 Studio 参考线",
    "Add Track": "添加轨道",
    "Add asset": "添加素材",
    "Add effect": "添加特效",
    "Add to": "添加到",
    "About Remotion": "关于 Remotion",
    "Back to inspector": "返回检查器",
    "Beep when render finishes": "导出完成时提示音",
    "Before you start": "开始之前",
    "Buffering events": "缓冲事件",
    "CLI flag": "CLI 参数",
    "Cancel Studio render job": "取消 Studio 导出任务",
    "Cancel Studio transcription job": "取消 Studio 转录任务",
    "Clamp overshoot": "限制过冲",
    "Clear In marker": "清除入点标记",
    "Clear Out marker": "清除出点标记",
    "Clear completed buffering events": "清除已完成缓冲事件",
    "Close Others": "关闭其他",
    "Color Picker": "颜色选择器",
    "Company License": "企业授权",
    "Connected compositions": "关联合成",
    "Copy SVG": "复制 SVG",
    "Copy absolute path": "复制绝对路径",
    "Copy file name": "复制文件名",
    "Copy folder path": "复制文件夹路径",
    "Create a copy": "创建副本",
    "Creation stack": "创建堆栈",
    "Current composition": "当前合成",
    "Custom User Agent": "自定义用户代理",
    "Default CRF": "默认 CRF",
    "Default ProRes profile": "默认 ProRes 配置",
    "Default audio codec": "默认音频编码",
    "Default codec": "默认编码",
    "Default coding agent": "默认编码助手",
    "Default concurrency": "默认并发数",
    "Default editor": "默认编辑器",
    "Default quality control": "默认质量控制",
    "Default scale": "默认缩放",
    "Default still image format": "默认静帧格式",
    "Default video bitrate": "默认视频码率",
    "Default video frame format": "默认视频帧格式",
    "Default x264 preset": "默认 x264 预设",
    "Delay Render Timeout": "延迟渲染超时",
    "Delete Studio effect": "删除 Studio 特效",
    "Delete asset": "删除素材",
    "Delete composition": "删除合成",
    "Delete folder": "删除文件夹",
    "Disable interactivity": "禁用交互编辑",
    "Disable shortcut": "禁用快捷键",
    "Disable web security": "禁用网页安全",
    "Download project": "下载项目",
    "Duplicate Studio sequence": "复制 Studio 序列",
    "Duplicate selected": "复制选中项",
    "Duration in frames": "时长（帧）",
    "Enable Snapping": "启用吸附",
    "End frame": "结束帧",
    "Every nth frame": "每隔 N 帧",
    "Export as OpenTimeline": "导出为 OpenTimeline",
    "Extrapolate left": "左侧外推",
    "Extrapolate right": "右侧外推",
    "File an issue": "提交问题",
    "Fix computed value": "修正计算值",
    "Frame range": "帧范围",
    "Frame rate": "帧率",
    "Full HD": "全高清",
    "GOP size": "GOP 大小",
    "Generate captions": "生成字幕",
    "Generate with agent": "用 AI 生成",
    "Get Studio audio levels": "获取 Studio 音频电平",
    "Get Studio canvas HTML": "获取 Studio 画布 HTML",
    "Get Studio canvas outlines": "获取 Studio 画布轮廓",
    "Get Studio composition": "获取 Studio 合成",
    "Get Studio compositions": "获取 Studio 合成列表",
    "Get Studio diagnostics": "获取 Studio 诊断",
    "Get Studio guides": "获取 Studio 参考线",
    "Get Studio panel dividers": "获取 Studio 面板分隔线",
    "Get Studio playback state": "获取 Studio 播放状态",
    "Get Studio render jobs": "获取 Studio 导出任务",
    "Get Studio selection": "获取 Studio 选中项",
    "Get Studio sequences": "获取 Studio 序列",
    "Get Studio transcription jobs": "获取 Studio 转录任务",
    "Get buffering events": "获取缓冲事件",
    "Get current Studio error": "获取当前 Studio 错误",
    "Go to frame": "跳转到帧",
    "Got it": "知道了",
    "Guide unavailable": "参考线不可用",
    "Hardware Acceleration": "硬件加速",
    "I am eligible for the Free License": "我符合免费授权条件",
    "I need a Company License": "我需要企业授权",
    "Ignore certificate errors": "忽略证书错误",
    "Image Format": "图片格式",
    "Image sequence": "图片序列",
    "Import asset": "导入素材",
    "Import transcript": "导入文稿",
    "In Mark": "入点",
    "Input Props": "输入属性",
    "Input levels": "输入电平",
    "Inspector unavailable": "检查器不可用",
    "Install Studio package": "安装 Studio 包",
    "JPEG Quality": "JPEG 质量",
    "Join Discord community": "加入 Discord 社区",
    "Keyboard shortcuts": "键盘快捷键",
    "Keyframe Interval": "关键帧间隔",
    "Keyframe settings": "关键帧设置",
    "Keyframe unavailable": "关键帧不可用",
    "Left Sidebar": "左侧栏",
    "Make composition": "创建合成",
    "Media folder": "媒体文件夹",
    "Media unavailable": "媒体不可用",
    "Model options and download sizes": "模型选项和下载大小",
    "Motion blur": "动态模糊",
    "Move Studio guide": "移动 Studio 参考线",
    "Mute Studio preview": "静音 Studio 预览",
    "Next frame": "下一帧",
    "Next keyframe": "下一关键帧",
    "No Preference": "无偏好",
    "No preference": "无偏好",
    "No captions": "无字幕",
    "No effects found": "未找到特效",
    "No fonts found": "未找到字体",
    "No parallel encoding": "无并行编码",
    "No shared controls": "无共享控件",
    "Number of loops": "循环次数",
    "OffthreadVideo cache size": "离屏视频缓存大小",
    "OffthreadVideo threads": "离屏视频线程数",
    "Open Studio render job settings": "打开 Studio 导出任务设置",
    "Open composition": "打开合成",
    "Open effect docs": "打开特效文档",
    "Out Mark": "出点",
    "Output levels": "输出电平",
    "Packages to install": "要安装的包",
    "Page responsiveness": "页面响应性",
    "Pause Studio preview": "暂停 Studio 预览",
    "Pixel Grid": "像素网格",
    "Pixel format": "像素格式",
    "Play Studio preview": "播放 Studio 预览",
    "Playback Rate": "播放速度",
    "Prefer Hardware": "优先硬件",
    "Prefer Software": "优先软件",
    "Preview Size": "预览尺寸",
    "Preview size": "预览尺寸",
    "Previous frame": "上一帧",
    "Previous keyframe": "上一关键帧",
    "ProRes profile": "ProRes 配置",
    "Project assets": "项目素材",
    "Quality control": "质量控制",
    "Quick Switcher": "快速切换",
    "Read only": "只读",
    "Reload page": "重新加载页面",
    "Remap shortcut": "重映射快捷键",
    "Remotion config file": "Remotion 配置文件",
    "Remove Studio guide": "移除 Studio 参考线",
    "Remove background": "移除背景",
    "Remove guide": "移除参考线",
    "Remove keyframe": "移除关键帧",
    "Remove point": "移除点",
    "Remove render": "移除导出",
    "Remove video background": "移除视频背景",
    "Render and replace": "导出并替换",
    "Render in browser": "在浏览器中导出",
    "Render via CLI": "通过命令行导出",
    "Reorder compositions": "重排合成",
    "Replace existing": "替换现有文件",
    "Reset buffering handle count": "重置缓冲句柄计数",
    "Reset to default": "重置为默认",
    "Reset zoom": "重置缩放",
    "Resize Studio panel": "调整 Studio 面板大小",
    "Responsiveness Interval": "响应性间隔",
    "Rest threshold": "静止阈值",
    "Restart Studio": "重启 Studio",
    "Restart Studio Server": "重启 Studio 服务",
    "Reveal buffering handle": "显示缓冲句柄",
    "Reveal output": "显示输出",
    "Right Sidebar": "右侧栏",
    "Sample rate": "采样率",
    "Seek Studio timeline": "定位 Studio 时间轴",
    "Select Studio composition": "选择 Studio 合成",
    "Select Studio guide": "选择 Studio 参考线",
    "Select Studio sequence": "选择 Studio 序列",
    "Send to ChatGPT": "发送到 ChatGPT",
    "Separate audio": "分离音频",
    "Separate audio to": "分离音频到",
    "Sequence controls unavailable": "序列控件不可用",
    "Sequence inspector unavailable": "序列检查器不可用",
    "Set Studio audio levels visibility": "设置 Studio 音频电平可见性",
    "Set Studio guides visibility": "设置 Studio 参考线可见性",
    "Set Studio looping": "设置 Studio 循环",
    "Set Studio playback rate": "设置 Studio 播放速度",
    "Set Studio preview volume": "设置 Studio 预览音量",
    "Set Studio timeline zoom": "设置 Studio 时间轴缩放",
    "Set buffering tracing": "设置缓冲跟踪",
    "Should not display": "不应显示",
    "Show Guides": "显示参考线",
    "Show Rulers": "显示标尺",
    "Show asset": "显示素材",
    "Shut down Studio": "关闭 Studio",
    "Source code": "源代码",
    "Source controls unavailable": "源控件不可用",
    "Start frame": "起始帧",
    "Studio server disconnected": "Studio 服务已断开",
    "Target audio bitrate": "目标音频码率",
    "Toggle time format": "切换时间格式",
    "Transcribe Studio asset": "转录 Studio 素材",
    "Transparency as checkerboard": "棋盘格显示透明",
    "Unmute Studio preview": "取消静音 Studio 预览",
    "User Agent": "用户代理",
    "Very High": "非常高",
    "Very Low": "非常低",
    "Video matting": "视频抠像",
    "View all releases on GitHub": "在 GitHub 查看所有版本",
    "View docs": "查看文档",
    "View them on GitHub": "在 GitHub 查看",
    "View usage": "查看用量",
    "Visual Controls": "可视化控件",
    "Zoom and Pan Gestures": "缩放和平移手势",
    "Zoom in": "放大",
    "Zoom out": "缩小",
    "API option": "API 选项",
    "Allow tail": "允许尾部",
    "As registered": "按注册顺序",
    "Annotate with ChatGPT": "用 ChatGPT 标注",
    "Ask AI": "询问 AI",
    "Audio Levels": "音频电平",
    "Average volume": "平均音量",
}

# 含空格的独特短语：这些只可能是 UI 文案，直接按引号字面量替换
SAFE_PHRASES = [k for k in DICT if (" " in k or "..." in k) and len(k) >= 8]
# 这些纯词经核实每个 bundle 里出现次数极少且都是 UI 文案，安全直替
SAFE_WORDS = ["Jobs"]

def patch_text(text):
    count = 0
    # 1) 显示键后的字符串（支持 : 和 =，键名支持数字后缀如 accessibilityLabel3）
    for key in DISPLAY_KEYS:
        pat = re.compile(r'(["\']?' + re.escape(key) + r'\d*["\']?\s*[:=]\s*)(["\'])(.*?)\2')
        def repl(m):
            nonlocal count
            if m.group(3) in DICT:
                count += 1
                return m.group(1) + m.group(2) + DICT[m.group(3)] + m.group(2)
            return m.group(0)
        text = pat.sub(repl, text)
    # 1.5) 三元分支里的显示值： cond ? "English" : "English"
    ternary = re.compile(r'(\?|:)\s*(["\'])(' + '|'.join(re.escape(k) for k in DICT) + r')\2')
    def trepl(m):
        nonlocal count
        count += 1
        return m.group(1) + ' ' + m.group(2) + DICT[m.group(3)] + m.group(2)
    text = ternary.sub(trepl, text)
    # 1.8) 模板字符串前缀：`Timeline zoom (${...})` 这类以词典词开头的模板
    tmpl = re.compile(r'(`)(' + '|'.join(re.escape(k) for k in DICT if ' ' in k) + r')(\s*\$\{)')
    def tmplrepl(m):
        nonlocal count
        count += 1
        return m.group(1) + DICT[m.group(2)] + m.group(3)
    text = tmpl.sub(tmplrepl, text)
    # 2) 独特短语的字面量直替（含空格/省略号；支持引号和反引号；按长度降序避免短词破坏长词）
    for phrase in sorted(SAFE_PHRASES, key=len, reverse=True):
        if phrase not in DICT: continue
        # 先替换完整的带省略号版本
        for variant in [phrase, phrase + '...']:
            zh = DICT[phrase]
            pat = re.compile(r'(["\'`])' + re.escape(variant) + r'\1')
            def repl2(m, v=zh):
                nonlocal count
                count += 1
                return m.group(1) + v + m.group(1)
            text = pat.sub(repl2, text)
    # 2.5) return "X" 形式的显示值
    ret = re.compile(r'(return\s+)(["\'])(' + '|'.join(re.escape(k) for k in DICT) + r')\2')
    def retrepl(m):
        nonlocal count
        count += 1
        return m.group(1) + m.group(2) + DICT[m.group(3)] + m.group(2)
    text = ret.sub(retrepl, text)
    # 2.6) 常见提示语的字面量前缀（拼接句前半段）
    for phrase, zh in [("This sequence is programmatically duplicated ", "此序列是程序化重复的 "),
                       ("Timeline zoom (", "时间轴缩放 (")]:
        pat = re.compile(r'(["\'])' + re.escape(phrase) + r'\1')
        def prepl(m, p=phrase, z=zh):
            nonlocal count
            count += 1
            return m.group(1) + z + m.group(1)
        text = pat.sub(prepl, text)
    # 3) 已核实的纯词 UI 文案直替
    for w in SAFE_WORDS:
        pat = re.compile(r'(["\'])' + re.escape(w) + r'\1')
        text, n = pat.subn(lambda m: m.group(1) + DICT[w] + m.group(1), text)
        count += n
    return text, count

def apply():
    total = 0
    for root, dirs, files in os.walk(STUDIO):
        for fn in files:
            if not fn.endswith((".js", ".mjs")):
                continue
            p = os.path.join(root, fn)
            bak = p + ".zhbak"
            if not os.path.exists(bak):
                shutil.copy2(p, bak)
            s = open(p, encoding="utf-8").read()
            new, n = patch_text(s)
            if n:
                open(p, "w", encoding="utf-8").write(new)
                total += n
    print(f"完成：共替换 {total} 处界面显示文本")

def restore():
    n = 0
    for root, dirs, files in os.walk(STUDIO):
        for fn in files:
            if fn.endswith(".zhbak"):
                p = os.path.join(root, fn[:-6])
                shutil.copy2(os.path.join(root, fn), p)
                os.remove(os.path.join(root, fn))
                n += 1
    print(f"已还原 {n} 个文件到英文原版")

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "apply"
    if cmd == "apply": apply()
    elif cmd == "restore": restore()
    else: print("用法: python scripts/zh-studio.py [apply|restore]")
