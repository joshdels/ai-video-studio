import React from "react";
import {
  AbsoluteFill,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { Icon } from "./Icon";

/**
 * SectionLabel — an informational lower-third for the Parcel Manager walkthrough.
 * Transparent background so it composites over the screen recording. Slides in
 * from the left, holds, then fades. Brand = Tagum / TopMap deep green + cream.
 */
export type OverlayPlace =
  | "bottom-left"
  | "bottom-center"
  | "top-left"
  | "top-center";

export type OverlayProps = {
  label: string;
  sub: string;
  accent: string;
  place?: OverlayPlace;
  icon?: string | null;
};

export const Overlay: React.FC<OverlayProps> = ({ label, sub, accent, place = "bottom-left", icon }) => {
  const isTop = place.startsWith("top");
  const isCenter = place.endsWith("center");
  const frame = useCurrentFrame();
  const { fps, durationInFrames, height } = useVideoConfig();

  // slide + fade in
  const enter = spring({ frame, fps, config: { damping: 200 } });
  const x = interpolate(enter, [0, 1], [-80, 0]);
  const appear = interpolate(enter, [0, 1], [0, 1]);

  // fade out over the last 18 frames
  const out = interpolate(
    frame,
    [durationInFrames - 18, durationInFrames - 2],
    [1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );
  const opacity = Math.min(appear, out);

  // subtle reveal bar growth
  const barGrow = interpolate(enter, [0, 1], [0, 1]);

  const pad = Math.round(height * 0.028);
  const fontLabel = Math.round(height * 0.052);
  const fontSub = Math.round(height * 0.030);

  return (
    <AbsoluteFill style={{ backgroundColor: "transparent" }}>
      <div
        style={{
          position: "absolute",
          ...(isCenter
            ? { left: "50%", transform: `translateX(calc(-50% + ${x}px))` }
            : { left: Math.round(height * 0.055), transform: `translateX(${x}px)` }),
          ...(isTop
            ? { top: Math.round(height * 0.1) }
            : { bottom: Math.round(height * 0.16) }),
          opacity,
          display: "flex",
          alignItems: "stretch",
          fontFamily: "Inter, Arial, sans-serif",
        }}
      >
        {/* icon chip (optional) */}
        {icon ? (
          <div
            style={{
              width: Math.round(height * 0.11),
              height: Math.round(height * 0.11),
              marginRight: pad * 0.7,
              borderRadius: 18,
              background: "rgba(14, 17, 22, 0.93)",
              borderBottom: `${Math.round(height * 0.004)}px solid ${accent}`,
              boxShadow: "0 8px 30px rgba(0,0,0,0.4)",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
            }}
          >
            <Icon name={icon} color={accent} size={Math.round(height * 0.06)} strokeWidth={2.9} />
          </div>
        ) : null}
        {/* accent bar */}
        <div
          style={{
            width: Math.round(height * 0.009),
            background: accent,
            borderRadius: 4,
            transform: `scaleY(${barGrow})`,
            transformOrigin: "bottom",
          }}
        />
        {/* text block */}
        <div
          style={{
            background: "rgba(14, 17, 22, 0.93)",
            padding: `${pad}px ${pad * 1.6}px`,
            marginLeft: pad * 0.6,
            borderRadius: 14,
            borderBottom: `${Math.round(height * 0.004)}px solid ${accent}`,
            boxShadow: "0 8px 30px rgba(0,0,0,0.4)",
          }}
        >
          <div
            style={{
              color: "#ffffff",
              fontSize: fontLabel,
              fontWeight: 800,
              letterSpacing: -0.5,
              lineHeight: 1.05,
            }}
          >
            {label}
          </div>
          <div
            style={{
              color: accent,
              fontSize: fontSub,
              fontWeight: 500,
              marginTop: pad * 0.4,
            }}
          >
            {sub}
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};
