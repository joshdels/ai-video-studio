import React from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";
import type { Brand, Caption } from "./types";

/**
 * Word-level captions rendered inside Remotion, styled by the brand preset.
 * Tokens are grouped into short phrases (brand.captions.wordsPerCaption); the
 * phrase under the playhead is shown, with the active word highlighted.
 * The speaker's original language is preserved verbatim — we never translate.
 */
export const Captions: React.FC<{
  captions: Caption[];
  brand: Brand;
  /** Studio overrides (win over the brand preset when set). */
  position?: "top" | "center" | "bottom";
  fontSize?: number;
  activeColor?: string;
  /** % inset from the top/bottom edge. */
  nudge?: number;
}> = ({ captions, brand, position: posOverride, fontSize: sizeOverride, activeColor: colorOverride, nudge = 10 }) => {
  const frame = useCurrentFrame();
  const { fps, height } = useVideoConfig();
  const tMs = (frame / fps) * 1000;

  if (!captions || captions.length === 0) return null;

  const cfg = brand.captions ?? {};
  const perGroup = Math.max(1, cfg.wordsPerCaption ?? 4);
  const activeColor =
    colorOverride ?? cfg.activeWordColor ?? brand.colors?.highlight ?? "#F4A300";
  const baseColor = brand.colors?.text ?? "#FFFFFF";
  const fontSize = sizeOverride ?? cfg.fontSize ?? Math.round(height * 0.045);
  const fontFamily = `${brand.typography?.caption ?? "Montserrat"}, Inter, Arial, sans-serif`;
  const position = posOverride ?? cfg.position ?? "bottom";

  // group tokens into phrases
  const groups: Caption[][] = [];
  for (let i = 0; i < captions.length; i += perGroup) {
    groups.push(captions.slice(i, i + perGroup));
  }

  // the phrase that contains the playhead (or the nearest upcoming one)
  const current =
    groups.find((g) => tMs >= g[0].startMs && tMs <= g[g.length - 1].endMs) ??
    null;
  if (!current) return null;

  const inset = `${nudge}%`;
  const vAlign =
    position === "top"
      ? { top: inset }
      : position === "center"
      ? { top: "50%", transform: "translateY(-50%)" }
      : { bottom: inset };

  const outline = cfg.outline !== false;
  const shadow = cfg.shadow !== false;

  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        right: 0,
        display: "flex",
        justifyContent: "center",
        padding: "0 8%",
        ...vAlign,
      }}
    >
      <div
        style={{
          display: "flex",
          flexWrap: "wrap",
          justifyContent: "center",
          gap: `${Math.round(fontSize * 0.28)}px`,
          fontFamily,
          fontWeight: 800,
          fontSize,
          lineHeight: 1.2,
          textAlign: "center",
          textShadow: shadow ? "0 4px 18px rgba(0,0,0,0.7)" : undefined,
          WebkitTextStroke: outline ? "2px rgba(0,0,0,0.85)" : undefined,
        }}
      >
        {current.map((w, i) => {
          const active = tMs >= w.startMs && tMs <= w.endMs;
          return (
            <span key={i} style={{ color: active ? activeColor : baseColor }}>
              {w.text.trim()}
            </span>
          );
        })}
      </div>
    </div>
  );
};
