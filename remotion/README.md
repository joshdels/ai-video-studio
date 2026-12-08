# Remotion (Phase 2 — not initialized yet)

This folder is a placeholder. Phase 1 ships the transcription pipeline only.

When you start Phase 2:
```
cd remotion
npm create video@latest .      # choose a blank template
npm i @remotion/captions
```
Then load `../workspace/projects/<name>/transcripts/<name>.captions.json`
(word-level captions already produced by the Python pipeline) into an
`AnimatedCaptions` composition.

Planned components (section 4 of the spec): AnimatedCaptions, HookText,
KeywordHighlight, LowerThird, AnimatedNumber, Transition, Outro.
