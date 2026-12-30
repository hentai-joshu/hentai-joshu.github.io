"""Build each independent, self-contained study PWA with the Python standard library."""
import argparse
import base64
import hashlib
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
UI = ROOT / 'ui'


def text(path):
    return path.read_text(encoding='utf-8')


def emit(path, value):
    if not path.exists() or path.read_bytes() != value.encode():
        path.write_text(value, encoding='utf-8')


def fill(path, **values):
    return re.sub(r'@@(\w+)@@', lambda m: str(values[m[1]]), text(UI / path))


def load_courses():
    courses = json.loads(text(ROOT / 'courses.json'))
    for course in courses:
        key = course['id']
        course.setdefault('path', key)
        course.setdefault('legacy', key)
        course.setdefault('cache', key)
        course.setdefault('art', 'ginkgo')
        assert re.fullmatch('[a-z][a-z0-9_-]*', key)
        assert re.fullmatch('[a-z0-9_-]*', course['path'])
        assert re.fullmatch('[a-z][a-z0-9_]*', course['cache'])
        assert re.fullmatch('[a-z][a-z0-9_-]*', course['art'])
        assert re.fullmatch('[a-z][a-z0-9_-]*', course['legacy'])
        assert course['title'].strip()
    for key in ['id', 'path', 'legacy', 'cache']:
        assert len(set(c[key] for c in courses)) == len(courses), key
    return courses


def validate(data):
    chapters, cards = data['chapters'], data['cards']
    assert chapters and cards
    ns = {ch['n'] for ch in chapters}
    assert len(ns) == len(chapters) and all(isinstance(n, int) and n > 0 for n in ns)
    sections = {}
    for ch in chapters:
        assert ch['title'] and ch['points'] and all(len(p) == 2 and all(p) for p in ch['points'])
        ch.setdefault('notes', [])
        sections[ch['n']] = {s['id'] for s in ch['notes']}
        for s in ch['notes']:
            assert re.fullmatch('[a-zA-Z0-9_-]+', s['id']) and s['title']
            for tag in re.findall(r'<([^>]+)>', s['html']):
                if not re.fullmatch(r'/?(?:h[3-6]|li|ul|ol|div|strong|b|i|p|code|em|table|thead|tbody|tr|th|td|br|sup|sub|span|blockquote|mark|del|u|hr|small|dl|dt|dd|pre|a|s)(?: class="tablewrap")?/?', tag):
                    raise ValueError((s['id'], tag))
    ids, old = set(), set()
    for c in cards:
        assert c['q'] and c['a'] and c['ch'] in ns
        assert re.fullmatch('[a-zA-Z0-9_-]+', c['id']) and c['id'] not in ids
        ids.add(c['id'])
        assert not c.get('ref') or c['ref'] in sections[c['ch']], c['id']
        if 'choices' in c:
            assert len(c['choices']) == len(set(c['choices'])) == 3 and all(c['choices'])
        for n in c.get('legacy', []):
            assert n not in old, n
            old.add(n)
    assert ns == {c['ch'] for c in cards}


def load_past(course):
    path = ROOT / 'past' / (course['id'] + '.json')
    if not path.exists():
        return None
    past = json.loads(text(path))
    papers = {str(p['id']): p for p in past.get('papers', [])}
    ids = set()
    for p in papers.values():
        assert p.get('title') and p.get('term') and str(p.get('url', '')).startswith('https://www.cc98.org/')
        p['items'] = [{'t': it['t'], 'card': it.get('card', '')} if isinstance(it, dict) else {'t': str(it), 'card': ''}
                      for it in p.get('items', [])]
    for pc in past.get('cards', []):
        assert re.fullmatch(r'p[0-9]+', pc['id']) and pc['id'] not in ids, pc['id']
        ids.add(pc['id'])
        assert pc['q'] and pc['a'] and isinstance(pc['ch'], int)
        assert pc.get('kind') and pc.get('group') and pc.get('answerSource'), pc['id']
        for tid in pc.get('papers', []):
            assert str(tid) in papers, (pc['id'], tid)
    for p in papers.values():
        for it in p['items']:
            assert it['t']
            if it['card']:
                assert it['card'] in ids, (p['id'], it['card'])
    return past


def build(course, courses, out):
    data = json.loads(text(ROOT / 'content' / (course['id'] + '.json')))
    past = load_past(course)
    if past:
        for pc in past['cards']:
            row = dict(
                id=pc['id'], ch=pc['ch'], q=pc['q'], a=pc['a'], ref=pc.get('ref', ''),
                past=dict(kind=pc['kind'], group=pc['group'], terms=pc.get('terms', []),
                          hits=pc.get('hits', []), weight=pc.get('weight', 1),
                          times=int(pc['times']) if pc.get('times') is not None else max(1, len(pc.get('hits', []))),
                          answerSource=pc['answerSource'], papers=[str(x) for x in pc.get('papers', [])],
                          note=pc.get('note', ''), verify=bool(pc.get('verify', False))))
            if pc.get('choices'):
                row['choices'] = [str(x) for x in pc['choices']]
            data['cards'].append(row)
        data['past'] = dict(note=past.get('note', ''), papers=past.get('papers', []),
                            examInfo=past.get('examInfo', []), groups=past.get('groups', []))
    validate(data)
    data.update(course=course, courses=courses)
    title = course['title']
    plate = (UI / (course['art'] + '.webp')).read_bytes()
    markup = fill('page.template.html', title=html.escape(title), legacy=course['legacy'],
                  style=text(UI / 'study.css'), script=text(UI / 'review.js') + '\n' + text(UI / 'study.js'),
                  data=json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c'),
                  art='data:image/webp;base64,' + base64.b64encode(plate).decode())
    manifest = dict(name=title + ' · 温习', short_name=title, start_url='./index.html', scope='./',
                    display='standalone', background_color='#f6f5ef', theme_color='#f6f5ef', lang='zh-CN',
                    icons=[dict(src=f'icon-{size}.png', sizes=f'{size}x{size}', type='image/png',
                                purpose='any maskable') for size in (192, 512)])
    out.mkdir(parents=True, exist_ok=True)
    emit(out / 'index.html', markup)
    emit(out / 'manifest.webmanifest', json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
    for size in (180, 192, 512):
        name = f'icon-{size}.png'
        image = (UI / name).read_bytes()
        if not (out / name).exists() or (out / name).read_bytes() != image:
            (out / name).write_bytes(image)
    version = hashlib.sha256()
    for name in ('index.html', 'manifest.webmanifest', 'icon-180.png', 'icon-192.png', 'icon-512.png'):
        version.update((out / name).read_bytes())
    emit(out / 'sw.js', fill('sw.template.js', prefix=course['cache'], hash=version.hexdigest()[:12]))
    print(title, len(data['chapters']), 'chapters', len(data['cards']), 'questions', version.hexdigest()[:12])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, default=ROOT, help='root of the generated site')
    parser.add_argument('--course', help='build one course directly inside --out')
    args = parser.parse_args()
    courses = load_courses()
    if args.course:
        selected = [c for c in courses if c['id'] == args.course]
        if len(selected) != 1:
            parser.error('unknown course')
        folder = args.out if args.out != ROOT else ROOT / selected[0]['path']
        build(selected[0], courses, folder)
    else:
        for course in courses:
            build(course, courses, args.out / course['path'])


if __name__ == '__main__':
    main()
