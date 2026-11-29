# -*- coding: utf-8 -*-
"""hearof-video 一键编排器：按顺序跑全部步骤，每步前校验前置产物，缺就明确报错。

用法：
  python scripts/run.py all           # 跑全部（会在5个拍板点停下等用户）
  python scripts/run.py 00            # 只跑第0步
  python scripts/run.py 05            # 只跑第5步
  python scripts/run.py check         # 只检查当前产物状态，不执行
"""
import os, sys, subprocess, json
from common import load_config

BASE = os.path.join(os.path.dirname(__file__), "..")
SCRIPTS = os.path.dirname(__file__)

# 步骤定义：(编号, 脚本, 前置产物列表, 产出物列表, 说明)
STEPS = [
    ("00", "00-init.py", [], ["_runtime.workdir"], "初始化工作目录"),
    ("01", "01-outline.py", [], ["config/expert-prompts.json"], "内容专家团prompt"),
    ("02", "02-data.py", [], ["src/research-data.json"], "数据核实"),
    ("02b", "02b-voice-lines.py", [], ["src/voice-lines.json"], "口播行生成"),
    ("03", "03-assets.py", ["src/storyboard.json"], ["src/asset-review.json"], "素材收集"),
    ("03b", "03b-scene-gen.py", ["src/storyboard.json"], ["src/Scene.tsx"], "画面代码生成"),
    ("04", "04-voice.py", ["src/voice-lines.json"], ["public/audio/narration-full.mp3"], "配音"),
    ("05a", "05a-screen-text.py", ["src/Scene.tsx"], ["src/screen-text.json"], "画面文字审核"),
    ("05", "05-plan.py", ["src/voice-lines.json"], ["src/plan.json"], "精确时间轴"),
    ("06", "06-subtitles.py", ["src/plan.json", "src/voice-lines.json"], ["src/subtitles.json"], "字幕"),
    ("08", "08-localize.py", [], [], "Studio中文化"),
    ("07", "07-export.py", ["src/plan.json", "src/subtitles.json"], ["out/final.mp4"], "导出"),
]

def work():
    return load_config().get("_runtime", {}).get("workdir", "")

def artifact_path(rel):
    """前置产物在工作目录（去掉src/config/public前缀则相对工作目录）"""
    w = work()
    if not w:
        return None
    return os.path.join(w, rel)

def check_artifacts(rel_list, label):
    missing = []
    for rel in rel_list:
        p = artifact_path(rel)
        if not p or not os.path.exists(p):
            missing.append(rel)
    if missing:
        print(f"  [{label}] 缺少前置产物: {', '.join(missing)}")
        return False
    return True

def run_step(step):
    num, script, needs, outputs, desc = step
    print(f"\n{'='*60}\n步骤 {num}: {desc}\n{'='*60}")
    if not check_artifacts(needs, num):
        print(f"  → 请先生成上述产物再运行 {script}")
        return False
    path = os.path.join(SCRIPTS, script)
    if not os.path.exists(path):
        print(f"  → 找不到脚本 {script}")
        return False
    r = subprocess.run([sys.executable, path])
    if r.returncode != 0:
        print(f"  → {script} 执行失败（exit {r.returncode}）")
        return False
    # 产出校验
    if outputs:
        missing = [o for o in outputs if not artifact_path(o) or not os.path.exists(artifact_path(o))]
        if missing:
            print(f"  ⚠ 声称产出但未找到: {', '.join(missing)}")
    return True

def main():
    arg = sys.argv[1] if len(sys.argv) > 1 else "check"
    if arg == "check":
        print("=== 当前产物状态 ===")
        for num, script, needs, outputs, desc in STEPS:
            status = "OK" if check_artifacts(outputs, num) else "待生成"
            print(f"  {num:4s} {desc:20s} {status}")
        return
    if arg == "all":
        for step in STEPS:
            if not run_step(step):
                print("\n流程中断。修复上面问题后重跑，或从中断步骤继续。")
                break
        return
    for step in STEPS:
        if step[0] == arg:
            run_step(step)
            return
    print("未知步骤。可用: all / check / " + " / ".join(s[0] for s in STEPS))

if __name__ == "__main__":
    main()
