import React from "react";
import {
  AbsoluteFill,
  Audio,
  interpolate,
  OffthreadVideo,
  Sequence,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { Captions } from "./Captions";
import { Overlay } from "./Overlay";
import { SegmentView } from "./SegmentView";
import type { Brand, StudioProps } from "./types";

/**
 * StudioVideo — the single Remotion composition that IS the edit surface.
 * It layers, top to bottom:
 *   1. the cut recording (OffthreadVideo, carries the original voice);
 *   2. optional low background music;
 *   3. word-level branded captions;
 *   4. timed informational lower-thirds (overlays);
 *   5. an optional brand title card (in) and CTA card (out).
 * Everything is driven by props staged by videostudio/studio.py.
 */

const CardText: React.FC<{
  title: string;
  accent: string;
  bg: string;
  text: string;
  fontTitle: number;
  fadeOut?: boolean;
}> = ({ title, accent, bg, text, fontTitle, fadeOut }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const appear = interpolate(frame, [0, 10], [0, 1], {
    extrapolateRight: "clamp",
  });
  const leave = fadeOut
    ? interpolate(frame, [durationInFrames - 12, durationInFrames - 1], [1, 0], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
      })
    : 1;
  return (
    <AbsoluteFill
      style={{
        background: bg,
        opacity: Math.min(appear, leave),
        alignItems: "center",
        justifyContent: "center",
      }}
    >
      <div style={{ textAlign: "center", padding: "0 10%" }}>
        <div
          style={{
            width: 80,
            height: 6,
            background: accent,
            margin: "0 auto 28px",
            borderRadius: 4,
          }}
        />
        <div
          style={{
            color: text,
            fontSize: fontTitle,
            fontWeight: 900,
            fontFamily: "Montserrat, Inter, Arial, sans-serif",
            letterSpacing: -1,
            lineHeight: 1.1,
          }}
        >
          {title}
        </div>
      </div>
    </AbsoluteFill>
  );
};

export const StudioVideo: React.FC<StudioProps> = ({
  video,
  brand,
  captions,
  overlays,
  segments,
  music,
  musicVolume,
  captionPosition,
  captionFontSize,
  captionActiveColor,
  captionNudge,
  overlayPosition,
  showBrandCards,
}) => {
  const { fps, durationInFrames, height } = useVideoConfig();
  const b: Brand = brand ?? {};
  const accent = b.colors?.secondary ?? b.colors?.highlight ?? "#F4A300";
  const bg = b.colors?.background ?? "#0E1116";
  const text = b.colors?.text ?? "#FFFFFF";

  // --- Segment timeline (montage / ad). When present it IS the video. ---
  const segs = segments ?? [];
  if (segs.length > 0) {
    let acc = 0;
    return (
      <AbsoluteFill style={{ backgroundColor: "#000000" }}>
        {music ? <Audio src={staticFile(music)} volume={musicVolume ?? 0.2} /> : null}
        {segs.map((seg, i) => {
          const from = Math.round(acc * fps);
          const durF = Math.max(1, Math.round((seg.duration || 3) * fps));
          acc += seg.duration || 3;
          return (
            <Sequence key={i} from={from} durationInFrames={durF}>
              <SegmentView seg={seg} brand={b} accent={accent} overlayPlace={overlayPosition} />
            </Sequence>
          );
        })}
      </AbsoluteFill>
    );
  }

  const cards = showBrandCards !== false;
  const introFrames = cards && b.name ? Math.round(fps * 2.2) : 0;
  const outroFrames = cards && b.cta ? Math.round(fps * 2.8) : 0;
  const fontTitle = Math.round(height * 0.07);

  return (
    <AbsoluteFill style={{ backgroundColor: "#000000" }}>
      {/* 1. the cut recording */}
      {video ? (
        <OffthreadVideo src={staticFile(video)} />
      ) : (
        <AbsoluteFill style={{ background: bg }} />
      )}

      {/* 2. background music (optional, low) */}
      {music ? <Audio src={staticFile(music)} volume={musicVolume ?? 0.12} /> : null}

      {/* 3. word-level captions */}
      <Captions
        captions={captions}
        brand={b}
        position={captionPosition}
        fontSize={captionFontSize}
        activeColor={captionActiveColor}
        nudge={captionNudge}
      />

      {/* 4. timed informational lower-thirds */}
      {(overlays ?? []).map((o, i) => (
        <Sequence
          key={i}
          from={Math.round(o.start * fps)}
          durationInFrames={Math.max(1, Math.round((o.duration || 4) * fps))}
        >
          <Overlay label={o.label} sub={o.sub} accent={accent} place={overlayPosition} icon={o.icon} />
        </Sequence>
      ))}

      {/* 5. brand title card (in) + CTA card (out) */}
      {introFrames > 0 ? (
        <Sequence from={0} durationInFrames={introFrames}>
          <CardText
            title={b.name as string}
            accent={accent}
            bg={bg}
            text={text}
            fontTitle={fontTitle}
            fadeOut
          />
        </Sequence>
      ) : null}
      {outroFrames > 0 ? (
        <Sequence from={durationInFrames - outroFrames} durationInFrames={outroFrames}>
          <CardText
            title={b.cta as string}
            accent={accent}
            bg={bg}
            text={text}
            fontTitle={Math.round(fontTitle * 0.8)}
          />
        </Sequence>
      ) : null}
    </AbsoluteFill>
  );
};
