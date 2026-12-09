import React from "react";
import { Composition } from "remotion";
import { Overlay } from "./Overlay";

// 2560x1440 to match the parcel-manager screen recording; 30fps overlays.
export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="Overlay"
        component={Overlay}
        durationInFrames={120}
        fps={30}
        width={2560}
        height={1440}
        defaultProps={{
          label: "Central Hub → Parcel Manager",
          sub: "CAD data, synced",
          accent: "#4ade80",
        }}
      />
    </>
  );
};
