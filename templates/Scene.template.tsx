import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";

// 通用场景模板 —— 复制此文件改内容即可。
// 关键：用 useStep/useLineProgress 让画面切换由语音真实区间驱动（lines 已由 Composition 转相对时间）。

type LineRange = { start: number; end: number };
type SceneProps = { duration: number; lines: LineRange[] };

/** 当前落在哪一句语音上（禁止用进度均分！） */
export const useStep = (lines: LineRange[]) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const i = lines.findIndex((l) => t >= l.start && t < l.end);
  return i < 0 ? lines.length - 1 : i;
};

/** 当前句内进度 0→1（驱动数字滚动/淡入等局部动画） */
export const useLineProgress = (lines: LineRange[], step: number) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const l = lines[step];
  if (!l) return 1;
  return Math.max(0, Math.min(1, (t - l.start) / Math.max(0.001, l.end - l.start)));
};

/** 示例：信息点场景 —— 把 items 换成你的主题内容 */
export const InfoScene: React.FC<SceneProps> = ({ lines, duration }) => {
  const step = useStep(lines);
  const lp = useLineProgress(lines, step);
  const items = [
    { title: "要点一", body: "这里写第一点的内容", color: "#2DD4FF" },
    { title: "要点二", body: "这里写第二点的内容", color: "#FFC93C" },
    { title: "要点三", body: "这里写第三点的内容", color: "#FF3B3B" },
  ];
  const it = items[Math.min(step, items.length - 1)];
  return (
    <AbsoluteFill style={{ background: "linear-gradient(135deg,#0A2440,#07172F)", overflow: "hidden" }}>
      <div style={{ position: "absolute", top: 200, left: 150, right: 150,
        opacity: interpolate(lp, [0, 0.12], [0, 1], { extrapolateLeft: "clamp" }),
        transform: `translateY(${interpolate(lp, [0, 0.2], [30, 0], { extrapolateRight: "clamp" })}px)` }}>
        <div style={{ color: it.color, fontSize: 100, fontWeight: 900 }}>{it.title}</div>
        <div style={{ color: "white", fontSize: 52, lineHeight: 1.5, marginTop: 30 }}>{it.body}</div>
      </div>
    </AbsoluteFill>
  );
};

/** 示例：数据场景 —— 数字滚动 + 条形增长（数据动效） */
export const DataScene: React.FC<SceneProps> = ({ lines }) => {
  const step = useStep(lines);
  const lp = useLineProgress(lines, step);
  const data = [
    { org: "机构A", target: 22, unit: "%", bar: 22, note: "数据口径说明" },
    { org: "机构B", target: 100, unit: "万起", bar: 80, note: "数据口径说明" },
  ];
  const d = data[Math.min(step, data.length - 1)];
  const count = d.target * lp;
  const shown = d.unit === "%" ? `${count.toFixed(1)}%` : `${Math.round(count)}${d.unit}`;
  return (
    <AbsoluteFill style={{ background: "linear-gradient(135deg,#0A2440,#06142E)", overflow: "hidden" }}>
      <div style={{ position: "absolute", top: 140, left: 150, color: "#2DD4FF", fontSize: 40 }}>{step+1} · {d.org}</div>
      <div style={{ position: "absolute", top: 260, left: 150, color: "#FFC93C", fontSize: 180,
        fontWeight: 900, fontVariantNumeric: "tabular-nums" }}>{shown}</div>
      <div style={{ position: "absolute", top: 480, left: 150, width: 1200, height: 24,
        background: "#ffffff18", borderRadius: 12 }}>
        <div style={{ width: `${d.bar * lp * 12}px`, height: "100%", background: "#2DD4FF", borderRadius: 12 }} />
      </div>
      <div style={{ position: "absolute", bottom: 240, left: 150, color: "white", fontSize: 48 }}>{d.note}</div>
    </AbsoluteFill>
  );
};
