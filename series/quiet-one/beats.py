# Timing for Parts 2 to 5. Every cut and sound hangs on a spoken word, so a new recording moves everything by itself.
# wordsN.json holds [word, start, end] as recorded (before the 1.1x speed-up). Until it exists the times are estimated from the script.
# python beats.py N   writes mixN.json for post.py
import os, re, json, sys
HERE = os.path.dirname(os.path.abspath(__file__)); SPEED = 1.1
def script(n):
    s = open(f'{HERE}/parts2-5-script.md', encoding='utf-8').read(); return re.sub(r'\[[^\]]*\] ?', '', re.search(rf'## Part {n}\n(.*?)(?:\n\n|\Z)', s, re.S)[1]).split()
class Beats:
    def __init__(s, n):
        p = f'{HERE}/words{n}.json'; s.n = n; s.real = os.path.exists(p); x = .05; s.raw = []; Z = .93                 # Z matches the pace of Part 1
        if s.real: s.raw = json.load(open(p, encoding='utf-8'))
        else:
            for w in script(n): k = len(re.sub(r'\W', '', w)); d = .10 + .050 * k + (.35 if w.isupper() and k > 3 else 0); d *= Z; s.raw.append([w, round(x, 2), round(x + d, 2)]); x += d + Z * (.55 if '...' in w else .36 if w.rstrip('"')[-1] in '.?!' else .16 if w[-1] == ',' else .04)
        s.W = [[re.sub(r"[^a-z']", '', w.lower()), a / SPEED, b / SPEED] for w, a, b in s.raw]; s.last = s.W[-1][2]
    def _i(s, ph, k):
        q = [re.sub(r"[^a-z']", '', w.lower()) for w in ph.split()]; L = [i for i in range(len(s.W) - len(q) + 1) if [x[0] for x in s.W[i:i + len(q)]] == q]
        if len(L) < k: raise KeyError(f'{ph!r} #{k} is not in part {s.n}')
        return L[k - 1], len(q)
    def at(s, ph, k=1): return s.W[s._i(ph, k)[0]][1]
    def end(s, ph, k=1): i, n = s._i(ph, k); return s.W[i + n - 1][2]
def mix(n):
    g = {'__file__': f'{HERE}/beats{n}.py'}; exec(open(f'{HERE}/beats{n}.py', encoding='utf-8').read(), g); b = g['B']
    json.dump(dict(title='THE QUIET ONE', end=round(g['END'], 3), card_at=round(g['CARD'], 3), speed=SPEED, card=g['CARDT'], cuts=[round(c, 3) for c in g['CUTS'][:-1]], music=g['MUSIC'], riser=g.get('RISER', []), fx=sorted([round(a, 3), k, v] for a, k, v in g['FX']), words=b.raw), open(f'{HERE}/mix{n}.json', 'w'), ensure_ascii=False, separators=(',', ':')); print('part', n, 'recorded' if b.real else 'ESTIMATED', 'card', round(g['CARD'], 2), 'end', round(g['END'], 2))
if __name__ == '__main__': mix(int(sys.argv[1]))
