import React from "react";
import { AbsoluteFill, Audio, Sequence, staticFile, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { InfoScene, DataScene } from "./Scene";
import plan from "./plan.json";
import subtitles from "./subtitles.json";

const FPS = 30;
const F = (sec: number) => Math.round(sec * FPS);

const SCENE_MAP: Record<string, React.FC<{ duration: number; lines: { start: number; end: number }[] }>> = {
  main: InfoScene,
  data: DataScene,
};

const Subtitle: React.FC<{ lines: string[] }> = ({ lines }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const appear = interpolate(frame, [0, 0.15 * fps], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return <div style={{ position: "absolute", left: 192, right: 192, bottom: 192,
    display: "flex", justifyContent: "center", opacity: appear }}>
    <div style={{ background: "rgba(2,10,24,0.82)", border: "1px solid rgba(45,212,255,0.3)",
      borderRadius: 14, padding: "18px 44px", color: "white", fontSize: 64,
      fontWeight: 700, lineHeight: 1.25, textAlign: "center", maxWidth: "100%", boxSizing: "border-box" }}>
      {lines.map((ln, i) => <div key={i}>{ln}</div>)}
    </div>
  </div>;
};

export const ScienceVideo: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "#06142E" }}>
    {plan.scenes.map((sc) => {
      const Comp = SCENE_MAP[sc.id] || InfoScene;
      // 关键：Sequence 内是相对帧，lines 必须转成场景相对秒数
      const sceneLines = plan.lines.filter((l) => l.scene === sc.id)
        .map((l) => ({ start: l.start - sc.start, end: l.end - sc.start }));
      return <Sequence key={sc.id} from={F(sc.start)}
        durationInFrames={Math.max(1, F(sc.end) - F(sc.start))}>
        <Comp duration={sc.duration} lines={sceneLines} />
      </Sequence>;
    })}
    <Audio src={staticFile(plan.audio)} />
    {subtitles.map((seg, i) => (
      <Sequence key={`sub-${i}`} from={F(seg.start)}
        durationInFrames={Math.max(1, F(seg.end) - F(seg.start))}>
        <Subtitle lines={seg.lines} />
      </Sequence>
    ))}
  </AbsoluteFill>
);
