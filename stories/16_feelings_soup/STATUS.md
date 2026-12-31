# Food Tastes Like the Cook's Feelings - status
Genre fantasy (warm, magical), topic 2 of the list, user picked "2". About 2:20 on purpose (see the channel numbers in LESSONS.md).
Script draft 1 (518 words, `script.txt` = `narration.txt`) sent, waiting for approval. Next: cast, props, places.

Script draft 1 **APPROVED** ("Approved, now make the cast, props and places") -> build all three, then show them together.

CAST, PROPS AND PLACES BUILT (30 Dec 2026), sheets sent, waiting for the user's OK. Next: "Send the voiceover." (`soup_voice.txt` = the script without blanks) -> vo_check against narration.txt -> stage -> render. The user wants to queue a title for the video after this one (not given yet).

VIDEO v1 DONE AND SENT (31 Dec 2026): 2:22, voice at 1.32x, 103 shots, music fantasy VOL 0.46, effects -3.2 dB. `renders/16_feelings_soup_final.mp4` (not in git; small copy `renders/16_feelings_soup_save.mp4`).
Change a shot: edit plan.py -> `sh stories/16_feelings_soup/make.sh` -> `sh stories/16_feelings_soup/finish.sh S23b ...` (re-renders only these, then mixes). Thumbnail: thumb.py -> thumb.jpg (-> tools/swap_thumb.sh). Waiting for the user's corrections. Next video: the title the user wants to queue (not given yet).

VIDEO v2 SENT (31 Dec 2026, 2:23): all corrections of v1 done (tears, milk, hands, broken heart, no rain, ladle, Coach's poem, cooking, voices). Voices: `voices.py` -> vo/vo_cast.wav (Miss Rosa = ElevenLabs Sarah, Mr Cobb = Bill, 378 credits of the user's connected Free account; Principal Stone = Adam pitched down, made locally).
OPEN: the user has not yet confirmed that the connected ElevenLabs account is the right one, nor allowed ~96 credits for Principal Stone (Brian): generate NOTHING there before the answer. If yes: vo/cast/stone.mp3 + stone_cuts.json (same format as Q in voices.py), make.sh, finish.sh S25 S25c.

APPROVED ("Good job save everything", 31 Dec 2026). Principal Stone stays the deeper Adam unless the user asks for a real voice; the question about the ElevenLabs account was not answered: ask again before using it.
NEXT: wait until the user says go. Then the queued title -> straight to its script (no genre / topic questions). Title not given yet.
