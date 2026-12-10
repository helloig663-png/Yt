"""Re-time a story to a recorded voiceover.

usage: python3 tools/retime_to_vo.py story.json words.json
words.json: [{"text","start","end"}...] word timings (e.g. from ElevenLabs).
Each caption chunk's first word becomes an anchor (old chunk time -> new word start). Shots, actions
and SFX are warped piecewise-linearly between anchors, and the one-word captions use the exact
voiceover word times.
"""
import bisect, json, re, sys

sp, wp = sys.argv[1], sys.argv[2]
s = json.load(open(sp)); words = [w for w in json.load(open(wp)) if w.get("type", "word") == "word"]
norm = lambda x: re.sub(r"[^\w']", "", re.sub(r"\{[yrg]\}", "", x)).lower()
old, new, wi = [0.0], [0.0], 0
for c in s["captionChunks"]:
    toks = [norm(t) for t in c["text"].split() if norm(t)]
    while norm(words[wi]["text"]) != toks[0]: wi += 1
    if c["t"] > old[-1]: old.append(c["t"]); new.append(words[wi]["start"])
    wi += len(toks)
end = words[-1]["end"] + 0.8
old.append(s["duration"]); new.append(max(end, new[-1] + 0.5))
def warp(t):
    i = min(max(bisect.bisect_right(old, t) - 1, 0), len(old) - 2)
    return round(new[i] + (t - old[i]) * (new[i + 1] - new[i]) / (old[i + 1] - old[i]), 3)
for sh in s["shots"]:
    t0, t1 = warp(sh["t"]), warp(sh["t"] + sh["d"]); sh["t"], sh["d"] = t0, round(t1 - t0, 3)
def slope(t):
    i = min(max(bisect.bisect_right(old, t) - 1, 0), len(old) - 2)
    return (new[i + 1] - new[i]) / (old[i + 1] - old[i])
for key in ("actions", "sfx"):
    for a in s[key]:
        if key == "actions" and a["a"] == "walk" and "speed" in a:
            a["speed"] = round(a["speed"] / max(slope(a["t"]), 0.05), 3)   # same path, same share of the shot
            a["t"] = warp(a["t"])
        elif "d" in a and key == "actions":   # anims, prop moves, wobbles, fx, light fades keep their place in the beat
            e = warp(a["t"] + a["d"]); a["t"] = warp(a["t"]); a["d"] = round(max(e - a["t"], 0.2 if a["a"] in ("anim", "turn") else 0.01), 3)
        else: a["t"] = warp(a["t"])
for c in s["captionChunks"]: c["t"] = warp(c["t"])
s["captions"] = [{"t": round(w["start"], 3), "text": re.sub(r"[^\w']", "", w["text"])} for w in words]
s["captions"].append({"t": round(words[-1]["end"], 3), "text": ""})
s["duration"] = round(new[-1], 2)
json.dump(s, open(sp, "w"), indent=1, ensure_ascii=False)
print("duration", s["duration"], "anchors", len(old))
