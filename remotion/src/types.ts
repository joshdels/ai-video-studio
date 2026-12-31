import { z } from "zod";
import { zColor } from "@remotion/zod-types";

// Shared prop shapes + the Zod schema that powers Remotion Studio's visual
// props editor (open it in Studio with Ctrl/Cmd + J). The Python side
// (videostudio/studio.py) writes these into remotion/props/<project>.json.
//
// The "Look" fields at the bottom are the ones you tweak in Studio: a dropdown
// for caption position, sliders for size / vertical nudge / music volume, a
// color picker for the active word, a dropdown for overlay placement, and a
// toggle for the brand cards. When set they override the brand preset.

export const captionSchema = z.object({
  text: z.string(),
  startMs: z.number(),
  endMs: z.number(),
  timestampMs: z.number(),
  confidence: z.number().nullable(),
});
export type Caption = z.infer<typeof captionSchema>;

export const overlaySchema = z.object({
  label: z.string(),
  sub: z.string(),
  start: z.number(), // seconds
  duration: z.number(), // seconds
  icon: z.string().nullable().optional(), // lucide name (banks/icons/icons.json)
});
export type OverlayItem = z.infer<typeof overlaySchema>;

export const brandSchema = z
  .object({
    id: z.string(),
    name: z.string(),
    colors: z
      .object({
        primary: z.string(),
        secondary: z.string(),
        background: z.string(),
        text: z.string(),
        highlight: z.string(),
      })
      .partial(),
    typography: z
      .object({
        heading: z.string(),
        body: z.string(),
        caption: z.string(),
      })
      .partial(),
    captions: z
      .object({
        wordsPerCaption: z.number(),
        activeWordColor: z.string(),
        outline: z.boolean(),
        shadow: z.boolean(),
        position: z.enum(["bottom", "center", "top"]),
        fontSize: z.number(),
      })
      .partial(),
    cta: z.string(),
  })
  .partial()
  .passthrough();
export type Brand = z.infer<typeof brandSchema>;

// A montage/ad is an ordered list of segments (the segment timeline). Each is
// a real footage window ("clip"), an AI/stock image ("image"), or a branded
// text card ("card"). An "image" with no src renders as a labeled placeholder
// (the AI visual isn't generated yet) — the "storyboard first" workflow.
export const SEGMENT_KINDS = ["clip", "image", "card"] as const;
export const SEGMENT_MOTIONS = ["none", "kenburns", "zoom-in", "zoom-out"] as const;

export const segmentSchema = z.object({
  kind: z.enum(SEGMENT_KINDS),
  src: z.string().nullable().default(null), // staticFile path (clip/image)
  clipStart: z.number().default(0), // seconds into src, for a clip window
  duration: z.number(), // seconds on the timeline
  label: z.string().default(""),
  sub: z.string().default(""),
  icon: z.string().nullable().optional(), // lucide name
  motion: z.enum(SEGMENT_MOTIONS).default("kenburns"),
  sfx: z.string().nullable().optional(), // staticFile path to a short sfx wav
  placeholder: z.string().nullable().optional(), // brief for a not-yet-made AI visual
  bg: z.string().nullable().optional(), // override background color
  frame: z.enum(["full", "product"]).optional(), // image layout: full-bleed photo vs product shot on brand frame
});
export type Segment = z.infer<typeof segmentSchema>;

export const CAPTION_POSITIONS = ["top", "center", "bottom"] as const;
export const OVERLAY_POSITIONS = [
  "bottom-left",
  "bottom-center",
  "top-left",
  "top-center",
] as const;

export const studioSchema = z.object({
  // --- data (staged by produce edit; rarely touched by hand) ---
  project: z.string(),
  video: z.string(), // staticFile path, e.g. "my-project/clip.tight.mp4"
  width: z.number(),
  height: z.number(),
  fps: z.number(),
  durationInFrames: z.number(),
  brand: brandSchema.default({}),
  captions: z.array(captionSchema).default([]),
  overlays: z.array(overlaySchema).default([]),
  // segment timeline (montage/ad). When non-empty it IS the video; the single
  // `video` + captions path is used only when there are no segments.
  segments: z.array(segmentSchema).default([]),
  music: z.string().nullable().default(null),

  // --- Look: live controls in Studio (override the brand preset) ---
  musicVolume: z.number().min(0).max(1).default(0.12),
  captionPosition: z.enum(CAPTION_POSITIONS).optional(),
  captionFontSize: z.number().min(16).max(220).optional(),
  captionActiveColor: zColor().optional(),
  captionNudge: z.number().min(0).max(40).default(10), // % inset from the edge
  overlayPosition: z.enum(OVERLAY_POSITIONS).default("bottom-left"),
  showBrandCards: z.boolean().default(true),
});
export type StudioProps = z.infer<typeof studioSchema>;

export const DEFAULT_STUDIO_PROPS: StudioProps = {
  project: "sample",
  video: "",
  width: 1920,
  height: 1080,
  fps: 30,
  durationInFrames: 300,
  brand: {},
  captions: [],
  overlays: [],
  segments: [],
  music: null,
  musicVolume: 0.12,
  captionPosition: undefined,
  captionFontSize: undefined,
  captionActiveColor: undefined,
  captionNudge: 10,
  overlayPosition: "bottom-left",
  showBrandCards: true,
};
