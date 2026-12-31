import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
import build as b

WORDS = [w for w in json.loads((ROOT / 'data/words.json').read_text(encoding='utf-8')) if len(w) == 2]
NEAR = b.links(WORDS)
PAGE = (ROOT / 'index.html').read_text(encoding='utf-8')


class Stones(unittest.TestCase):
    def test_links_by_brute_force(self):
        some = WORDS[::9]
        s = {w: b.slots(w) for w in WORDS}
        for a in some:
            self.assertEqual(NEAR[a], sorted(w for w in WORDS if sum(x != y for x, y in zip(s[a], s[w])) == 1))

    def test_words_in_page(self):
        g = b.islands(NEAR)
        big = g[0]
        self.assertIn(f'{len(big):,}개가 모여', PAGE)
        alone = sum(len(x) == 1 for x in g)
        self.assertIn(f'{alone}개({alone / len(WORDS):.0%})', PAGE)
        self.assertEqual(NEAR['오늘'], [])
        self.assertIn(['가을', '다음', '마늘', '마을', '마음', '바늘', '하늘'], g)
        far = {a: b.walk(NEAR, a) for a in big}
        steps = [d for a in big for w, (d, _) in far[a].items() if a < w]
        self.assertIn(f'평균 {sum(steps) / len(steps):.1f}걸음', PAGE)
        self.assertEqual(max(steps), 30)
        self.assertEqual({(a, w) for a in big for w, (d, _) in far[a].items() if d == 30 and a < w}, {('내일', '세금'), ('내일', '소음')})
        self.assertEqual([len(b.path(NEAR, *p.split())) - 1 for p in ('과거 미래', '내일 지금')], [11, 27])
        self.assertEqual(PAGE.count("열한 걸음"), 2)
        self.assertIn("스물일곱 걸음", PAGE)
        lost = {}
        for w in ('사장', '시장', '소개'):
            rest = {k: [x for x in v if x != w] for k, v in NEAR.items() if k != w and k in far}
            lost[w] = len(big) - 1 - len(b.islands(rest)[0])
        self.assertEqual((lost['사장'], lost['시장']), (37, 36))
        self.assertLess(lost['소개'], 36)

    def test_same_in_javascript(self):
        code = '''const s=require('./stones.js'),W=require('./data/words.json').filter(w=>w.length===2),N=s.links(W);
const far=['내일','사람','오늘'].map(a=>[...s.walk(N,a)].map(([w,[d]])=>[w,d]));
console.log(JSON.stringify({near:Object.fromEntries(N),far,c:[s.change('사람','사랑'),s.change('가다','간다'),s.change('강가','가가'),s.change('나무','너무')]}))'''
        out = json.loads(subprocess.run(['node', '-e', code], cwd=ROOT, capture_output=True, check=True).stdout.decode('utf-8'))
        self.assertEqual({k: sorted(v) for k, v in out['near'].items()}, NEAR)
        for a, got in zip(('내일', '사람', '오늘'), out['far']):
            self.assertEqual(dict(got), {w: d for w, (d, _) in b.walk(NEAR, a).items()})
        self.assertEqual(out['c'], ['받침 ㅁ→ㅇ', '받침 ㄴ 붙음', '받침 ㅇ 빠짐', 'ㅏ→ㅓ'])


if __name__ == '__main__':
    unittest.main()
