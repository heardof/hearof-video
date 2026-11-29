# -*- coding: utf-8 -*-
"""G-ASSET-USE：核对 public/ 下每个素材在源码中是否被引用。
输入 public/ 下所有 .jpg/.png/.svg/.mp3 + src/*.tsx/*.json
输出 src/asset-usage.json；未引用素材>0 则 exit 1。
"""
import os, sys, json
from common import workdir

MEDIA_EXT = (".jpg", ".jpeg", ".png", ".webp", ".svg", ".mp3", ".wav")

def main():
    w = workdir(); pub = os.path.join(w, "public"); src = os.path.join(w, "src")
    # 汇总源码文本（tsx + json）
    corpus = ""
    for root, _, files in os.walk(src):
        for f in files:
            if f.endswith((".tsx", ".ts", ".json")):
                corpus += open(os.path.join(root, f), encoding="utf-8", errors="ignore").read()
    items, orphan = [], []
    for root, _, files in os.walk(pub):
        for f in files:
            if not f.lower().endswith(MEDIA_EXT):
                continue
            rel = os.path.relpath(os.path.join(root, f), pub).replace("\\", "/")
            fname = f
            # 引用判定：文件名出现 / staticFile('路径') 出现
            used = (fname in corpus) or (rel in corpus) or (rel.split("/")[-1] in corpus)
            items.append({"path": rel, "used": used})
            if not used:
                orphan.append(rel)
    report = {"total": len(items), "used": len(items)-len(orphan),
              "orphan": orphan, "pass": len(orphan) == 0}
    json.dump(report, open(os.path.join(src, "asset-usage.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    print(("✅ 全部素材已使用" if report["pass"] else f"⚠ 未使用素材 {len(orphan)} 个: {orphan}"))
    sys.exit(0 if report["pass"] else 1)

if __name__ == "__main__":
    main()
