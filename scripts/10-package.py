# -*- coding: utf-8 -*-
"""P2修复：发布打包 + 回滚机制
  python scripts/10-package.py pack          # 打包成可发布的skill zip
  python scripts/10-package.py snapshot      # 给当前项目做回滚快照
  python scripts/10-package.py rollback      # 回滚到最近快照
"""
import os, sys, shutil, zipfile, json, time
from common import workdir, BASE

def pack():
    out = os.path.join(os.path.dirname(BASE), "hearof-video-v1.0.0.zip")
    skip = {"__pycache__", ".pyc", "expert-prompts.json", ".git"}
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for root, dirs, files in os.walk(BASE):
            dirs[:] = [d for d in dirs if d not in skip]
            for f in files:
                if f.endswith(".pyc"):
                    continue
                p = os.path.join(root, f)
                z.write(p, os.path.join("hearof-video", os.path.relpath(p, BASE)))
    print(f"发布包：{out} ({os.path.getsize(out)//1024}KB)")

def snapshot():
    work = workdir()
    snap_dir = os.path.join(work, ".snapshots")
    os.makedirs(snap_dir, exist_ok=True)
    name = time.strftime("%Y%m%d-%H%M%S")
    dst = os.path.join(snap_dir, name)
    os.makedirs(dst)
    for item in ["src", "public", "config", "scripts"]:
        s = os.path.join(work, item)
        if os.path.exists(s):
            shutil.copytree(s, os.path.join(dst, item), dirs_exist_ok=True)
    json.dump({"name": name, "time": time.strftime("%Y-%m-%d %H:%M:%S")},
              open(os.path.join(snap_dir, "latest.json"), "w"), ensure_ascii=False)
    print(f"快照：{dst}")

def rollback():
    work = workdir()
    snap_dir = os.path.join(work, ".snapshots")
    latest = os.path.join(snap_dir, "latest.json")
    if not os.path.exists(latest):
        print("没有快照，无法回滚")
        return
    name = json.load(open(latest))["name"]
    src = os.path.join(snap_dir, name)
    for item in ["src", "public", "config", "scripts"]:
        s = os.path.join(src, item)
        d = os.path.join(work, item)
        if os.path.exists(s):
            if os.path.exists(d):
                shutil.rmtree(d)
            shutil.copytree(s, d)
    print(f"已回滚到快照：{name}")

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "pack"
    {"pack": pack, "snapshot": snapshot, "rollback": rollback}.get(cmd, pack)()
