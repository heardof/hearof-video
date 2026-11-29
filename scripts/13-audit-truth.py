# -*- coding: utf-8 -*-
"""G-AUDIT-TRUTH：检查所有 APPROVED 是否有机器证据文件支撑，杜绝口头过关。"""
import os, sys, json
from common import workdir

def main():
    w = workdir(); src = os.path.join(w, "src")
    checklist_p = os.path.join(src, "final-checklist.json")
    if not os.path.exists(checklist_p):
        print("缺 final-checklist.json"); sys.exit(1)
    cl = json.load(open(checklist_p, encoding="utf-8"))["checks"]
    # 元素落地 / 素材使用 两项必须由脚本结果自动写入，不接受人工 PASS
    auto_keys = {"元素落地率达标": "landing-report.json", "素材引用率100%": "asset-usage.json"}
    problems = []
    for k, evidence in auto_keys.items():
        ep = os.path.join(src, evidence)
        ok = False
        if os.path.exists(ep):
            d = json.load(open(ep, encoding="utf-8"))
            ok = d.get("verdict") == "PASS" if "verdict" in d else d.get("pass") is True
        if cl.get(k) == "PASS" and not ok:
            problems.append(f"{k} 被人工标记 PASS 但无脚本证据")
    print("审核可信度:", "PASS" if not problems else problems)
    sys.exit(1 if problems else 0)

if __name__ == "__main__":
    main()
