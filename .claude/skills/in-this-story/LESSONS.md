# Lessons from past sessions

Read before every "start vid". Add to it at the end of every session.

## Before the start-vid workflow (stories 01 and 02)

- The user cares most about the **Roblox look** (R6, classic faces, catalog-style clothes, brick suburb), **camera
  movement** and **captions**. Their reference frames showed one-word white captions at about 68% height, eye-level shots and warm light.
- Walkers crossing in front of the camera blocked the hook shot twice. Keep extras behind or beside the subject.
- In side-tracking walk shots the hero ended up with their back to the camera. Frame walk-ups at three-quarters.
- A caption hung about 0.15 s into the next shot after re-timing. Check the caption and cut boundaries after every re-time.
- The voice is ElevenLabs **Adam** sped up with the pitch raised. The user generates it and attaches the MP3, since
  this session can't download it. A first upload was only 4.6 s long (text cut off), so check the upload's length.
- The user wants the **style** copied, never the channels' story ideas. Don't lecture about copying.
- Keep vidIQ and ElevenLabs credit use low, and say the cost when spending.

## Session: story 03 "Last Words" (test run, 5 s)

- After the script, **don't add a "how it's built" section**. Just give the script and ask "Approve the script?".
- After laying out the cast, **send a picture of the characters** (render a lineup still: `stories/<id>/cast.json` → `cast.jpg`).
- During the testing phase the user wants tiny clips (5 s). Keep test runs small and fast.
- Stories without counters showed "null" badges. They're hidden now when `num` is null.
- The sun comes from +z: characters facing −z (south sidewalk) have dark faces. Put heroes on the north sidewalk (z≈−9…−10.5, yaw 180) for lit faces.
- Wrist text and wristbands are drawn into the shirt template (`wristText`, `wristband`), so they work in Studio too. Use a tee (short sleeve) so the wrist shows.
- The user set a permanent MC: **Ren, the classic noob** (`shared/characters.json`). Use him in every video.
- QA caught a tilt-up from wrist to face that spent about 0.5 s filled with the torso. Cut between two shots instead of tilting through the body.
- The first thumbnail frame was taken mid-move and came out blurry. Pick a still from a steady part of a shot, render it without captions, and check it.
- Text on arms is low resolution (64 px wide template), so it reads but is soft. Fine for close-ups. Use a sign or note for long text.
- `tools/finish_short.sh` does mix + 1-frame thumbnail + format check in one step. The voice's word timings can come from
  silencedetect pauses on the user's MP3 (split the words in each phrase by length), which avoids extra ElevenLabs spend.
- The user doesn't want "Hi, my name is…" / "My name is…" lines. Introduce the hero by what he does, not by name.

## Session: story 04 "Dragon Egg"

- The user wants **character sheets**: one full-body front picture per character with the name under it, in a grid (`cast.jpg`).
- **Every character needs a different hairstyle.** Two characters with buns or long hair felt "too common". Available in `shared/hair.json`:
  bald (Ren only), messy, short, buns, long, curly, cap, beanie, bucket, pigtails, ponytail, granny_bun, horseshoe. Add new ones as needed.
- The user edits scripts themselves. Clean typos and keep their changes; point out anything that clashes with the look (Ren has no hoodie).
- **Only Ren is a yellow noob. Everyone else gets natural skin tones** (light to dark), never Roblox yellow.
- **Plain, generic smiles were rejected.** Every character gets their own face style (`preview/faces.js` FACE_STYLES: sparkle, lady,
  granny, smug, confident, elder, plus classic for Ren). Add new styles when needed. Send the face chart
  (`preview/faces.html` rendered with all 10 emotions) with the character sheet.
- **Plain tee + pants outfits were too generic.** Give every non-MC a distinct, catalog-style outfit with layers and details
  (clothing.js: jacket with sleeves/letter, cardigan with buttons, vest, pinafore, collar, bowtie, necklace, strap, patch
  heart/star/envelope, belt; patterns stripes/polka/plaid/argyle/floral/gingham/knit/denim; pants stripe, socks, cuffs).
  Check front **and** back views.
