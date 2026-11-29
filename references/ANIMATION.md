# 画面与音画同步规则（同步闸门）

## 铁律：语音是唯一主轴

**所有时间从配音派生，画面和字幕都是配音的"从属"。**

## 致命 bug 防范（本 skill 踩过的坑，必须记住）

### 坑 1：画面用进度均分 → 抢跑 0.5–0.7 秒
错误做法：`step = Math.floor(progress * N)`（把场景进度均分成 N 份）
正确做法：`step = lines.findIndex(l => t >= l.start && t < l.end)`（语音真实区间）

### 坑 2：Sequence 相对帧 vs 全局秒数错配
`<Sequence>` 内部 `useCurrentFrame()` 是**相对帧**（从 0 开始），`plan.json` 是**全局秒数**。
直接比对 → findIndex 永不命中 → step 恒为最后一句 → 画面全空白、动画全 0。
**修复**：传 lines 给场景前先相对化：
```tsx
const sceneLines = plan.lines
  .filter(l => l.scene === sc.id)
  .map(l => ({ start: l.start - sc.start, end: l.end - sc.start }));
```

### 坑 3：durationInFrames = 0
短片段取整后可能为 0 帧，Remotion 报错。统一用 `Math.max(1, F(end)-F(start))`。

### 坑 4：尾部魔法留白
不要 `duration = cursor + 0.8`。画面时长必须 = 音轨 ffprobe 真实时长。

## 统一取整

```tsx
const FPS = 30;
const F = (sec: number) => Math.round(sec * FPS);
// 相邻片段共享边界：from=F(start), duration=F(end)-F(start)
```

## 音轨

```tsx
<Audio src={staticFile(plan.audio)} />   // 全片一条，不设 playbackRate
```

## 数据动态效果（审美专家要求）

- 数字滚动：`count = target * lineProgress`，`tabular-nums` 等宽
- 条形增长：`width = barPercent * lineProgress`
- 逐条揭示：每条数据在自己的语音句内出现
- **四组数据量纲不同时禁止跨量纲对比柱**，各自独立滚动

## 同步自检脚本（每步必跑）

```python
# 1 相邻句首尾相接
assert all(abs(lines[i]["end"] - lines[i+1]["start"]) < 0.001 for i in range(n-1))
# 2 场景边界=语音边界
# 3 画面时长=音轨时长
assert abs(round(plan["duration"]*fps)/fps - plan["duration"]) < 0.02
# 4 字幕0倒挂0越界（见 SUBTITLE.md）
# 5 动态验证：数据场景两帧数字区/条形区像素差异 > 0
```
