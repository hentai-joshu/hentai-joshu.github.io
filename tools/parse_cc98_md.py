# -*- coding: utf-8 -*-
"""把临床营养学 CC98-历年题.md 的 A1–A9 / B1 / B2 原题条目解析成结构化列表，供构建器复用。"""
import re
from pathlib import Path

MD_PATH = Path('/Volumes/mly/Documents/学习/大四上/临床营养学/CC98-历年题.md')
CIRCLED = '①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳'

CLEAN_TERM = {
    'A1': '2024–2025 秋冬',
    'A2': '2023–2024 春夏',
    'A3': '2019 夏 / 2019 冬',
    'A4': '2018–2019 冬',
    'A5': '2018 夏',
    'A6': '2018 夏（同场另一帖互证）',
    'A7': '2017 冬（2017-01 考）',
    'A8': '2018 级（学期未注）',
    'A9': '2014–2015',
}

EXAM_TERM = {
    'A1': '24–25秋冬',
    'A2': '23–24春夏',
    'A3': None,  # 由条目前缀判断 19夏 / 19冬
    'A4': '18–19冬',
    'A5': '18夏',
    'A6': '18夏',
    'A7': '17冬',
    'A8': '2018级',
    'A9': '14–15',
}


def plain(s):
    s = s.replace('**', '').replace('`', '').strip()
    return re.sub(r'\s+', ' ', s)


def split_items(body):
    """把一个原帖 bullet 的正文拆成独立条目。"""
    s = body.strip()
    # 先去掉开头的编号提示括号，如（保留原帖 1–5）、（原帖 1–3）、（原帖：...）保留原帖说明但保留说明有价值
    circled = [m for m in re.finditer('[' + CIRCLED + ']', s)]
    if len(circled) >= 2:
        parts = []
        for i, m in enumerate(circled):
            end = circled[i + 1].start() if i + 1 < len(circled) else len(s)
            txt = s[m.start() + 1:end].strip(' ；;、。')
            parts.append(plain(txt))
        return parts
    # 数字编号切分：匹配「；2.」「 2.」「：2.」后非小数点数字（排除 1.5 等小数）
    num_matches = list(re.finditer(r'(?:^|[；;：:]\s*|\s{1,3})([1-9]\d?)\.\s*', s))
    if len(num_matches) >= 2 and num_matches[0].start() < 12:
        parts = []
        for i, m in enumerate(num_matches):
            start = m.end()
            end = num_matches[i + 1].start() if i + 1 < len(num_matches) else len(s)
            txt = s[start:end].strip(' ；;、。')
            parts.append(plain(txt))
        # 保留开头括号说明若有
        return parts
    # 分号切分
    parts = [plain(p) for p in re.split(r'[；;]\s*', s) if plain(p) and plain(p) not in ('。', '，')]
    if len(parts) >= 2:
        return parts
    if '、' in s:
        dparts = [plain(x) for x in s.split('、')]
        if len(dparts) >= 3 and all(len(x) <= 10 for x in dparts):
            return dparts
    return [plain(s)]


def parse_all(md_path=MD_PATH):
    text = Path(md_path).read_text(encoding='utf-8')
    papers = []
    by_key = {}

    # A1–A9
    pattern = re.compile(r'^#### (A\d) · (\d+) · (.+?)（([^（）]+)）\s*$', re.M)
    matches = list(pattern.finditer(text))
    for idx, m in enumerate(matches):
        key, tid, raw_title, meta = m.group(1), m.group(2), m.group(3), m.group(4)
        start = m.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else text.find('\n### B.', start)
        block = text[start:end]
        lines = block.splitlines()
        note_parts = []
        url = f'https://www.cc98.org/topic/{tid}'
        items = []
        for ln in lines:
            ln = ln.strip()
            if not ln:
                continue
            if ln.startswith('链接：'):
                note_parts.append(plain(ln.split('链接：', 1)[1].split(' ', 1)[1] if '**' in ln else ''))
                mnote = re.search(r'\*\*(.+?)\*\*', ln)
                if mnote:
                    note_parts = [plain(mnote.group(1))]
                continue
            if ln.startswith('- **'):
                mb = re.match(r'- \*\*(.+?)\*\*[：:]\s*(.*)$', ln)
                if not mb:
                    continue
                label, body = plain(mb.group(1)), mb.group(2)
                if '试卷结构' in label:
                    note_parts.insert(0, plain(label) + '：' + plain(body))
                    continue
                # 跳过纯说明性 bullet
                pieces = split_items(body)
                sub_tag = ''
                if key == 'A3':
                    if '2019 夏' in label:
                        sub_tag = '19夏·'
                    elif '2019 冬' in label:
                        sub_tag = '19冬·'
                elif '2楼补充' in label:
                    sub_tag = '2楼补充·'
                elif '6楼帖内答案' in label:
                    sub_tag = '6楼答·'
                kind_hint = label.split('（')[0].split('(')[0]
                kind_hint = re.sub(r'^2019\s*[夏冬]\s*·\s*', '', kind_hint)
                kind_hint = re.sub(r'\d.*$', '', kind_hint).strip(' ·')
                if key == 'A4' and label.startswith('考后'):
                    continue
                if key == 'A4' and ('考了这张卷子' in body or '没有历年题' in body):
                    note_parts.append('考后交流：' + plain(body))
                    continue
                for j, txt in enumerate(pieces):
                    if txt in ('忘了', '1. 忘了', '记不清了', '主楼未写', '2. 记不清了'):
                        t = f'〔{sub_tag or kind_hint}〕{txt}（原帖未回忆出）'
                        items.append(dict(t=t, src=txt, label=label, tag=sub_tag, kind=kind_hint, raw=txt, meta_only=False, unrecalled=True))
                    else:
                        t = (f'〔{sub_tag}〕' if sub_tag else '') + txt
                        items.append(dict(t=t, src=txt, label=label, tag=sub_tag, kind=kind_hint, raw=txt, meta_only=False, unrecalled=False))
        # 处理 A2 单独 bullet 选择说明
        papers.append(dict(
            id=key, tid=tid, term=CLEAN_TERM.get(key, key), group='考后回忆原帖',
            title=raw_title, url=url, note=' '.join(x for x in note_parts if x),
            rawItems=items,
        ))
        by_key[key] = papers[-1]

    # B1 紫字 47 条
    i1 = text.find('#### B1 ·')
    i2 = text.find('#### B2 ·')
    b1block = text[i1:i2]
    b1items = []
    for ln in b1block.splitlines():
        ln = ln.strip()
        mp = re.match(r'- p(\d+)：(.+)$', ln)
        if not mp:
            continue
        page, rest = mp.group(1), mp.group(2)
        for piece in [plain(x) for x in re.split(r'[；;]', rest) if plain(x)]:
            # 「纤维素的生理学作用？」去末尾问号保留语义
            b1items.append(dict(t=f'〔紫字 p{page}〕{piece}', src=piece, label=f'p{page}', tag=f'p{page}',
                               kind='讲义紫字考点', raw=piece, meta_only=False, unrecalled=False, page=int(page)))
    pages = sorted({x['page'] for x in b1items})
    papers.append(dict(
        id='B1', tid='4961616', term=f'讲义紫字考点（{len(b1items)} 条 · 年份未标）', group='讲义标注考点',
        title='4961616《临床营养学整理讲义》紫色字体考点',
        url='https://www.cc98.org/topic/4961616',
        note=f'作者注明「紫色字体表示历年题」，讲义第 {pages[0]}–{pages[-1]} 页共 {len(b1items)} 条标注，原文未注具体年份——这些只作年份未标的高频考点，不计入「考过 N 次」的次数。',
        rawItems=b1items,
    ))

    # B2 7 处自标
    i3 = text.find('#### B3 ·')
    b2block = text[i2:i3]
    b2items = []
    b2_specs = [
        ('考过：住院病人最常用的营养风险评估？', '考过·住院病人最常用的营养风险评估', '第24行'),
        ('「营养评估的名词解释？」', '营养评估的名词解释', '第25行'),
        ('营养支持的目的', '营养支持的目的（讲义笔记列 4 条答案）', '第43行'),
        ('SGA体格检查包括什么 如何评价肌肉消失 图片中的肌肉消失评分是多少', 'SGA 体格检查、如何评价肌肉消失（图片评分）', '第48行'),
        ('如何测量腰围', '如何测量腰围', '第49行'),
        ('消化性疾病与营养失衡的关系', '消化性疾病与营养失衡的关系；低渣饮食？', '第53行'),
        ('历年题：肿瘤相关营养结局及其成因：贫血、消瘦、恶病质、WBC减少、凝血功能异常', '肿瘤相关营养结局及其成因（讲义自标并列 5 项要点）', '第133行'),
    ]
    for needle, src, where in b2_specs:
        assert needle in b2block, (needle)
        for sub in src.split('；'):
            b2items.append(dict(t=f'〔讲义{where}自标〕{sub}', src=sub, label=where, tag=where,
                               kind='讲义自标历年题', raw=sub, meta_only=False, unrecalled=False))
    papers.append(dict(
        id='B2', tid='4964255', term=f'分章笔记「历年题」自标（{len(b2items)} 处）', group='讲义标注考点',
        title='4964255 分章复习笔记中的「历年题」/「考过」自标',
        url='https://www.cc98.org/topic/4964255',
        note='同学在分章笔记旁标注「历年题：/考过：」的 7 处原话，非独立试卷，故同样不计入明确考期次数。',
        rawItems=b2items,
    ))

    # B3-16 2016 年 17 条（pluf3cgx 附件，精确照录）
    s16 = [
        ('名解', ['胃炎', '肠外营养', '营养评估', '恶液质', '急性肾损伤']),
        ('填空', ['糖尿病的机制', '乳糖不耐症机制', '最常用的两种住院病人营养评估方法',
                '碳水化合物摄入过多使 1,2,3 上升而 HDL 下降', '肾脏病营养治疗的要点是限制总能量和蛋白质的摄入量']),
        ('简答', ['腰围的测量', '膳食营养调查的方法', '尿酸性肾病的营养治疗原则', '癌症的营养预防原则之类', '少渣饮食的定义和生理意义']),
        ('问答', ['一个肥胖的女性，问她的饮食干预计划', '肾脏相关的营养素（至少列5种），并问这些营养素与肾脏的关联']),
    ]
    b3items = []
    for kind, arr in s16:
        for j, s in enumerate(arr, 1):
            b3items.append(dict(t=f'〔16年{kind}{j}〕{s}', src=s, label=f'16年{kind}', tag=f'{kind}{j}',
                               kind=kind, raw=s, meta_only=False, unrecalled=False))
    papers.append(dict(
        id='B3-16', tid='4961573', term=f'2016 年回忆（附件汇编 · {len(b3items)} 条）', group='考后回忆原帖',
        title='2016 年临床营养学历年题（来自 4961573 附件《临床营养学历年题》）',
        url='https://www.cc98.org/topic/4961573',
        note='原帖其他独立网页没有这一年，是《历年题汇编》附件独有部分；同样属于考生回忆、非官方。',
        rawItems=b3items,
    ))

    for p in papers:
        by_key[p['id']] = p
    return papers, by_key


if __name__ == '__main__':
    papers, _ = parse_all()
    for p in papers:
        print('====', p['id'], p['term'], len(p['rawItems']), 'items')
        print('  note:', p['note'][:120])
        for i, it in enumerate(p['rawItems']):
            print(f'  [{i}] {it["t"][:95]}')
