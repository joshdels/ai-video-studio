import React from "react";
import { spring, useCurrentFrame, useVideoConfig } from "remotion";
import * as Lucide from "lucide-react";
import type { LucideProps } from "lucide-react";

/**
 * Icon — renders a Lucide icon by name (the same kebab-case names used in the
 * icon bank, banks/icons/icons.json → `lucide`). Pops in with a spring so
 * overlays feel kinetic. Unknown names render nothing (safe no-op).
 */
const toPascal = (name: string): string =>
  name
    .split(/[-_ ]+/)
    .filter(Boolean)
    .map((p) => p.charAt(0).toUpperCase() + p.slice(1))
    .join("");

export const Icon: React.FC<{
  name?: string | null;
  color?: string;
  size?: number;
  strokeWidth?: number;
  animate?: boolean;
}> = ({ name, color = "#ffffff", size = 64, strokeWidth = 2.75, animate = true }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (!name) return null;

  const key = toPascal(name);
  const lib = Lucide as unknown as Record<string, React.ComponentType<LucideProps>>;
  const Cmp = lib[key] ?? lib[`${key}Icon`];
  if (!Cmp) return null;

  const pop = animate
    ? spring({ frame, fps, config: { damping: 12, stiffness: 180, mass: 0.6 } })
    : 1;
  const scale = animate ? 0.4 + 0.6 * pop : 1;

  return (
    <div style={{ display: "inline-flex", transform: `scale(${scale})` }}>
      <Cmp color={color} size={size} strokeWidth={strokeWidth} absoluteStrokeWidth />
    </div>
  );
};
