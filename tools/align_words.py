"""Word timings for a voiceover when no speech model is available: silencedetect speech phrases on the (sped-up) voice,
the known script words partitioned over them (DP), words inside a phrase spaced by length.
usage: python3 tools/align_words.py voice_fast.mp3 stories/<id>/narration.txt stories/<id>/vo_words.json [noise_db=-35] [min_sil=0.08]
Prints the phrases that pause away from punctuation and odd speaking rates: check those before using the result."""
import json, math, re, subprocess, sys
audio, txt, out = sys.argv[1:4]
nd = sys.argv[4] if len(sys.argv) > 4 else '-35'; ms = sys.argv[5] if len(sys.argv) > 5 else '0.08'
dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', audio]))
log = subprocess.run(['ffmpeg', '-i', audio, '-af', f'silencedetect=noise={nd}dB:d={ms}', '-f', 'null', '-'], capture_output=True, text=True).stderr
ss = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', log)]
se = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', log)]
sil = list(zip(ss, se + [dur] * (len(ss) - len(se))))
# speech segments between silences
segs, t = [], 0.0
for a, b in sil:
    if a - t > 0.05: segs.append([t, a])
    t = b
if dur - t > 0.05: segs.append([t, dur])
# merge tiny blips into the neighbour
# merge short blips (< 0.2 s) into the neighbour across the smaller gap
changed = True
while changed:
    changed = False
    for i, (a, b) in enumerate(segs):
        if b - a < 0.2 and len(segs) > 1:
            gl = a - segs[i - 1][1] if i > 0 else 9
            gr = segs[i + 1][0] - b if i + 1 < len(segs) else 9
            if gl <= gr: segs[i - 1][1] = b
            else: segs[i + 1][0] = a
            del segs[i]; changed = True; break
words = open(txt).read().split()
units = [len(re.sub(r"[^\w']", '', w)) + 2.5 for w in words]
punct = [bool(re.search(r'[.,?!:;]"?$', w)) for w in words]
strong = [bool(re.search(r'[.?!]"?$', w)) for w in words]
n, m = len(words), len(segs)
K = sum(b - a for a, b in segs) / sum(units)
pre = [0.0]
for u in units: pre.append(pre[-1] + u)
INF = 1e18; MAXG = 30
best = [[INF] * (n + 1) for _ in range(m + 1)]; back = [[0] * (n + 1) for _ in range(m + 1)]
best[0][0] = 0
for j in range(1, m + 1):
    sd = segs[j - 1][1] - segs[j - 1][0]
    for i in range(1, n + 1):
        lo = max(0, i - MAXG)
        for k in range(lo, i):
            if best[j - 1][k] >= INF: continue
            exp = (pre[i] - pre[k]) * K
            c = math.log(sd / exp) ** 2 * 4
            if i < n and not punct[i - 1]: c += 1.2      # a pause not at punctuation is less likely
            c += 2.0 * sum(strong[k:i - 1]) + 0.3 * sum(punct[k:i - 1])   # sentence ends inside a phrase are unlikely
            v = best[j - 1][k] + c
            if v < best[j][i]: best[j][i] = v; back[j][i] = k
# also penalise punctuation with no pause: handled implicitly by rate fit
res, i = [], n
for j in range(m, 0, -1):
    k = back[j][i]; res.append((k, i, segs[j - 1])); i = k
res.reverse()
outw = []
for k, i, (a, b) in res:
    tot = pre[i] - pre[k]; t = a
    for w in range(k, i):
        d = (b - a) * units[w] / tot
        outw.append({'text': words[w], 'start': round(t, 3), 'end': round(t + d, 3)}); t += d
json.dump(outw, open(out, 'w'), indent=0)
bad = [(words[i - 1], round(segs[j][1] - segs[j][0], 2)) for j, (k, i, _) in enumerate(res) if i < n and not punct[i - 1]]
print(f'{n} words, {m} segments, cost {best[m][n]:.1f}; pauses not at punctuation: {bad[:20]}')
for j, (k, i, (a, b)) in enumerate(res):
    r = (b - a) / ((pre[i] - pre[k]) * K)
    if r < 0.6 or r > 1.6: print('  odd rate', round(r, 2), round(a, 2), ' '.join(words[k:i]))
