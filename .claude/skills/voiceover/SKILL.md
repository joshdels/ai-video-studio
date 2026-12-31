---
name: voiceover
description: Plan and produce voiceover/narration for a video — a timed script you record yourself, or (when enabled) AI narration. Use when the user mentions voiceover, VO, narration, "me talking over", a script to read, or a clone of their voice. Voice method is chosen per video. Phase 4/5.
---

# Voiceover

Narration over a montage or talking-head. The **method is chosen per video**
(the repo keeps it local by default):

| Method | What happens | Status |
|--------|--------------|--------|
| **Script — you record** | Write a timed script; the user records their own voice. Fully local, no API. | **Default, available** |
| **AI narrator (TTS)** | A synthetic voice reads the script via a cloud engine. | Behind the `VoiceEngine` interface; off until a provider + key are added and the user approves. |
| **Voice clone** | Narration in the user's cloned voice. | Same gate as TTS; needs a sample + a provider that permits cloning. |

## Do
1. Confirm the method for *this* video (ask if unclear). Default to **script —
   you record** unless the user enabled a cloud voice.
2. Write the **narration script** to `edits/voiceover.md`:
   - Short spoken lines in the **speaker's own language** (never auto-translate).
   - A rough timestamp or target duration per line so it maps to the cut.
   - Mark `[pause]`, emphasis, and where b-roll/overlays land.
3. If recording: give simple directions (pace, tone from the chosen style) and
   tell them to drop the recorded WAV in the project's `audio/` or `assets/`.
4. If a cloud voice is enabled: route through the `VoiceEngine` (see
   `src/videostudio/voice.py`), write the audio to `assets/`, and confirm with
   the user before any text leaves the machine.

## Rules
- **Never** send a script to an external TTS/clone service without explicit
  per-use permission — local-first and privacy come first.
- The script is a **proposal**; the human approves wording and delivery.
- Preserve the original language and the speaker's voice and phrasing.
