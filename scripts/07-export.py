# -*- coding: utf-8 -*-
"""第8步：安全导出MP4 + 验证（渲染闸门）"""
import os, subprocess, sys, glob
from common import cfg, step_banner, workdir

def main():
    work = workdir()
    step_banner(8, "导出",
        "按配置的安全参数导出MP4，并验证时长/编码/抽帧",
        "播放成片，满意就交付，不满意说哪段要改",
        "step8_导出 全部字段")
    cid = cfg("step1_主题.compositionId", "ScienceVideo")
    out = os.path.join(work, "out", "final.mp4")
    os.makedirs(os.path.dirname(out), exist_ok=True)

    cmd = [
        "npx", "remotion", "render", "src/index.ts", cid, out,
        "--codec=" + cfg("step8_导出.codec", "h264"),
        "--crf=" + str(cfg("step8_导出.crf", 20)),
        "--x264-preset=" + cfg("step8_导出.preset", "veryfast"),
        "--pixel-format=" + cfg("step8_导出.pixelFormat", "yuv420p"),
        "--audio-codec=" + cfg("step8_导出.audioCodec", "aac"),
        "--sample-rate=24000",
        "--image-format=jpeg", "--jpeg-quality=80",
        "--concurrency=" + str(cfg("step8_导出.concurrency", 4)),
    ]
    if not cfg("step8_导出.parallelEncoding", False):
        cmd.append("--disallow-parallel-encoding")
    if not cfg("step8_导出.bundleCache", True):
        cmd.append("--bundle-cache=false")
    cmd.extend(["--overwrite"])

    print("导出命令：", " ".join(cmd))
    print(">>> 若导出失败，详见 references/EXPORT.md 的排查清单")
    subprocess.run(cmd, cwd=work, check=True)

    # 验证
    ffmpeg = None
    hits = glob.glob(os.path.join(work, "node_modules", "@remotion", "compositor-*", "ffmpeg.exe"))
    if hits:
        ffmpeg = hits[0]
    print(f"\n成片：{out}")
    if os.path.exists(out):
        print(f"大小：{os.path.getsize(out)/1024/1024:.1f} MB")
    if ffmpeg:
        r = subprocess.run([ffmpeg, "-i", out], capture_output=True, text=True)
        for line in r.stderr.splitlines():
            if "Duration" in line or "Stream #" in line:
                print("  " + line.strip())
    print(">>> 播放验收，详见 references/EXPORT.md")

if __name__ == "__main__":
    main()
