# -*- coding: utf-8 -*-
"""F4修复：素材收集专家团执行器 —— 从分镜详案的元素清单自动生成采购单并下载
素材不是随便下：按内容+分镜元素找，实测筛选，审美+总导演审核（审核记录落盘）。
"""
import json, os, subprocess
from common import cfg, step_banner, workdir

SOURCES = {
    "pexels": "https://images.pexels.com/photos/{id}/pexels-photo-{id}.jpeg?w=1920",
    "unsplash": "https://images.unsplash.com/photo-{id}?w=1920&q=80",
    "mixkit": "https://assets.mixkit.co/active_storage/sfx/{id}/{id}-preview.mp3",
    "tabler": "https://cdn.jsdelivr.net/npm/@tabler/icons@3.17.0/icons/outline/{id}.svg",
}

def check_image(path):
    try:
        from PIL import Image
        import colorsys
        im = Image.open(path).convert("RGB")
        w, h = im.size
        px = list(im.resize((10, 10)).getdata())
        avg = tuple(sum(p[i] for p in px)//len(px) for i in range(3))
        br = sum(avg)/3
        hue = colorsys.rgb_to_hsv(*[x/255 for x in avg])[0]*360
        # 规则：横图 + 亮度<110 + 冷蓝优先
        flag = "OK" if (w/h > 1 and br < 110) else "REVIEW"
        return {"size": f"{w}x{h}", "brightness": round(br), "hue": round(hue), "flag": flag}
    except Exception as e:
        return {"error": str(e)}

def main():
    work = workdir()
    step_banner(4, "素材收集专家团（F4修复）",
        "从分镜元素清单生成采购单→下载→实测→生成审核记录",
        "看素材清单实测数据；审美专家团+总导演审核结果",
        "分镜元素清单、素材站")
    storyboard = os.path.join(work, "src", "storyboard.json")
    pub = os.path.join(work, "public")
    for d in ["backgrounds", "audio", "icons"]:
        os.makedirs(os.path.join(pub, d), exist_ok=True)

    # 从分镜元素清单自动推导采购需求
    manifest = []
    if os.path.exists(storyboard):
        data = json.load(open(storyboard, encoding="utf-8"))
        scenes = data.get("scenes", data) if isinstance(data, dict) else data
        for si, sc in enumerate(scenes):
            bg = sc.get("background", {})
            if bg.get("assetId") or bg.get("imageId"):
                manifest.append({"type": bg.get("source", "pexels"), "id": bg.get("assetId") or bg.get("imageId"),
                                 "name": f"s{si+1}_bg", "dir": "backgrounds", "scene": sc.get("id", f"s{si+1}")})
            for it in sc.get("subjects", []):
                if it.get("assetId"):
                    manifest.append({"type": it.get("source", "pexels"), "id": it["assetId"],
                                     "name": f"s{si+1}_{it.get('name','subject')}", "dir": "backgrounds",
                                     "scene": sc.get("id", f"s{si+1}")})
            for au in sc.get("audio", []):
                if au.get("assetId"):
                    manifest.append({"type": "mixkit", "id": au["assetId"],
                                     "name": f"s{si+1}_{au.get('name','sfx')}", "dir": "audio",
                                     "scene": sc.get("id", f"s{si+1}")})

    # 也读配置里的手工 manifest
    manual = cfg("step4_素材.manifest", [])
    manifest += manual

    if not manifest:
        print("没有素材需求：分镜详案里没有 assetId，配置 manifest 也为空。")
        print(">>> 请分镜专家团在元素清单里标注 assetId（Pexels/Unsplash/Mixkit 的图片/音效ID）")
        return

    review = []
    for m in manifest:
        tpl = SOURCES.get(m["type"])
        if not tpl:
            continue
        url = tpl.format(id=m["id"])
        ext = "svg" if m["type"] == "tabler" else ("mp3" if m["type"] == "mixkit" else "jpg")
        out = os.path.join(pub, m.get("dir", "backgrounds"), f"{m['name']}.{ext}")
        r = subprocess.run(["curl", "-s", "-L", "--max-time", "40", "-o", out, url])
        size = os.path.getsize(out) if os.path.exists(out) else 0
        info = check_image(out) if ext == "jpg" else {"size": f"{size}B"}
        flag = info.get("flag", "OK" if size > 1000 else "FAIL")
        review.append({"scene": m.get("scene", ""), "name": m["name"], "source": m["type"],
                       "url": url, "metrics": info,
                       "aestheticVerdict": "PENDING", "directorVerdict": "PENDING",
                       "flag": flag})
        print(f"  {m['name']}: {info}")

    out = os.path.join(work, "src", "asset-review.json")
    json.dump({"items": review, "aestheticTeam": "待审", "chiefDirector": "待审"},
              open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"\n素材审核记录 → {out}")
    print(">>> 审美专家团 + 总导演需把 verdict 改为 APPROVED/REJECT；REJECT 的重新找")

if __name__ == "__main__":
    main()
