"""Turn the phrase chunks in story.json ("captionChunks") into one-word captions ("captions").

The reference shorts show ONE word at a time, plain white, no punctuation. Word times inside a chunk
are spread in proportion to word length. If you record a real voiceover, replace these with forced-
alignment times (e.g. from CapCut's auto captions or whisperX) for a perfect sync.
usage: python3 tools/split_captions.py stories/01_friend_counter/story.json
"""
import json
import re
import sys

p = sys.argv[1] if len(sys.argv) > 1 else "stories/01_friend_counter/story.json"
s = json.load(open(p))
chunks = s["captionChunks"]
words = []
for i, c in enumerate(chunks):
    text = re.sub(r"\{[yrg]\}", "", c["text"])
    toks = [re.sub(r"[^\w'’]", "", w) for w in text.split()]
    toks = [w for w in toks if w]
    if not toks:
        continue
    end = chunks[i + 1]["t"] if i + 1 < len(chunks) else c["t"] + 0.8
    weights = [len(w) + 2.5 for w in toks]
    tot = sum(weights)
    t = c["t"]
    for w, wt in zip(toks, weights):
        words.append({"t": round(t, 3), "text": w})
        t += (end - c["t"]) * wt / tot
words.append({"t": round(chunks[-1]["t"], 3), "text": ""})
s["captions"] = words
with open(p, "w") as f:
    json.dump(s, f, indent=1, ensure_ascii=False)
print(f"{len(words) - 1} word captions")
