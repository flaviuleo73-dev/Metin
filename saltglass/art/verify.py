"""Independent check of the shipped masks: every requestable object >= 24 css px on its short side at max zoom and >= 35 % visible."""
import json, os, sys, re, numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); css = float(re.search(r'MAX_CSS_W = (\d+)', open(f'{R}/src/stage.ts').read())[1]); D = json.load(open(f'{R}/src/data/scenes.json')); bad = 0; tot = 0
for n, A in D.items():
    for a, S in A.items():
        b = np.frombuffer(open(f'{R}/public/scenes/{n}_{a}.ids', 'rb').read(), np.uint8).reshape(-1, 3).astype(int); m = np.repeat(b[:, 0], b[:, 1] + 256 * b[:, 2]).reshape(1024, 768); w = []
        if S['evidence'] not in [x['id'] for x in S['items']]: bad += 1; print('FAIL', n, a, 'evidence missing')
        if m.size != 768 * 1024 or set(np.unique(m)) - {0} != set(range(1, len(S['items']) + 1)): bad += 1; print('FAIL', n, a, 'mask and list differ')
        for i, it in enumerate(S['items']):
            ys, xs = np.nonzero(m == i + 1); p = np.stack([xs, ys], 1) - [xs.mean(), ys.mean()]; e = p @ np.linalg.eigh(np.cov(p.T))[1]; s = min(np.percentile(e, 99, 0) - np.percentile(e, 1, 0)) * css / 768; w.append((s, it['vis'], it['id'])); tot += 1
            if s < 24 or it['vis'] < .35: bad += 1; print('FAIL', n, a, it['id'], round(s, 1), it['vis'])
        print(f'{n}_{a}: {len(w)} objects, smallest {min(w)[0]:.1f} css px ({min(w)[2]}), least visible {min(x[1] for x in w):.0%}')
print('checked', tot, 'failures', bad); sys.exit(bad > 0)
