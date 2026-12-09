// Render each informational lower-third as a transparent webm, and emit a
// manifest (file + start time) the Python side composites onto the video.
// Tone: Parcel Manager walkthrough — calm, informational, branded green.
import { execSync } from "node:child_process";
import { mkdirSync, writeFileSync, rmSync } from "node:fs";

// Remotion's video encoders dropped the alpha channel here (vp8 -> opaque,
// prores -> 422, no alpha). So we render a PNG sequence (true rgba) and let
// ffmpeg pack it into a ProRes 4444 mov WITH alpha (yuva444p10le), which
// composites correctly on top of the video.

const ACCENT = "#F4A300";

// Start times (seconds) are mapped to the spoken sections in the transcript.
const overlays = [
  { id: "01-intro",    t: 0.6,  label: "Central Hub → Parcel Manager", sub: "CAD data, synced" },
  { id: "02-cad",      t: 9.0,  label: "Configure to CAD",        sub: "So it accepts Central Hub CAD data" },
  { id: "03-server",   t: 22.0, label: "Connect your server",     sub: "Cloud or local deployment" },
  { id: "04-root",     t: 39.0, label: "Select the root folder",  sub: "Where your sample lives" },
  { id: "05-sync",     t: 50.0, label: "Sync from Central Hub",   sub: "Pull the latest file" },
  { id: "06-parcel",   t: 63.0, label: "Load parcellary data",    sub: "By barangay — Mankilam" },
];

rmSync("out", { recursive: true, force: true });
mkdirSync("out/props", { recursive: true });

const manifest = [];
for (const o of overlays) {
  const propsFile = `out/props/${o.id}.json`;
  writeFileSync(propsFile, JSON.stringify({ label: o.label, sub: o.sub, accent: ACCENT }));
  const seq = `out/${o.id}_frames`;
  const out = `out/${o.id}.mov`;
  console.log(`\n=== rendering ${o.id}: ${o.label} ===`);
  rmSync(seq, { recursive: true, force: true });
  execSync(
    `npx remotion render src/index.ts Overlay "${seq}" --sequence --image-format=png --props="${propsFile}"`,
    { stdio: "inherit" }
  );
  execSync(
    `ffmpeg -y -framerate 30 -i "${seq}/element-%03d.png" ` +
      `-c:v prores_ks -profile:v 4444 -pix_fmt yuva444p10le "${out}"`,
    { stdio: "inherit" }
  );
  rmSync(seq, { recursive: true, force: true });
  manifest.push({ file: `remotion/out/${o.id}.mov`, start: o.t });
}

writeFileSync("out/manifest.json", JSON.stringify(manifest, null, 2));
console.log("\nWrote out/manifest.json with", manifest.length, "overlays.");
