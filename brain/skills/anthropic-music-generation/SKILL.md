<!-- Imported from claude-skills-base (Cam10001110101) — music-generation example -->
<!-- Source ref: https://github.com/Cam10001110101/claude-skills-base -->
---
name: anthropic-music-generation
description: "Generate music programmatically — melodies, chords, beats via code-to-music pipelines. Use when user asks for background music, jingles, or sound sketches."
keywords: [music, audio, melody, chord, beat, generate, sound, composition]
allowed-tools: [files, python]
category: creative-audio
source: https://github.com/Cam10001110101/claude-skills-base/tree/main/mnt/skills/examples/music-generation
---

# Music Generation Playbook

## Decision tree
- Melody request → define scale/key → generate note sequence (MIDI or WAV via synth)
- Beat/backing track → program drum pattern (kick/snare/hihat grid)
- Full sketch → chord progression + melody + simple drums layered

## Steps
1. Clarify: genre/tempo/mood/duration.
2. Pick generation path: pure-python synthesis (numpy WAV) or MIDI export.
3. Build smallest working version — one instrument, 8 bars.
4. Save artifact to output/music/, report path + how to regenerate.

## Quality gates
1. Output file exists and is playable (valid WAV/MIDI header).
2. Duration matches request (±10%).
3. No copyrighted melody reproduction.

## Safety
- Writes only to output/music/.
- No external API calls without approval.
