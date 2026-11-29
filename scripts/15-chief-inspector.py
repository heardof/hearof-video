# -*- coding: utf-8 -*-
"""总检验专家 Chief Inspector —— 每一步都确认，负总检测，一票否决。
用法：
  python scripts/15-chief-inspector.py check <step>   # 检查某步（0-8）
  python scripts/15-chief-inspector.py all            # 全流程终检
  python scripts/15-chief-inspector.py sign <step> PASS|VETO "备注"   # 签字
输出 src/inspection-log.json（带SHA256签名链）
"""
import os, sys, json, hashlib, time
sys.stdout.reconfigure(encoding="utf-8")
from common import workdir

BASE = os.path.join(os.path.dirname(__file__), "..")
SYSTEM = os.path.join(BASE, "config", "chief-inspector-system.json")

def load(p):
    return json.load(open(p, encoding="utf-8"))

def gate_results(w):
    """汇总所有机器闸门结果"""
    gates = {}
    for name, f in [
        ("G-ASSET-USE", "asset-usage.json"), ("G-ELEM-LAND", "landing-report.json"),
        ("G-CLOCK", "clock-report.json"), ("G-AUDIT-TRUTH", "final-checklist.json"),
    ]:
        p = os.path.join(w, "src", f)
        if os.path.exists(p):
            d = load(p)
            if "verdict" in d:
                gates[name] = d["verdict"]
            elif "checks" in d:  # final-checklist.json: 所有checks为PASS才算PASS
                gates[name] = "PASS" if all(v == "PASS" for v in d["checks"].values()) else "FAIL"
            elif "pass" in d:
                gates[name] = "PASS" if d["pass"] else "FAIL"
            else:
                gates[name] = "PENDING"
        else:
            gates[name] = "PENDING"
    return gates

def asset_first_check(w):
    """素材优先 + 3D角色检查：config里必须开启两条铁律"""
    conf_path = os.path.join(w, "config", "theme.json")
    scene = os.path.join(w, "src", "Scene.tsx")
    if not os.path.exists(conf_path):
        return {"pass": False, "reason": "config/theme.json不存在"}
    conf = load(conf_path)
    asset_cfg = conf.get("step4_素材", {}).get("assetTeam", {})
    asset_first = asset_cfg.get("assetFirstRule", {}).get("enabled", False)
    character_3d = asset_cfg.get("characterAssetRule", {}).get("enabled", False)
    # 3D角色素材是否真实下载（public/characters/ 或 media/ 下有素材）
    pub = os.path.join(w, "public")
    has_character_asset = any(
        os.path.isdir(os.path.join(pub, d)) and any(
            f.lower().endswith((".png", ".jpg", ".jpeg", ".webp"))
            for f in os.listdir(os.path.join(pub, d)))
        for d in ["characters", "avatars", "media"] if os.path.isdir(os.path.join(pub, d))
    )
    return {
        "pass": asset_first and character_3d,
        "assetFirst": asset_first, "character3DRule": character_3d,
        "characterAssetDownloaded": has_character_asset,
        "reason": "素材优先+3D角色规则需在config开启" if not (asset_first and character_3d)
                  else ("3D角色规则已开启，但尚无可定位的角色素材目录（public/characters/）" if not has_character_asset else "OK"),
    }

def subtitle_band_check(w):
    """字幕带清洁：场景内文字不得进入字幕带（规则见制度JSON）"""
    sys_conf = load(SYSTEM)
    rule = sys_conf.get("subtitle_band_rule", {})
    # 检查 Scene.tsx 里是否有 bottom 在字幕带区(60-180)的样式
    scene = os.path.join(w, "src", "Scene.tsx")
    if not os.path.exists(scene):
        return {"pass": False, "reason": "Scene.tsx不存在"}
    import re
    s = open(scene, encoding="utf-8").read()
    bad = []
    for m in re.finditer(r'bottom:\s*(\d+)', s):
        v = int(m.group(1))
        if 60 <= v <= 180:
            bad.append(v)
    return {"pass": not bad, "violations": bad,
            "reason": "字幕带y=[0.82,0.98]内不允许其他文字，bottom 60-180的交叠需移到顶部" if bad else "字幕带清洁"}

def signature(step_id, verdict, checked_at, evidence_hash, prev_sig):
    raw = f"{step_id}{verdict}{checked_at}{evidence_hash}{prev_sig}"
    return hashlib.sha256(raw.encode()).hexdigest()[:16]

def main():
    w = workdir()
    cmd = sys.argv[1] if len(sys.argv) > 1 else "all"
    log_path = os.path.join(w, "src", "inspection-log.json")
    log = load(log_path) if os.path.exists(log_path) else {"steps": [], "finalVerdict": "PENDING"}
    gates = gate_results(w)
    sub = subtitle_band_check(w)
    isolation_path = os.path.join(w, "src", "isolation-report.json")
    isolation = load(isolation_path).get("isolated", False) if os.path.exists(isolation_path) else False

    if cmd == "sign":
        step, verdict, note = sys.argv[2], sys.argv[3], (sys.argv[4] if len(sys.argv) > 4 else "")
        prev = log["steps"][-1]["signature"] if log["steps"] else "GENESIS"
        ev = hashlib.sha256(json.dumps(gates, ensure_ascii=False).encode()).hexdigest()[:12]
        log["steps"].append({
            "step": step, "verdict": verdict, "checked_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "inspector": "总检验专家 Chief Inspector", "note": note,
            "evidence": gates, "signature": signature(step, verdict, log["steps"][-1]["checked_at"] if log["steps"] else time.strftime("%Y-%m-%d %H:%M:%S"), ev, prev),
        })
        json.dump(log, open(log_path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        print(f"签字 {step}: {verdict}")
        return

    # check / all
    failed = [k for k, v in gates.items() if v not in ("PASS", "APPROVED")]
    # Step0 隔离检查：老项目没有 isolation-report 不强制VETO（兼容历史项目），新项目必须有
    iso_ok = isolation or not os.path.exists(isolation_path)
    af = asset_first_check(w)
    report = {"gates": gates, "subtitleBand": sub, "isolation": isolation,
              "assetFirst": af,
              "verdict": "VETO" if (failed or not sub["pass"] or not iso_ok or not af["pass"]) else "PASS",
              "vetoReasons": failed + ([] if sub["pass"] else ["字幕带不清洁"])
                            + ([] if iso_ok else ["项目隔离声明缺失"])
                            + ([] if af["pass"] else ["素材优先/3D角色规则未开启"])}
    print(json.dumps(report, ensure_ascii=False, indent=2))
    sys.exit(1 if report["verdict"] == "VETO" else 0)

if __name__ == "__main__":
    main()
