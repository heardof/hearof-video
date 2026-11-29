# 讲解焦点规范（讲到哪高亮哪）

**画面元素多时，讲了某点却所有元素都在动 → 观众不知道看哪。必须：讲到哪，哪突出；其他弱化冻结。**

## 核心规则

1. **唯一真源**：以 plan.json 全局句 index 为准，`FOCUS_MAP[globalIndex] = focusId`，绝对确定、可 seek、无状态
2. **焦点权重 w**：由该句时间窗算 `rise/fall`，`w = min(rise, fall)`，`active = w > 0.5`
3. **焦点态（w=1）**：scale 1.08（细粒度 1.14）、glow 30px、边框 3px、z-index 20、内部微动作 1.15× 正常运行
4. **非焦点（w=0）**：opacity 0.32、saturate 0.32、brightness 0.75、**内部动画冻结**在上次切换前一帧（motionFrame = freeze）
5. **切换**：入 10 帧、出 8 帧、preRoll 6 帧 crossfade，缓动 `Easing.bezier(0.22,1,0.36,1)`

## 代码模式

```tsx
// src/focus.tsx 提供 useFocus(id, lineStart, lines) → { w, active, motionFrame, style }
const f = useFocus("risk-score", lineStart, lines);
<div style={{ ...baseStyle, ...f.style }}>
  <AlertPanel motionFrame={f.motionFrame} />  {/* 非焦点时动画冻结，不抢注意力 */}
</div>
```

**关键**：所有动画组件（日志滚动/曲线/数据流/光标）必须接收 `motionFrame` prop，把 `useCurrentFrame()` 换成 `motionFrame`。否则非焦点元素仍在动。

## ⚠ 必踩坑：字幕层 z-index 必须高于焦点层

焦点钩子 active 时给元素设 `zIndex: 20`，字幕 div 默认无 z-index 会被盖住——
即使字幕在 DOM 里排在场景之后也看不见（攻击链5步字幕消失的真实原因）。
修法：字幕容器显式 `zIndex: 100`（> 焦点层 20 / FocusRing 19）。
验收：渲染后检测字幕区(y≈870-1010)白字像素，应 > 数千。

## ⚠ 必踩坑：焦点包裹 div 必须有显式宽高

若内部 UI 组件用 `position:absolute` 自定位，外层焦点 div 不设 `width/height` 时尺寸为 0，
`scale/opacity/glow` 全部作用在零尺寸盒子上 → **焦点样式完全不可见**（实测差异 0 像素）。
正确写法：`<div style={{ position:"absolute", left, top, width:W, height:H, ...f.style }}>`，
内部组件改用相对坐标 `x={0} y={0}`。

## 集成

- Composition 传 `lineStart={sc.lineIndices[0]}` 给每个场景
- 场景内每个 UI 元素用 `useFocus(自己的id, lineStart, lines)` 决定高亮/弱化
- 23句口播 → 23个焦点元素映射表（见项目 src/focus.tsx 的 FOCUS_MAP）

## 验收

- 讲到某点时，该点放大+glow；同帧其他元素明显变暗变灰且静止
- 同一句内画面不跳步（只有焦点内部微动作）
- 焦点切换与口播句边界对齐（误差<0.05s）
