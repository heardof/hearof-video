# -*- coding: utf-8 -*-
"""第0步：视频项目隔离器 —— 每生成一个视频，新建一个完全独立的目录。

隔离原则（爸爸定制）：
  一个视频 = 一个独立目录，所有素材/源码/依赖/配置/产物只为该视频服务，
  不同视频之间零共享、零污染。

用法：
  python scripts/00-init.py <主题名>              # 自动在 <WORKSPACE>/videos/<时间戳-主题名> 建独立目录
  python scripts/00-init.py --dir <完整路径>       # 指定目录
  python scripts/00-init.py --from <已有项目>      # 从已有Remotion项目复制依赖(node_modules)

目录结构：
  <视频目录>/
    ├── config/theme.json      # 该视频专属配置
    ├── src/                   # 该视频专属源码
    ├── public/                # 该视频专属素材（backgrounds/audio/icons/voice）
    ├── scripts/               # 工具脚本副本
    ├── node_modules/          # 该视频专属依赖（从--from复制或符号链接）
    ├── package.json 等        # Remotion项目文件
    └── out/                   # 该视频专属产物
"""
import os, shutil, sys, time, json
from typing import Optional
sys.stdout.reconfigure(encoding="utf-8")
from common import BASE

def make_project(topic: str, target: Optional[str] = None, source_project: Optional[str] = None):
    # 1. 目录名：时间戳-ASCII安全主题名（create-video要求URL友好字符）
    safe = "".join(c if c.isalnum() or c in "-_" else "-" for c in topic).strip("-")[:40]
    if not target:
        # BASE = <plugin>/skills/hearof-video → 上两级是插件根
        # 视频统一放 <workspace>/videos/（与插件同级）
        base = os.path.abspath(BASE)  # 规范化 .../hearof-video（去掉末尾\..）
        plugin_root = os.path.dirname(os.path.dirname(base))   # <plugin-root>
        workspace = os.environ.get("DSH_WORKSPACE") or os.path.dirname(plugin_root)  # 工作区根
        target = os.path.join(workspace, "videos", f"{time.strftime('%Y%m%d-%H%M%S')}-{safe}")
    target = os.path.abspath(target)
    os.makedirs(target, exist_ok=True)

    # 2. 建独立子目录
    for d in ["config", "src", "public", "public/backgrounds", "public/audio",
              "public/icons", "public/voice", "scripts", "out", "research"]:
        os.makedirs(os.path.join(target, d), exist_ok=True)

    # 3. 复制 skill 的配置/脚本/模板/参考文档（每个视频独立副本）
    for name in ["config", "scripts", "templates", "references"]:
        src = os.path.join(BASE, name)
        if os.path.isdir(src):
            dst = os.path.join(target, name)
            if os.path.exists(dst):
                shutil.rmtree(dst)
            shutil.copytree(src, dst)

    # 4. 写该视频专属配置（隔离信息落盘）
    conf_path = os.path.join(target, "config", "theme.json")
    conf = json.load(open(conf_path, encoding="utf-8")) if os.path.exists(conf_path) else {}
    conf["_runtime"] = {
        "workdir": target,
        "topic": topic,
        "createdAt": time.strftime("%Y-%m-%d %H:%M:%S"),
        "isolated": True,
    }
    json.dump(conf, open(conf_path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    # 5. 依赖隔离：从已有项目复制node_modules和项目文件，或生成package.json
    if source_project and os.path.isdir(source_project):
        nm = os.path.join(source_project, "node_modules")
        if os.path.exists(nm):
            dst_nm = os.path.join(target, "node_modules")
            if not os.path.exists(dst_nm):
                print("  复制独立依赖 node_modules（可能较慢）...")
                shutil.copytree(nm, dst_nm)
        for f in ["package.json", "tsconfig.json", "remotion.config.ts", "eslint.config.mjs", ".prettierrc"]:
            src_f = os.path.join(source_project, f)
            if os.path.exists(src_f):
                shutil.copy2(src_f, os.path.join(target, f))
    else:
        # 生成最小 package.json，用户后续 npm i
        pkg = {"name": f"hearof-video-{safe}", "version": "1.0.0", "private": True,
               "dependencies": {"remotion": "4.0.547", "@remotion/cli": "4.0.547",
                                "react": "19.3.1", "react-dom": "19.3.1"}}
        json.dump(pkg, open(os.path.join(target, "package.json"), "w", encoding="utf-8"), indent=2)

    # 6. 写隔离声明（给人看）
    with open(os.path.join(target, "ISOLATION.md"), "w", encoding="utf-8") as f:
        f.write(f"# 视频项目隔离声明\n\n主题：{topic}\n创建：{conf['_runtime']['createdAt']}\n\n"
                f"本目录是完全独立的视频项目：\n"
                f"- config/ 本视频专属配置\n- src/ 本视频专属源码\n"
                f"- public/ 本视频专属素材（背景/音效/图标/配音）\n"
                f"- node_modules/ 本视频专属依赖\n- out/ 本视频专属产物\n\n"
                f"所有内容只为本视频服务，不与其他视频共享。\n")

    # 7. 产出隔离报告
    report = {
        "workdir": target, "topic": topic, "isolated": True,
        "dirs": {d: os.path.isdir(os.path.join(target, d)) for d in
                 ["config", "src", "public", "scripts", "out", "research"]},
        "nodeModules": os.path.isdir(os.path.join(target, "node_modules")),
        "createdAt": conf["_runtime"]["createdAt"],
    }
    json.dump(report, open(os.path.join(target, "src", "isolation-report.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    print(f"\n>>> 独立视频项目已建：{target}")
    print(">>> 所有素材/源码/依赖/产物只属于这个视频")
    return target

def main():
    args = sys.argv[1:]
    topic, target, source = "新视频", None, None
    i = 0
    while i < len(args):
        if args[i] == "--dir" and i + 1 < len(args):
            target = args[i+1]; i += 2
        elif args[i] == "--from" and i + 1 < len(args):
            source = args[i+1]; i += 2
        else:
            topic = args[i]; i += 1
    make_project(topic, target, source)

if __name__ == "__main__":
    main()
