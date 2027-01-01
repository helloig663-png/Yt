"""all three apps in one graph: stacked views per video, biggest first, and likes per 100 views of all apps together.   python3 graph_all.py 2027-01-01 out.png"""
import csv, datetime as D, os, subprocess, sys
day, out = sys.argv[1:3]; A = [('youtube', 'YouTube', '#6a4ce2'), ('instagram', 'Instagram', '#f2a600'), ('tiktok', 'TikTok', '#ee7fac')]
B = {a: {r['video']: r for r in csv.DictReader(open(f'{a}_{day}.csv'))} for a, _, _ in A}; K = {'magic': 'Magical', 'horror': 'Horror', 'series': 'Series'}
val = lambda a, v, k: int(B[a][v][k]) if v in B[a] and B[a][v][k] not in ('', 'NA') else 0
tot = lambda v, k: sum(val(a, v, k) for a, _, _ in A); V = sorted(B['youtube'], key=lambda v: -tot(v, 'views')); short = lambda n: f'{n / 1000:.1f}K' if n >= 1000 else str(n)
W, RH, X1, W1, X2, W2, top = 1080, 72, 300, 420, 870, 120, 330; H = top + RH * len(V) + 190; mv = tot(V[0], 'views'); rate = lambda v: tot(v, 'likes') / tot(v, 'views') * 100; mr = max(map(rate, V)); T = []
t = lambda x, y, s, size=26, w=400, c='#191919': T.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{w}" fill="{c}">{s}</text>')
t(40, 66, 'All three apps together', 40, 700); t(40, 108, f'Total views on {D.date.fromisoformat(day).strftime("%B %-d, %Y")}, biggest video first.', 23, 400, '#666666'); x = 40
for _, n, c in A:
    T.append(f'<rect x="{x}" y="146" width="24" height="24" rx="4" fill="{c}"/>'); t(x + 34, 166, n, 24); x += 84 + 13 * len(n)
t(X1, 250, 'Views', 28, 700); t(X2, 250, 'Likes per', 28, 700); t(X2, 284, '100 views', 28, 700)
for x in (X1, X2):
    T.append(f'<line x1="{x - 1}" x2="{x - 1}" y1="{top - 14}" y2="{top + RH * len(V) - 10}" stroke="#d9d9d9" stroke-width="1.5"/>')
for i, v in enumerate(V):
    y = top + i * RH; r = B['youtube'][v]; t(40, y + 15, v, 25, 600); t(40, y + 41, K[r['kind']] + (' · still counting' if 'still' in r['note'] else ''), 20, 400, '#666666'); x = X1
    w = W1 * tot(v, 'views') / mv; T.append(f'<clipPath id="c{i}"><path d="M{X1} {y + 2}h{max(0, w - 4):.1f}q4 0 4 4v16q0 4 -4 4h-{max(0, w - 4):.1f}z"/></clipPath><g clip-path="url(#c{i})">')
    for k, (a, _, c) in enumerate(A):
        q = W1 * val(a, v, 'views') / mv; gap = 2 if q > 3 and sum(val(b, v, 'views') for b, _, _ in A[k + 1:]) * W1 / mv > 1 else 0; T.append(f'<rect x="{x:.1f}" y="{y + 2}" width="{max(0, q - gap):.1f}" height="24" fill="{c}"/>'); x += q
    T.append('</g>'); t(X1 + w + 12, y + 23, short(tot(v, 'views')), 24, 600)
    q = W2 * rate(v) / mr; T.append(f'<path d="M{X2} {y + 2}h{q - 4:.1f}q4 0 4 4v16q0 4 -4 4h-{q - 4:.1f}z" fill="#8c8c8c"/>'); t(X2 + q + 12, y + 23, f'{rate(v):.1f}', 24, 600)
y = top + RH * len(V) + 50; S = {a: sum(val(a, v, 'views') for v in V) for a, _, _ in A}
t(40, y, f'All together: about {round(sum(S.values()) / 1000)}K views and {sum(tot(v, "likes") for v in V) / 1000:.1f}K likes on {len(V)} videos.', 25, 600)
t(40, y + 40, ' · '.join(f'{n} {round(S[a] / 1000)}K views' for a, n, _ in A), 23); t(40, y + 80, 'Older videos had more time to collect views. The apps do not count a view in the same way.', 20, 400, '#666666')
open('/tmp/g2.html', 'w').write(f'<body style="margin:0;background:#fff"><svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" font-family="Inter, DejaVu Sans, sans-serif">{"".join(T)}</svg></body>')
subprocess.run(['node', '-e', f"const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:{W},height:{H}}},deviceScaleFactor:2}});await p.goto('file:///tmp/g2.html');await p.screenshot({{path:'{os.path.abspath(out)}'}});await b.close()}})()"], check=True)
for v in V: print(v, tot(v, 'views'), tot(v, 'likes'), round(rate(v), 2))
print(S, {a: sum(val(a, v, 'likes') for v in V) for a, _, _ in A})
