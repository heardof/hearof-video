# -*- coding: utf-8 -*-
"""自动化中文化：生成项目后自动打补丁 + 清 webpack 缓存，让 Studio 界面变中文
自动调用（hearof-video 第5步画面静态稿生成后运行）
"""
import os, shutil, subprocess, sys
from common import workdir, step_banner

def main():
    work = workdir()
    step_banner(8, "Studio 中文化",
        "自动给新项目的 Studio 打中文补丁 + 清缓存",
        "打开 Studio 确认界面是中文",
        "若不需要中文可跳过本脚本")
    script = os.path.join(os.path.dirname(__file__), "zh-studio.py")
    if not os.path.exists(script):
        print("找不到 zh-studio.py，跳过中文化")
        return

    # 1. 打补丁
    r = subprocess.run([sys.executable, script, "apply"], cwd=os.path.dirname(__file__),
                       capture_output=True, text=True)
    print("  补丁:", (r.stdout or r.stderr).strip()[-200:])

    # 2. 清 webpack 缓存（关键：不清不生效）
    cache = os.path.join(work, "node_modules", ".cache", "webpack", "remotion-development-4.0.547")
    if os.path.exists(cache):
        shutil.rmtree(cache)
        print("  已清 webpack 缓存")
    else:
        print("  无 webpack 缓存（首次运行，无需清理）")

    print("\n>>> Studio 下次启动即为中文界面。")
    print(">>> 还原英文：python scripts/zh-studio.py restore")

if __name__ == "__main__":
    main()
