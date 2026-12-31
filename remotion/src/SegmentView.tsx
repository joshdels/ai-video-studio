import React from "react";
import {
  AbsoluteFill,
  Audio,
  Img,
  interpolate,
  OffthreadVideo,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { Overlay } from "./Overlay";
import { Icon } from "./Icon";
import { TopMapLogo } from "./Logo";
import type { Brand, Segment } from "./types";

/**
 * SegmentView — one beat of the montage/ad timeline:
 *   - "clip"  : a window of real footage (muted, startFrom = clipStart) + lower-third.
 *   - "image" : an AI/stock visual + hero text. No `src` → a brand-frame
 *               PLACEHOLDER (not generated yet) with a small AI tag.
 *   - "card"  : a branded frame (reveal / CTA) in the TopMap Solutions look.
 * Brand frames are light (cream) with the logo, tagline, a faint parcel-map
 * watermark and a website footer — matching the real promo frames.
 */

// A real cadastral / land-planning map used as a faint, brand-tinted background
// texture on brand frames. The sepia filter pulls the pink map into the brown
// brand palette; a radial cream wash keeps the centre legible for text/box.
const MapBackground: React.FC<{ bg: string }> = ({ bg }) => (
  <>
    <AbsoluteFill style={{ opacity: 0.32 }}>
      <Img
        src={staticFile("brand/topmap-parcelmap.png")}
        style={{
          width: "100%",
          height: "100%",
          objectFit: "cover",
          filter: "grayscale(0.25) sepia(0.6) saturate(1.15) brightness(1.04) blur(0.6px)",
          transform: "scale(1.012)",
        }}
      />
    </AbsoluteFill>
    <AbsoluteFill
      style={{
        background: `radial-gradient(ellipse at 50% 48%, ${bg}F2 0%, ${bg}C2 42%, ${bg}4D 100%)`,
      }}
    />
  </>
);

const BrandFrame: React.FC<{ brand: Brand; children: React.ReactNode; minimal?: boolean }> = ({
  brand,
  children,
  minimal,
}) => {
  const { height } = useVideoConfig();
  const bg = brand.colors?.background ?? "#F2EDE3";
  const dark = brand.colors?.primary ?? "#4A3524";
  const mid = (brand.colors as Record<string, string> | undefined)?.muted ?? "#6E4F37";
  const tan = (brand.colors as Record<string, string> | undefined)?.tan ?? "#C9B48F";
  const accent = brand.colors?.secondary ?? "#E0892B";
  const tagline = (brand as Record<string, unknown>).tagline as string | undefined;
  const website = (brand as Record<string, unknown>).website as string | undefined;

  return (
    <AbsoluteFill style={{ background: bg }}>
      <MapBackground bg={bg} />
      {/* top: logo + wordmark + tagline (hidden on product frames — the box carries the branding) */}
      {minimal ? null : (
        <div
          style={{
            position: "absolute",
            top: Math.round(height * 0.07),
            left: 0,
            right: 0,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            gap: Math.round(height * 0.012),
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: Math.round(height * 0.02) }}>
            <TopMapLogo size={Math.round(height * 0.08)} dark={dark} mid={mid} tan={tan} accent={accent} />
            <div
              style={{
                color: dark,
                fontSize: Math.round(height * 0.055),
                fontWeight: 900,
                fontFamily: "Montserrat, Arial, sans-serif",
                letterSpacing: 4,
                transform: "scaleX(1.06)",
                transformOrigin: "left center",
              }}
            >
              {(brand.name ?? "TOPMAP SOLUTIONS").toUpperCase()}
            </div>
          </div>
          {tagline ? (
            <div
              style={{
                color: mid,
                fontSize: Math.round(height * 0.024),
                fontWeight: 500,
                fontFamily: "Inter, Arial, sans-serif",
              }}
            >
              {tagline}
            </div>
          ) : null}
        </div>
      )}

      {children}

      {/* footer: website (hidden on product frames — the box + caption own the space) */}
      {website && !minimal ? (
        <div
          style={{
            position: "absolute",
            bottom: Math.round(height * 0.06),
            left: 0,
            right: 0,
            textAlign: "center",
            color: dark,
            fontSize: Math.round(height * 0.022),
            fontWeight: 700,
            letterSpacing: 1,
            fontFamily: "Inter, Arial, sans-serif",
          }}
        >
          {website}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

const HeroText: React.FC<{
  label: string;
  sub: string;
  icon?: string | null;
  color: string;
  accent: string;
  height: number;
}> = ({ label, sub, icon, color, accent, height }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const rise = spring({ frame, fps, config: { damping: 200 } });
  const y = interpolate(rise, [0, 1], [26, 0]);
  const appear = interpolate(rise, [0, 1], [0, 1]);
  if (!label && !sub && !icon) return null;
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center" }}>
      <div style={{ textAlign: "center", padding: "0 9%", transform: `translateY(${y}px)`, opacity: appear }}>
        {icon ? (
          <div style={{ marginBottom: height * 0.03 }}>
            <Icon name={icon} color={accent} size={Math.round(height * 0.11)} strokeWidth={2.9} />
          </div>
        ) : null}
        <div style={{ width: 90, height: 8, background: accent, margin: `0 auto ${Math.round(height * 0.035)}px`, borderRadius: 4 }} />
        {label ? (
          <div
            style={{
              color,
              fontSize: Math.round(height * 0.09),
              fontWeight: 900,
              fontFamily: "Montserrat, Arial, sans-serif",
              letterSpacing: -0.5,
              lineHeight: 1.03,
              textTransform: "uppercase",
            }}
          >
            {label}
          </div>
        ) : null}
        {sub ? (
          <div
            style={{
              color: accent,
              fontSize: Math.round(height * 0.038),
              fontWeight: 600,
              marginTop: Math.round(height * 0.022),
              fontFamily: "Inter, Arial, sans-serif",
            }}
          >
            {sub}
          </div>
        ) : null}
      </div>
    </AbsoluteFill>
  );
};

// ProductShot — a product-box render centered on the cream brand frame. The box
// already carries the TopMap wordmark + product name, so the frame stays minimal:
// just the box, a soft shadow, and an optional one-line caption. No zoom.
const ProductShot: React.FC<{
  src: string;
  sub: string;
  brand: Brand;
  accent: string;
  dark: string;
  height: number;
}> = ({ src, sub, brand, accent, dark, height }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const rise = spring({ frame, fps, config: { damping: 200 } });
  const y = interpolate(rise, [0, 1], [24, 0]);
  const appear = interpolate(rise, [0, 1], [0, 1]);
  const mid = (brand.colors as Record<string, string> | undefined)?.muted ?? "#6E4F37";
  const tan = (brand.colors as Record<string, string> | undefined)?.tan ?? "#C9B48F";
  const website = (brand as Record<string, unknown>).website as string | undefined;
  const site = website ? website.replace(/^www\./i, "") : undefined;
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center" }}>
      <div
        style={{
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          transform: `translateY(${y}px)`,
          opacity: appear,
        }}
      >
        <Img
          src={staticFile(src)}
          style={{
            height: Math.round(height * (sub ? 0.76 : 0.82)),
            width: "auto",
            objectFit: "contain",
            filter: "drop-shadow(0 24px 48px rgba(42,30,20,0.28))",
          }}
        />
        {sub ? (
          <div
            style={{
              marginTop: Math.round(height * 0.03),
              color: dark,
              fontSize: Math.round(height * 0.04),
              fontWeight: 800,
              fontFamily: "Inter, Arial, sans-serif",
              textAlign: "center",
            }}
          >
            {sub}
          </div>
        ) : null}
        {site ? (
          <div
            style={{
              marginTop: Math.round(height * 0.026),
              display: "flex",
              alignItems: "center",
              gap: Math.round(height * 0.014),
            }}
          >
            <TopMapLogo size={Math.round(height * 0.055)} dark={dark} mid={mid} tan={tan} accent={accent} />
            <span
              style={{
                color: dark,
                fontSize: Math.round(height * 0.03),
                fontWeight: 800,
                letterSpacing: 1,
                fontFamily: "Inter, Arial, sans-serif",
              }}
            >
              {site}
            </span>
          </div>
        ) : null}
      </div>
    </AbsoluteFill>
  );
};

export const SegmentView: React.FC<{
  seg: Segment;
  brand: Brand;
  accent: string;
  overlayPlace: "bottom-left" | "bottom-center" | "top-left" | "top-center";
}> = ({ seg, brand, accent, overlayPlace }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames, height } = useVideoConfig();

  const dark = brand.colors?.text ?? brand.colors?.primary ?? "#2A1E14";

  const fadeIn = interpolate(frame, [0, 6], [0, 1], { extrapolateRight: "clamp" });
  const fadeOut = interpolate(frame, [durationInFrames - 6, durationInFrames - 1], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const opacity = Math.min(fadeIn, fadeOut);

  const isClip = seg.kind === "clip" && seg.src;
  const isProduct = seg.kind === "image" && seg.src && seg.frame === "product";
  const isImage = seg.kind === "image" && seg.src && seg.frame !== "product";
  const isCardOrConcept = !isClip && !isProduct && !isImage; // card, or image with no src

  return (
    <AbsoluteFill style={{ opacity, backgroundColor: "#000000" }}>
      {isClip ? (
        <>
          <OffthreadVideo
            src={staticFile(seg.src as string)}
            startFrom={Math.round((seg.clipStart || 0) * fps)}
            muted
            style={{ width: "100%", height: "100%", objectFit: "cover" }}
          />
          {seg.sfx ? <Audio src={staticFile(seg.sfx)} /> : null}
          <Overlay label={seg.label} sub={seg.sub} accent={accent} place={overlayPlace} icon={seg.icon} />
        </>
      ) : isProduct ? (
        <BrandFrame brand={brand} minimal>
          {seg.sfx ? <Audio src={staticFile(seg.sfx)} /> : null}
          <ProductShot src={seg.src as string} sub={seg.sub} brand={brand} accent={accent} dark={dark} height={height} />
        </BrandFrame>
      ) : isImage ? (
        <>
          <Img src={staticFile(seg.src as string)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
          {seg.sfx ? <Audio src={staticFile(seg.sfx)} /> : null}
          <HeroText label={seg.label} sub={seg.sub} icon={null} color="#FFFFFF" accent={accent} height={height} />
        </>
      ) : (
        <BrandFrame brand={brand}>
          {seg.sfx ? <Audio src={staticFile(seg.sfx)} /> : null}
          <HeroText
            label={seg.label}
            sub={seg.sub}
            icon={isCardOrConcept && seg.kind === "image" ? seg.icon : null}
            color={dark}
            accent={accent}
            height={height}
          />
        </BrandFrame>
      )}
    </AbsoluteFill>
  );
};
