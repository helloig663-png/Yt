"""views and likes per 100 views of every video, in posting order.   python3 graph.py youtube_2027-01-01.csv YouTube out.png"""
import csv, datetime as D, os, re, subprocess, sys
src, app, out = sys.argv[1:4]; R = list(csv.DictReader(open(src))); C = {'magic': ('#257de0', 'Magical story'), 'horror': ('#f47230', 'Horror'), 'series': ('#00b894', 'Series 117')}
W = 1080; RH = 72; X1, W1 = 300, 400; X2, W2 = 850, 130; top = 330; H = top + RH * len(R) + 130; mv = max(int(r['views']) for r in R); rate = lambda r: int(r['likes']) / int(r['views']) * 100
mr = max(rate(r) for r in R if int(r['views']) >= 100); T = []
t = lambda x, y, s, size=26, w=400, c='#191919', a='start': T.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{w}" fill="{c}" text-anchor="{a}">{s}</text>')
bar = lambda x, y, w, c: T.append(f'<path d="M{x} {y}h{max(0, w - 4):.1f}q{min(4, w):.1f} 0 {min(4, w):.1f} 4v16q0 4 -{min(4, w):.1f} 4h-{max(0, w - 4):.1f}z" fill="{c}"/>')
t(40, 66, f'{app}: views and likes of every video', 40, 700); t(40, 108, f'Totals on {D.date.fromisoformat(src[-14:-4]).strftime("%B %-d, %Y")}, oldest video first. Older videos had more time to collect views.', 23, 400, '#666666')
x = 40
for k, (c, n) in C.items():
    T.append(f'<rect x="{x}" y="146" width="24" height="24" rx="4" fill="{c}"/>'); t(x + 34, 166, n, 24, 400); x += 64 + 13 * len(n) + 20
t(X1, 250, 'Views', 28, 700); t(X2, 250, 'Likes per', 28, 700); t(X2, 284, '100 views', 28, 700)
for x in (X1, X2):
    T.append(f'<line x1="{x - 1}" x2="{x - 1}" y1="{top - 14}" y2="{top + RH * len(R) - 10}" stroke="#d9d9d9" stroke-width="1.5"/>')
for i, r in enumerate(R):
    y = top + i * RH; c = C[r['kind']][0]; v = int(r['views']); d = D.date.fromisoformat(r['posted']).strftime('%b %-d')
    t(40, y + 15, r['video'], 25, 600); t(40, y + 41, d + (' · still counting' if 'still' in r['note'] else ''), 20, 400, '#666666')
    bar(X1, y + 2, max(2, W1 * v / mv), c); t(X1 + max(2, W1 * v / mv) + 12, y + 23, re.search(r'views shown as ([\d.]+K)', r['note'])[1] if 'views shown' in r['note'] else f'{v:,}', 24, 600)
    if v >= 100:
        bar(X2, y + 2, W2 * rate(r) / mr, c); t(X2 + W2 * rate(r) / mr + 12, y + 23, f'{rate(r):.1f}', 24, 600)
    else:
        t(X2 + 10, y + 23, 'too few views', 21, 400, '#666666')
t(40, H - 62, f'All together: {"about " + format(round(sum(int(r["views"]) for r in R), -2), ",") if any("views shown" in r["note"] for r in R) else format(sum(int(r["views"]) for r in R), ",")} views and about {round(sum(int(r["likes"]) for r in R), -2):,} likes on {len(R)} videos.', 24, 600)
small = [r for r in R if 100 <= int(r['views']) < 500]; N = ['Birthday Song shows 1.2K likes, so its likes per 100 views is rounded.'] if any('1.2K' in r['note'] for r in R) else []
if small:
    N.append('Videos under 500 views: one like more or less changes the right side a lot.')
if N:
    t(40, H - 28, ' '.join(N), 20, 400, '#666666')
html = f'<body style="margin:0;background:#fff"><svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" font-family="Inter, DejaVu Sans, sans-serif">{"".join(T)}</svg></body>'; open('/tmp/g.html', 'w').write(html)
subprocess.run(['node', '-e', f"const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:{W},height:{H}}},deviceScaleFactor:2}});await p.goto('file:///tmp/g.html');await p.screenshot({{path:'{os.path.abspath(out)}'}});await b.close()}})()"], check=True)
