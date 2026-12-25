import React from "react";
import { Composition } from "remotion";
import { Overlay } from "./Overlay";
import { StudioVideo } from "./StudioVideo";
import { DEFAULT_STUDIO_PROPS, studioSchema, StudioProps } from "./types";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      {/* The edit/render surface. Dimensions, fps and duration come from the
          staged props (remotion/props/<project>.json) via calculateMetadata. */}
      <Composition
        id="StudioVideo"
        component={StudioVideo}
        schema={studioSchema}
        durationInFrames={DEFAULT_STUDIO_PROPS.durationInFrames}
        fps={DEFAULT_STUDIO_PROPS.fps}
        width={DEFAULT_STUDIO_PROPS.width}
        height={DEFAULT_STUDIO_PROPS.height}
        defaultProps={DEFAULT_STUDIO_PROPS}
        calculateMetadata={({ props }: { props: StudioProps }) => ({
          width: props.width || DEFAULT_STUDIO_PROPS.width,
          height: props.height || DEFAULT_STUDIO_PROPS.height,
          fps: props.fps || DEFAULT_STUDIO_PROPS.fps,
          durationInFrames:
            props.durationInFrames || DEFAULT_STUDIO_PROPS.durationInFrames,
        })}
      />

      {/* Standalone lower-third, handy for designing overlay styles. */}
      <Composition
        id="Overlay"
        component={Overlay}
        durationInFrames={120}
        fps={30}
        width={1920}
        height={1080}
        defaultProps={{
          label: "Section label",
          sub: "supporting line",
          accent: "#F4A300",
        }}
      />
    </>
  );
};
