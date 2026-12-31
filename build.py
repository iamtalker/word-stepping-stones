"""두 글자 낱말을 자모 하나만 바꿔 건너갈 수 있는지 모두 세어 본다.

    python build.py   (data/words.json은 chosung-guess 레포의 것과 같다)
"""
import json
from collections import Counter, defaultdict, deque
from pathlib import Path

HERE = Path(__file__).parent


def slots(w):
    """글자마다 (초성, 중성, 종성) 번호. 받침이 없으면 종성은 0"""
    return tuple(x for c in w for n in [ord(c) - 0xAC00] for x in (n // 588, n % 588 // 28, n % 28))


def links(words):
    """한 자리만 다른 낱말끼리 잇는다"""
    bag = defaultdict(list)
    for w in words:
        s = slots(w)
        for i in range(len(s)):
            bag[i, s[:i] + s[i + 1:]].append(w)
    near = {w: set() for w in words}
    for group in bag.values():
        for a in group:
            near[a].update(b for b in group if b != a)
    return {w: sorted(v) for w, v in near.items()}


def walk(near, start):
    """start에서 갈 수 있는 모든 낱말까지의 {낱말: (걸음 수, 바로 앞 낱말)}"""
    seen, todo = {start: (0, None)}, deque([start])
    while todo:
        w = todo.popleft()
        for x in near[w]:
            if x not in seen:
                seen[x] = (seen[w][0] + 1, w)
                todo.append(x)
    return seen


def path(near, a, b):
    seen = walk(near, a)
    if b not in seen:
        return None
    out = [b]
    while out[-1] != a:
        out.append(seen[out[-1]][1])
    return out[::-1]


def islands(near):
    left, out = set(near), []
    while left:
        group = set(walk(near, min(left)))
        out.append(sorted(group))
        left -= group
    return sorted(out, key=lambda g: (-len(g), g))


if __name__ == '__main__':
    words = [w for w in json.loads((HERE / 'data/words.json').read_text(encoding='utf-8')) if len(w) == 2]
    near = links(words)
    g = islands(near)
    big = g[0]
    steps, far = Counter(), (0, '', '')
    for a in big:
        for b, (d, _) in walk(near, a).items():
            if a < b:
                steps[d] += 1
                far = max(far, (d, a, b))
    n = sum(steps.values())
    top = sorted(((len(v), w) for w, v in near.items()), reverse=True)[:12]
    print('낱말', len(words), '큰 섬', len(big), '외딴 낱말', sum(len(x) == 1 for x in g), '다른 섬', Counter(map(len, g[1:])))
    print('평균 걸음', sum(d * c for d, c in steps.items()) / n, '가장 먼', far, path(near, *far[1:]), sorted(steps.items()))
    print('많이 이어진', top)
    print([x for x in g[1:] if len(x) > 3][:12])
    for s in ('사랑 이별', '사랑 미움', '시작 마감', '전쟁 평화', '겨울 여름', '아침 저녁', '친구 원수', '학생 선생', '거짓 진실', '눈물 웃음', '올해 내년', '작년 새해', '엄마 아빠', '가을 겨울', '남자 여자', '시골 도시', '고통 행복', '숙제 방학', '과거 미래', '시간 공간', '질문 대답', '가난 부자', '사람 사랑', '오늘 내일'):
        a, b = s.split()
        print(s, path(near, a, b) if a in near and b in near else '목록에 없음')
