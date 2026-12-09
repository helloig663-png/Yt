---
name: start-vid
description: The user's "Start vid" command. Run it whenever the user writes "Start vid" (any capitalisation), or asks to start or make a new Roblox story video. Lists 6 numbered topic options (5 original ideas plus "Your idea"), then builds the chosen one with the roblox-shorts skill.
---

# Start vid

The user types **"Start vid"** to begin a new Roblox "In This World" short. Do this every time:

## Step 1: list 6 topics, then stop and wait

Reply with exactly 6 numbered options:

- **1–5:** five **original** story ideas written by you. Each one has:
  - a title in the channels' style (Gneef: "In This World, …" / "Everyone …" / "Never …" plus one emoji;
    or Baseplate: one to three words plus an emoji),
  - one sentence that states the world's rule,
  - one sentence teasing the hook or twist, without spoiling it.
- **6:** exactly **"Your idea"**, so the user can give their own.

Rules for the five ideas:
- **Original.** Don't reuse or reskin the premises of the channels' videos or any story already made in this repo
  (check `stories/*/SCRIPT.md` and `research/STUDY_8_SHORTS.md` for what to avoid). Copy their style, not their ideas.
- Every idea must work with the story formula in the roblox-shorts skill: a simple rule, a twist that the rule itself makes possible, and an ending that calls back to an earlier line.
- Mix them: some cozy or funny endings (Gneef), some dark ones (Baseplate). Vary the setting
  (suburb, school, town square, night, a strange place) and the kind of rule (counter or number, monster, curse,
  ability, law).
- Each must be easy to show in Roblox with R6 avatars, classic faces, Studio parts, signs and simple VFX.

Then stop and let the user pick. Don't start writing until they choose a number or describe their own idea.

## Step 2: build the chosen story

Follow `.claude/skills/roblox-shorts/SKILL.md` for everything. In particular:
- Length is the channels' average, **about 2:36 (~540 words for Adam at 1.4×)**, unless the user says otherwise.
- Write the script with the playbook beats and the engagement rules: hook in the first line, open loops,
  a re-hook every 20–30 s, the twist planted in the first 20 s, and a callback ending.
- Give the narration as **one block with no blank lines** for ElevenLabs Adam. The user attaches the MP3,
  then re-time, render, speed up 1.4× with the pitch raised, and mix.
- Make it as Roblox as possible (R6, catalog look, Studio materials, Future lighting, signs and props).
- Commit and push on the working branch.
