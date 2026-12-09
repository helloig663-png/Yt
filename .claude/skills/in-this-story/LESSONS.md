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
