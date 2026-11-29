# -*- coding: utf-8 -*-
"""G-ELEM-LAND / G-TRANS：分镜元素落地 + 转场连贯性自动审计。
输入 src/storyboard.json + src/Scene.tsx(+Composition.tsx)
输出 src/landing-report.json；任一 FAIL 则 exit 1 阻断流程。
"""
import json, os, re, sys
from common import workdir

THRESHOLD = 0.80          # 每场元素落地率阈值
PLACEHOLDER_HINT = ["placeholder", "{it.label}", "it.label", "占位"]  # 占位符渲染特征

def load(p):
    return json.load(open(p, encoding="utf-8"))

def norm(s):
    """中英文元素名归一：去空格/符号，用于模糊匹配代码里的组件名或注释锚点"""
    return re.sub(r"[^0-9a-zA-Z\u4e00-\u9fff]", "", (s or "").lower())

def main():
    w = workdir(); src = os.path.join(w, "src")
    sb = load(os.path.join(src, "storyboard.json"))
    code = open(os.path.join(src, "Scene.tsx"), encoding="utf-8").read()
    comp = open(os.path.join(src, "Composition.tsx"), encoding="utf-8").read()
    scenes = sb.get("scenes", sb) if isinstance(sb, dict) else sb
    code_n = norm(code)

    report = {"threshold": THRESHOLD, "scenes": [], "transition": {}, "verdict": "PASS"}
    for sc in scenes:
        sid = sc.get("id", "?")
        # 收集该场承诺的所有元素：subjects + decorations + dataViz
        promised = []
        for key in ("subjects", "decorations", "dataViz"):
            for it in sc.get(key, []) or []:
                promised.append((key, it.get("name") or it.get("type") or "?", it.get("desc", "")))
        landed, missing = [], []
        for key, name, desc in promised:
            n = norm(name)
            # 判定落地：元素名出现在代码，或 desc 里的关键特征词（取前12字归一）出现
            feature = norm(desc[:12]) if desc else ""
            hit = (n and n in code_n) or (len(feature) >= 4 and feature in code_n)
            # 占位符渲染反模式：代码里只有 it.label 这种写法 → 不认可为落地
            anti = any(h in code for h in PLACEHOLDER_HINT) and key == "subjects"
            (landed if (hit and not anti) else missing).append(name)
        rate = len(landed)/len(promised) if promised else 1.0
        report["scenes"].append({
            "id": sid, "promised": len(promised), "landed": len(landed),
            "rate": round(rate, 3), "missing": missing,
            "pass": rate >= THRESHOLD and not (anti and promised)
        })

    # 转场：Composition.tsx 是否用 Transition/Transitions；camera 字段是否被消费
    has_transition = bool(re.search(r"<Transitions|Transition\b|transitionDuration|<Transition", comp))
    has_camera = "camera" in code or "rotation" in code or "translate" in code
    camera_promised = any("camera" in sc for sc in scenes)
    report["transition"] = {
        "hasTransitionComponent": has_transition,
        "cameraFieldConsumed": (not camera_promised) or has_camera,
        "pass": has_transition and ((not camera_promised) or has_camera)
    }

    bad = [s for s in report["scenes"] if not s["pass"]]
    if bad or not report["transition"]["pass"]:
        report["verdict"] = "REVISION_REQUIRED"
    json.dump(report, open(os.path.join(src, "landing-report.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    sys.exit(1 if report["verdict"] != "PASS" else 0)

if __name__ == "__main__":
    main()
