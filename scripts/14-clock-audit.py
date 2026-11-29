# -*- coding: utf-8 -*-
"""G-CLOCK 时钟一致性闸门：检测过程演示动画是否能用"句内进度"驱动导致步骤循环重播。

根因案例：攻击链5步用 lp=useLP(句内进度) 驱动 floor(lp*5)，
每句话都重播5步→画面来回跳动、口播与画面对不上。

检测：
1. 读取 Scene.tsx，找演示组件（AttackSteps 等）的 lp 参数来源
2. 若传入的是 useLP(句内进度) 且组件内有 floor(lp*N) 做步骤切换 → FAIL
3. 正确做法：步骤由 useStep(当前口播句) 决定；句内 lp 只驱动微动作；
   场景级进度 (step+lp)/lines.length 单调递增
输出 src/clock-report.json；FAIL 则 exit 1。
"""
import os, re, sys, json
sys.stdout.reconfigure(encoding="utf-8")
from common import workdir

def main():
    w = workdir()
    scene = open(os.path.join(w, "src", "Scene.tsx"), encoding="utf-8").read()
    issues = []

    # 找所有 <XxxSteps lp={...} /> 形式的演示组件调用
    for m in re.finditer(r'<(\w*Steps?)\s+lp=\{([^}]+)\}', scene):
        comp, expr = m.group(1), m.group(2).strip()
        # 若传的是裸 lp（句内进度）而非场景级进度 → 检查是否循环
        if expr == "lp":
            # 查该组件定义里是否用 floor(lp*N) 或 %1 做步骤切换
            dm = re.search(r'(?:const|export const)\s+' + comp + r'[\s\S]{0,200}?floor\([^)]*\blp\b[^)]*\*\s*\d|const\s+p\s*=\s*\([^)]*\blp\b[^)]*\)\s*%\s*1', scene)
            if dm:
                issues.append({
                    "component": comp,
                    "problem": "演示组件用句内进度lp驱动步骤切换（floor(lp*N)/%1），每句口播都会重播全部步骤，画面跳动且口播不对位",
                    "fix": "步骤改由useStep(当前口播句)决定；传入场景级单调进度 (step+lp)/lines.length；句内lp只驱动微动作"
                })

    report = {
        "check": "过程演示动画时钟一致性",
        "issues": issues,
        "verdict": "REVISION_REQUIRED" if issues else "PASS",
    }
    json.dump(report, open(os.path.join(w, "src", "clock-report.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    sys.exit(1 if issues else 0)

if __name__ == "__main__":
    main()
