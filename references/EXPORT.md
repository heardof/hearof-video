# 导出规则（渲染闸门）

## 安全导出命令（已实测跑通 4995 帧）

```bash
cd <工作目录>
npx remotion render src/index.ts <CompositionId> out/final.mp4 \
  --codec=h264 --crf=20 --x264-preset=veryfast --pixel-format=yuv420p \
  --audio-codec=aac --sample-rate=24000 \
  --image-format=jpeg --jpeg-quality=80 \
  --concurrency=4 --disallow-parallel-encoding \
  --bundle-cache=false --overwrite
```

## 参数为什么这样设

| 参数 | 原因 |
|---|---|
| `--concurrency=4` | 默认并发全开会吃爆内存，Chrome 被系统杀掉 |
| `--disallow-parallel-encoding` | 并行编码叠加高内存，禁掉更稳 |
| `--bundle-cache=false` | 若改过 node_modules（如中文化补丁），脏缓存会污染 bundle |
| `--sample-rate=24000` | 对齐 edge-tts 源采样率（24kHz），避免重采样 |
| `--crf=20 --x264-preset=veryfast` | 质量与速度平衡，别用 placebo/veryslow |
| crf 与 video-bitrate 二选一 | 同时设会冲突 |

## 常见失败原因排查

1. **内存爆**：`Target closed` / `Browser has been closed` → 降并发到 2–4
2. **脏缓存**：`Module not found` 或卡在 Bundling → `--bundle-cache=false` 或清 `node_modules/.cache/webpack/remotion-production-*`
3. **编码参数冲突**：crf 与 bitrate 同设 → 二选一
4. **坏帧**：用 `--frames=0-499` 分段二分定位
5. **磁盘空间**：`df -h` 确认

## 导出后验证（必做）

```bash
ffmpeg -i out/final.mp4 2>&1 | grep -E 'Duration|Stream'
# Duration 必须 ≈ 音轨真实时长
# 必须有 Video: h264 和 Audio: aac 两条流
ffmpeg -y -ss 90 -i out/final.mp4 -frames:v 1 out/verify.png
# 抽帧用 PIL 检查亮像素 >0.5%，确认不是黑屏
```

## 降级方案

若 MP4 直接导出失败：
1. 单独导音频：`--codec=wav --audio-codec=pcm-16`
2. 导帧序列：`--sequence --image-format=jpeg`
3. 合成：`ffmpeg -framerate 30 -i element-%04d.jpg -i audio.wav -c:v libx264 -crf 20 -c:a aac -shortest final.mp4`
