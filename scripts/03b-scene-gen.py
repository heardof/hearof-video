# -*- coding: utf-8 -*-
"""F2/F5修复：从分镜详案 storyboard.json 生成 Scene.tsx（画面代码）
让 05a-screen-text.py 有东西可提取；画面文字先于口播字幕出现。

输入：src/storyboard.json（分镜专家团的详细元素清单）
输出：src/Scene.tsx
"""
import json, os
from common import workdir, step_banner

def ts_str(s):
    return json.dumps(s, ensure_ascii=False)

def gen_scene(scenes):
    """按分镜元素清单生成场景组件代码"""
    parts = ['''import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";

type LineRange = { start: number; end: number };
type SceneProps = { duration: number; lines: LineRange[] };

const useStep = (lines: LineRange[]) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const i = lines.findIndex((l) => t >= l.start && t < l.end);
  return i < 0 ? lines.length - 1 : i;
};
const useLineProgress = (lines: LineRange[], step: number) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const l = lines[step];
  if (!l) return 1;
  return Math.max(0, Math.min(1, (t - l.start) / Math.max(0.001, l.end - l.start)));
};
''']

    for idx, sc in enumerate(scenes):
        comp_name = "Scene" + str(idx + 1)
        bg = sc.get("background", {})
        bg_type = bg.get("type", "gradient")
        if bg_type == "gradient":
            bg_style = f'background: "{bg.get("css", "radial-gradient(circle at 50% 45%,#123A6B,#06142E 72%)")}"'
        else:
            bg_style = 'background: "#0A1F44"'
        texts = sc.get("texts", [])
        text_js = ",\n".join(
            f'    {{ content: {ts_str(t.get("content", ""))}, size: {t.get("size", 60)}, color: {ts_str(t.get("color", "#FFFFFF"))}, pos: {ts_str(t.get("pos", "center"))} }}'
            for t in texts)
        items = sc.get("subjects", [])
        item_js = ",\n".join(
            f'    {{ label: {ts_str(it.get("name", "元素"))}, type: {ts_str(it.get("type", "shape"))} }}'
            for it in items)
        parts.append(f'''
export const {comp_name}: React.FC<SceneProps> = ({{ lines }}) => {{
  const step = useStep(lines);
  const lp = useLineProgress(lines, step);
  const texts = [
{text_js or '    { content: "", size: 60, color: "#FFFFFF", pos: "center" }'}
  ];
  const items = [
{item_js or '    { label: "主体", type: "shape" }'}
  ];
  return <AbsoluteFill style={{{{{bg_style}, overflow: "hidden"}}}}>
    {{items.map((it, i) => <div key={{i}} style={{{{ position: "absolute", left: 100 + i * 200, top: 300,
      fontSize: 90, opacity: 0.85, transform: `translateY(${{interpolate(lp, [0, 0.2], [30, 0], {{extrapolateRight: "clamp"}})}}px)` }}}}>{{it.label}}</div>)}}
    {{texts.map((t, i) => <div key={{i}} style={{{{ position: "absolute",
      left: t.pos === "center" ? 120 : 150, right: t.pos === "center" ? 120 : "auto",
      top: t.pos === "top" ? 130 : t.pos === "bottom" ? 820 : 500,
      textAlign: "center", color: t.color, fontSize: t.size, fontWeight: 800,
      opacity: interpolate(lp, [0, 0.12], [0, 1], {{extrapolateLeft: "clamp"}}) }}}}>{{t.content}}</div>)}}
  </AbsoluteFill>;
}};
''')
    # 导出映射
    parts.append("\nexport const SCENE_COMPONENTS: Record<string, React.FC<SceneProps>> = {\n")
    for idx, sc in enumerate(scenes):
        parts.append(f'  {ts_str(sc.get("id", "scene" + str(idx + 1)))}: Scene{idx + 1},\n')
    parts.append("};\n")
    return "".join(parts)

def main():
    work = workdir()
    step_banner(3, "画面代码生成（F2/F5修复）",
        "从分镜详案生成 Scene.tsx（画面静态稿），此时不生成口播字幕",
        "看生成的画面是否包含分镜要求的全部元素",
        "分镜元素清单")
    src = os.path.join(work, "src", "storyboard.json")
    out = os.path.join(work, "src", "Scene.tsx")
    if not os.path.exists(src):
        print(f"需要分镜详案：{src}")
        print('格式：{"scenes":[{"id":"s1","background":{"type":"gradient","css":"..."},"texts":[{"content":"...","size":60,"color":"#fff","pos":"center"}],"subjects":[{"name":"信封","type":"shape"}]}]}')
        return
    data = json.load(open(src, encoding="utf-8"))
    scenes = data.get("scenes", data) if isinstance(data, dict) else data
    code = gen_scene(scenes)
    open(out, "w", encoding="utf-8").write(code)
    print(f"生成 {len(scenes)} 个场景 → {out}")
    print(">>> 现在可以跑 05a-screen-text.py 提取画面文字给爸爸审核了")
    print(">>> 爸爸确认画面文字后，才进入配音和字幕")

if __name__ == "__main__":
    main()
