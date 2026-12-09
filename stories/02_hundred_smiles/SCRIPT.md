# Story 02: "In This World, You Only Get 100 Smiles 😊" (trial)

**Length:** 28.5 s trial · **Format:** 9:16 · **Map:** suburb street · **Mood:** deadpan → sad → warm twist → comedic sting

A short trial to check the look, models, map, camera and captions. It follows the structure the research
found in both channels: a hook that states the rule, examples of the rule, someone who breaks it, a twist
and an ending gag. The pacing follows it too, with cuts every 1–2.5 s.

## Voiceover

**Voice:** ElevenLabs **Adam** (built-in voice, ID `pNInz6obpgDQGcFmaJgB`, now listed as "Adam – Dominant, Firm"),
model `eleven_multilingual_v2`. It runs 27.7 s, about 147 words per minute. Its word timings are in `vo_adam_words.json`.
The shots, actions, SFX and captions have been re-timed to them with `tools/retime_to_vo.py`, so the MP3 lines up
when placed at 0.0. In Studio, upload it as Audio and paste the ID into `Config.NARRATION_ID`.

Script:

> In this world, everyone gets only 100 smiles for life.
> So nobody smiles. Jake saves his. Mia has 86.
> But Sam smiled at everything. Now he has three.
> Then a new kid moved in. He has zero.
> Sam walked over and smiled. And it cost nothing.
> A shared smile doesn't count.
> Now the whole town just stares at each other and grins.
> It's really weird. Worth it.

## Shot list

The times below are from before the re-timing; `story.json` has the final times.

| # | Time | Line | Shot | Action / FX |
|---|---|---|---|---|
| S1 | 0.0–3.2 | "In this world, everyone gets only 100 smiles for life." | **Hook:** push-in on a straight-faced crowd, counters over every head | walkers pass · riser |
| S2 | 3.2–4.8 | "So nobody smiles." | Close on a deadpan face, tilt up to **23** | pop |
| S3 | 4.8–6.2 | "Jake saves his." | Medium on Jake, straight face, **47** | pop |
| S4 | 6.2–7.4 | "Mia has **86**." | Low-angle orbit on Mia | pop |
| S5a | 7.4–8.6 | "But Sam smiled at everything." | Sam laughing and cheering, counter ticks **100 → 61 → 27 → 9** | pop on each tick |
| S5b | 8.6–9.8 | "Now he has **three**." | Snap in on Sam's face, red **3** | shock face · womp |
| S6 | 9.8–11.6 | "Then a new kid moved in." | Wide: moving truck, Leo carrying a box | whoosh |
| S7 | 11.6–13.0 | "He has **zero**." | Close on Leo's sad face, tilt up to red **0** | pop |
| S8 | 13.0–14.8 | "Sam walked over and smiled." | Side track, Sam walks over | Leo drops the box · Sam smiles |
| S9 | 14.8–17.2 | "And it cost **nothing**. A shared smile doesn't count." | Two-shot | Leo smiles · counters turn **green** (Sam stays 3, Leo 0 → 1) · both cheer · ding |
| S10 | 17.2–19.0 | (cont.) | Crane up and pull back | |
| S11 | 19.0–22.4 | "Now the whole town just stares at each other and grins." | Wide pull-back: the whole street grinning and waving | sparkle |
| S12 | 22.4–23.9 | "It's really weird." | Jake grinning, slight shake | laugh |
| S13 | 23.9–25.4 | (cont.) | Mia grinning back, slight shake | laugh |
| S14 | 25.4–28.0 | "Worth it." | End on Sam and Leo laughing | whoosh |

## Captions

One word at a time, in white with a black outline, at about 68% down the frame. Key words are
coloured: yellow for numbers, red for bad news, green for the twist. They are generated from
`captionChunks` by `tools/split_captions.py`.

## Full-length version (about 2 minutes)

The real shorts run 2–3 minutes. To make the full version of this story, expand each beat:

1. **Hook (0:00–0:12):** the rule, and what happens at 0: your face freezes blank forever.
2. **World (0:12–0:35):** how people live with it. Comedy clubs are shut down. Wedding photos are deadpan.
   Kids practise straight faces at school.
3. **Sam (0:35–0:55):** Sam smiles at everything. On his 10th birthday he sees he has 3 left.
4. **Living with it (0:55–1:10):** Sam wears a mask and avoids jokes. His counter stays at 3.
5. **Crisis (1:10–1:30):** Leo moves in at 0, frozen and alone. Sam decides to spend one of his last smiles.
6. **Twist (1:30–1:45):** he smiles at Leo, and his counter doesn't move. Leo's goes from 0 to 1.
   Shared smiles don't count.
7. **Ending (1:45–2:00):** the whole town pairs up and grins at each other all day. Gag: Grandma grins at a
   lamp post, and her counter drops by 1.

## Title / description

- **Title:** In This World, You Only Get 100 Smiles 😊
- **Description:** how many would you have left? 😶 #roblox #shorts #inthisworld
