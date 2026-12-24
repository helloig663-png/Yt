"""Estimated word timings until the real voiceover arrives (Adam at 1.4x: about 3.9 words/s with pauses) -> words_est.json"""
import json
import re
D = 'stories/12_birthday_song/'
t, out = 0.12, []
for w in open(D + 'narration.txt').read().split():
    d = 0.105 + 0.027 * len(re.sub(r'[^\w]', '', w))
    out.append({'text': w, 'start': round(t, 3), 'end': round(t + d, 3)})
    t += d + 0.012
    if re.search(r'[.!?]"?$', w) and w not in ('Mrs.',):
        t += 0.2
    elif re.search(r'[,:]"?$', w):
        t += 0.1
json.dump(out, open(D + 'words_est.json', 'w'))
print(len(out), 'words', round(t, 1), 's')
