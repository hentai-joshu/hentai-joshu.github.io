#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《中医学（研）》复习站点生成器

用法（第 14、15 次课补上后直接重跑即可）：
    python3 build_site.py

读取  /Volumes/mly/Documents/CampusAgent/课程/中医学（研）/第N次 YYYY-MM-DD/总结.md
输出  同目录的 index.html、manifest.webmanifest、sw.js（图标缺失时自动生成）
"""
from __future__ import annotations

import html
import json
import re
import hashlib
import pathlib
import datetime

ROOT = pathlib.Path('/Volumes/mly/Documents/CampusAgent/课程/中医学（研）')
OUT = pathlib.Path(__file__).resolve().parent

# 每课的短标签（目录用），只影响展示，不改动笔记原文
TOPICS = {
    1: '绪论 · 中医发展史与阴阳学说',
    2: '五行学说 · 中医学基本特点',
    3: '藏象学说',
    4: '病因病机（一）',
    5: '精气血津液 · 体质',
    6: '病因病机（二）',
    7: '四诊：望诊 · 闻诊 · 问诊（上）',
    8: '四诊：问诊（续）· 脉诊 · 八纲辨证',
    9: '脏腑辨证 · 六经／卫气营血／三焦辨证',
    10: '治则治法',
    11: '中药概述 · 中药各论（上）',
    12: '中药各论（下）· 方剂入门',
    13: '方剂各论 · 咳嗽辨证',
    14: '胃痛 · 黄疸 · 水肿 · 病案分析串讲',
    15: '（待补）',
}

STAR_WORDS = ['常考', '必考', '重点', '必背', '考试', '名解', '考点',
              '记住', '背熟', '背诵', '最重要', '关键', '一定',
              '区别', '鉴别', '辨证要点', '鉴别要点']


# --------------------------------------------------------------------------
# markdown → html（只覆盖笔记里实际出现的语法：标题、列表、表格、加粗、引用）
# --------------------------------------------------------------------------
def esc(s: str) -> str:
    return html.escape(s, quote=False)


def inline(s: str) -> str:
    s = esc(s)
    s = re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', s)   # 链接只留文字（相对路径在站点里失效）
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    return s


def table_html(rows):
    cells = [[c.strip() for c in r.strip().strip('|').split('|')] for r in rows]
    sep = len(cells) > 1 and all(re.fullmatch(r':?-{2,}:?', c.replace(' ', '')) for c in cells[1])
    head = cells[0] if sep else None
    body = cells[2:] if sep else cells
    h = '<div class="tw"><table>'
    if head:
        h += '<thead><tr>' + ''.join('<th>' + inline(c) + '</th>' for c in head) + '</tr></thead>'
    h += '<tbody>' + ''.join(
        '<tr>' + ''.join('<td>' + inline(c) + '</td>' for c in r) + '</tr>' for r in body
    ) + '</tbody></table></div>'
    return h


def collect_list(lines, i):
    """收集一个（可嵌套）列表，返回 (items, next_i)。items = [[indent, text], ...]"""
    items = []
    n = len(lines)
    while i < n:
        raw = lines[i]
        s = raw.strip()
        m = re.match(r'^(\s*)[-*]\s+(.*)$', raw)
        if m:
            items.append([len(m.group(1).expandtabs(4)), m.group(2)])
            i += 1
        elif items and s and (raw.startswith(' ') or raw.startswith('\t')):
            items[-1][1] += ' ' + s
            i += 1
        elif not s:
            j = i + 1
            while j < n and not lines[j].strip():
                j += 1
            if j < n and re.match(r'^\s*[-*]\s+', lines[j]):
                i = j
                continue
            break
        else:
            break
    return items, i


def list_html(items):
    def rec(i, ind):
        out = ['<ul>']
        while i < len(items) and items[i][0] >= ind:
            d, t = items[i]
            i += 1
            sub = []
            while i < len(items) and items[i][0] > d:
                sub.append(items[i])
                i += 1
            s = '<li>' + inline(t)
            if sub:
                s += list_html(sub)
            s += '</li>'
            out.append(s)
        out.append('</ul>')
        return ''.join(out), i

    return rec(0, items[0][0])[0]


def md_html(lines):
    out = []
    i = 0
    n = len(lines)
    while i < n:
        s = lines[i].strip()
        if not s:
            i += 1
            continue
        if s.startswith('#### '):
            out.append('<h4>' + inline(s[5:]) + '</h4>')
            i += 1
            continue
        if s.startswith('### '):
            out.append('<h3>' + inline(s[4:]) + '</h3>')
            i += 1
            continue
        if s.startswith('## '):
            out.append('<h3 class="part">' + inline(s[3:]) + '</h3>')
            i += 1
            continue
        if s.startswith('|'):
            rows = []
            while i < n and lines[i].strip().startswith('|'):
                rows.append(lines[i].strip())
                i += 1
            out.append(table_html(rows))
            continue
        if s.startswith('>'):
            q = []
            while i < n and lines[i].strip().startswith('>'):
                t = lines[i].strip()[1:]
                q.append(t[1:] if t.startswith(' ') else t)
                i += 1
            if q and q[0].strip() == '[!IMPORTANT]':
                out.append('<div class="callout">' + md_html(q[1:]) + '</div>')
            else:
                out.append('<blockquote>' + md_html(q) + '</blockquote>')
            continue
        if re.match(r'^[-*] ', s):
            items, i = collect_list(lines, i)
            out.append(list_html(items))
            continue
        if re.match(r'^\d+[.)] ', s):
            buf = []
            while i < n and (re.match(r'^\d+[.)] ', lines[i].strip()) or lines[i].startswith('   ')):
                buf.append(lines[i].strip())
                i += 1
            out.append('<ol>' + ''.join('<li>' + inline(re.sub(r'^\d+[.)] ', '', x)) + '</li>' for x in buf) + '</ol>')
            continue
        if re.fullmatch(r'-{3,}', s):
            out.append('<hr>')
            i += 1
            continue
        if s.startswith('**教师**') or s.startswith('**材料**'):
            out.append('<p class="lmeta">' + inline(s) + '</p>')
            i += 1
            continue
        # 段落
        buf = [s]
        i += 1
        while i < n and lines[i].strip() and not re.match(
                r'^(#{2,4} |\||>|[-*] |\d+[.)] |-{3,})', lines[i].strip()):
            buf.append(lines[i].strip())
            i += 1
        out.append('<p>' + inline(' '.join(buf)) + '</p>')
    return '\n'.join(out)


# --------------------------------------------------------------------------
# 笔记结构解析
# --------------------------------------------------------------------------
def split_sections(text):
    lines = text.split('\n')
    pre, secs = [], {}
    cur = pre
    for ln in lines:
        m = re.match(r'^##\s+(.+?)\s*$', ln)
        if m:
            cur = secs.setdefault(m.group(1), [])
        else:
            cur.append(ln)
    return pre, secs


def split_h3(lines):
    """返回 [(title or None, body_lines)]；第一段可能没有 ### 标题。"""
    out = [[None, []]]
    for ln in lines:
        m = re.match(r'^###\s+(.+?)\s*$', ln)
        if m:
            out.append([m.group(1), []])
        else:
            out[-1][1].append(ln)
    return out


def parse_qa(lines):
    """从「要点回顾」的 `- **问题**\n  答案` 列表解析问答。"""
    text = '\n'.join(lines)
    chunks = re.split(r'(?m)^- \*\*', text)[1:]
    out = []
    for ch in chunks:
        q, sep, rest = ch.partition('**')
        if not sep:
            continue
        body = []
        for ln in rest.split('\n'):
            t = ln.strip()
            if t:
                body.append(re.sub(r'^[-*]\s+', '', t))
        ans = ' '.join(body)
        out.append((q.strip(), ans))
    return out


def strip_time(s):
    return re.sub(r'\s*[（(][^（）()]*\d+:\d+[^（）()]*[）)]\s*$', '', s).strip()


def load_lessons():
    lessons = []
    for d in ROOT.glob('第*次*'):
        m = re.match(r'第(\d+)次\s*(\d{4}-\d{2}-\d{2})', d.name)
        f = d / '总结.md'
        if m and f.exists():
            lessons.append({'n': int(m.group(1)), 'date': m.group(2), 'text': f.read_text(encoding='utf-8')})
    lessons.sort(key=lambda x: x['n'])
    return lessons


def build(lessons):
    docs, toc, cards = [], [], []
    n_cards = 0

    for L in lessons:
        n, date = L['n'], L['date']
        pre, secs = split_sections(L['text'])
        pre = [l for l in pre if not l.startswith('# ')]
        summ = split_h3(secs.get('整堂课总结', []))
        qa = parse_qa(secs.get('要点回顾', []))
        check = secs.get('待核对', [])

        topic = TOPICS.get(n, '')
        # ---- 全文 ----
        parts = ['<section class="lesson" data-n="%d">' % n]
        parts.append('<h2 id="ch%d">第 %d 次课 · %s<span class="ltopic">%s</span></h2>'
                     % (n, n, date, esc(topic)))
        parts.append(md_html(pre))

        subs = []
        k = 0
        for title, body in summ:
            if title is None:
                if any(x.strip() for x in body):
                    parts.append(md_html(body))
                continue
            k += 1
            sid = 'ch%d-%d' % (n, k)
            subs.append((sid, title))
            parts.append('<h3 id="%s">%s</h3>' % (sid, inline(title)))
            parts.append(md_html(body))

        # 要点回顾：折叠式问答
        parts.append('<h3 class="part" id="ch%d-r">要点回顾</h3>' % n)
        parts.append('<div class="qalist">')
        for q, a in qa:
            parts.append('<details class="qitem"><summary>%s</summary><div class="qans">%s</div></details>'
                         % (inline(q), inline(a)))
        parts.append('</div>')

        if check:
            parts.append('<h3 class="part" id="ch%d-c">待核对</h3>' % n)
            parts.append(md_html(check))

        parts.append('</section>')
        docs.append('\n'.join(parts))

        # ---- 卡片 ----
        lesson_cards = 0
        for q, a in qa:
            term = strip_time(q)
            ans = strip_time(a)
            star = 1 if any(w in (q + a) for w in STAR_WORDS) else 0
            cards.append({'i': n_cards, 'ch': n, 'term': term, 'def': inline(ans), 'star': star})
            n_cards += 1
            lesson_cards += 1
        n_star = sum(c['star'] for c in cards if c['ch'] == n)

        toc.append({'n': n, 'date': date, 'topic': topic, 'subs': subs,
                    'cards': lesson_cards, 'star': n_star})

    return docs, toc, cards


# --------------------------------------------------------------------------
# 页面
# --------------------------------------------------------------------------
EXTRA_CSS = r'''
.ltopic{display:block;font-size:.62em;font-weight:500;color:var(--muted);margin-top:3px}
.callout{border:1px solid var(--line);border-left:4px solid var(--accent);background:var(--card);
  border-radius:0 10px 10px 0;padding:8px 13px;margin:1em 0;font-size:.92em}
.callout p{margin:.4em 0}
.callout p:first-child{font-size:1.02em}
.lmeta{font-size:.78em;color:var(--muted);line-height:1.7;margin:.3em 0}
.qitem{border-bottom:1px solid var(--line);padding:8px 0}
.qitem summary{cursor:pointer;font-weight:600;font-size:.95em}
.qitem .qans{padding:4px 0 2px;font-size:.92em}
#doc h3.part{margin-top:2.2em;border-top:1px solid var(--line);padding-top:1em}
.lesson{padding-bottom:1.5em}
.hints{font-size:.82em;color:var(--muted);line-height:1.7}
.hints ul{margin:.4em 0;padding-left:1.2em}
.hints li{margin:.35em 0}
#view-cards .empty{color:var(--muted);font-size:.9em;padding:24px 4px;text-align:center}
'''


def page_html(docs, toc, cards):
    n_lessons = len(toc)
    total_sections = sum(len(t['subs']) for t in toc)
    total_cards = len(cards)

    toc_rows = []
    for t in toc:
        subs = ['<a class="sub first" href="#ch{n}" data-target="ch{n}">进入全文 · {s} 小节</a>'
                .format(n=t['n'], s=len(t['subs']))]
        for sid, title in t['subs']:
            subs.append('<a class="sub" href="#%s" data-target="%s">%s</a>' % (sid, sid, inline(title)))
        toc_rows.append(
            '<details class="tocch"><summary><span class="tname">第 %d 次 · %s · %s</span>'
            '<span class="badge">★%d</span></summary><div class="subs">%s</div></details>'
            % (t['n'], t['date'][5:], esc(t['topic']), t['star'], '\n'.join(subs)))

    ch_opts = ''.join('<option value="%d">第 %d 次课 · %s</option>' % (t['n'], t['n'], esc(t['topic']))
                      for t in toc)

    doc_html = '\n'.join(docs)
    cards_json = json.dumps(cards, ensure_ascii=False).replace('</', '<\\/')

    html_doc = TEMPLATE.replace('__TOC_ROWS__', '\n'.join(toc_rows))
    html_doc = html_doc.replace('__DOC__', doc_html)
    html_doc = html_doc.replace('__CH_OPTIONS__', ch_opts)
    html_doc = html_doc.replace('__CARDS_JSON__', cards_json)
    html_doc = html_doc.replace('__N_LESSONS__', str(n_lessons))
    html_doc = html_doc.replace('__N_SECTIONS__', str(total_sections))
    html_doc = html_doc.replace('__N_CARDS__', str(total_cards))
    html_doc = html_doc.replace('__CSS__', (OUT / 'base.css').read_text(encoding='utf-8') + EXTRA_CSS)
    html_doc = html_doc.replace('__JS__', JS)
    return html_doc


TEMPLATE = r'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="robots" content="noindex,nofollow">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>中医学（研）· 期末复习</title>
<meta name="theme-color" content="#8a5a2b">
<link rel="manifest" href="manifest.webmanifest">
<link rel="apple-touch-icon" href="icon-180.png">
<link rel="icon" href="icon-192.png">
<style>__CSS__</style>
</head>
<body>
<header id="bar">
  <nav class="tabs" aria-label="视图">
    <button class="tab active" data-view="toc">目录</button>
    <button class="tab" data-view="text">全文</button>
    <button class="tab" data-view="cards">自测</button>
  </nav>
  <a class="icon" href="./fzbio/" title="切换到发育生物学复习站" style="text-decoration:none;display:inline-flex;align-items:center;justify-content:center">🧬</a>
  <a class="icon" href="./nutrition/" title="切换到临床营养学复习站" style="text-decoration:none;display:inline-flex;align-items:center;justify-content:center">🥗</a>
  <button class="icon" id="btnSearch" title="搜索">🔍</button>
  <button class="icon" id="btnTheme" title="切换主题">◐</button>
</header>

<section id="view-toc" class="view active">
  <div class="metacard">
    <div class="mtitle">中医学（研）· 2026–2027 秋冬 · 期末复习</div>
    <div class="mrow"><span class="mk">收录</span><span class="mv">第 1–__N_LESSONS__ 次课 · __N_SECTIONS__ 个小节 · __N_CARDS__ 张自测卡</span></div>
    <div class="mrow"><span class="mk">考试</span><span class="mv">B 卷。题型（第 14 次课口述六种）：单选、多选、名词解释、简答、论述、病案分析；「不会太难，注重原理」。时间与考场尚未见官方公布。</span></div>
    <div class="mrow"><span class="mk">作业</span><span class="mv">课后作业 1 已交 · <b>课后作业 2 未交</b>，截止 2027-01-08 23:59（<span id="cd"></span>）。题目：中药汤剂煎药时应注意哪些问题？</span></div>
    <div class="mrow legend">★ = 老师课上强调「常考 / 重点 / 必背」或易混鉴别的要点。自测进度保存在本机浏览器。</div>
  </div>

  <div class="metacard hints">
    <div class="mtitle">老师说过的考试线索</div>
    <ul>
      <li><b>第 9 次课</b>：B 卷，单项选择、多项选择、问答题、病案分析；「题目不会有太大变化」。</li>
      <li><b>第 10 次课</b>：治则治法「肯定会有考试」；常考<b>热因热用、寒因寒用、塞因塞用、通因通用</b>；名词解释可能考<b>治病求本、同病异治／异病同治</b>。</li>
      <li><b>第 12 次课</b>：<b>君臣佐使</b>「平常考试考得比较多」。</li>
      <li><b>第 13 次课</b>：病案分析「分值都不低」，做对「30 分，及格无忧」（按 100 分卷估算的口述说法，与第 14 次的 15 分说法不一致）；选择题多从十个证型里选一；方剂重点记药味少的小方；风寒袭肺记不住杏苏散，写麻黄汤四味也可以。</li>
      <li><b>第 14 次课（最后一次课）</b>：① 总基调：考试<b>不会太难</b>，注重中医原理与理论掌握。② 题型六种：单选、多选、名词解释、简答、论述、病案分析。③ 病案题「跟课堂上讲的形式一样」，必须同时写<b>疾病诊断 + 证候诊断</b>（只写证型不写病名必丢分，「虽然咳嗽很简单，你不写这个病就没有」）；老师口述以往分值约数：总分约 15 分、疾病诊断约 2 分、证候诊断/分析约 6～8 分、治法方药约 2 分（字幕此段数字不清、归属待定），<b>「基本诊断分八分要拿到」</b>（各项相加对不齐 15 分、且他声明「今年具体什么情况我不了解」，仅作参考）。④ 治法方药：「可能不大会要求写药物」，简单方写一写、复杂方不写也没关系（以当年考试要求为准）。⑤ 答题模板：按<b>病因—病位—病机—症状</b>链条解释每一个主要症状，把证候每个表现与核心病机（如湿热）联系；实在不会先用<b>八纲</b>定阴阳表里寒热虚实。⑥ 外感必写外来邪气 + 表证（恶寒发热、头痛身痛、脉浮：风寒浮紧、风热浮数）；内伤不谈外邪，直接从脏腑亏虚（脾阳亏虚、肾阳衰微）入手。⑦ 不重点考：三个与西医病名高度相关、第 10 版教材才有的咳嗽证型（反流性食管炎相关、鼻炎相关、咳嗽变异性哮喘），「考的几率不高」。</li>
    </ul>
  </div>

  <div class="toc">
__TOC_ROWS__
  </div>
  <p class="tocfoot">提示：全文页可用右上角 🔍 搜索（Ctrl/⌘+K）。自测页可按课次筛选，点卡片翻面。想装到桌面：用浏览器打开本页 →「安装应用」。老师已说明第 14 次（2026-12-25）为最后一次课；若第 15 次（2027-01-05 排课）仍开课，写好总结后重跑 build_site.py 即可更新。</p>
</section>

<section id="view-text" class="view">
  <div class="readingbar">字号
    <button class="fs" data-fs="15">小</button>
    <button class="fs" data-fs="17">中</button>
    <button class="fs" data-fs="19">大</button>
    <button class="fs" data-fs="22">特大</button>
  </div>
  <article id="doc">
__DOC__
  </article>
</section>

<section id="view-cards" class="view">
  <div class="filters">
    <select id="chFilter"><option value="">全部课次</option>__CH_OPTIONS__</select>
    <label class="chk"><input type="checkbox" id="starOnly"> 只看 ★</label>
    <label class="chk"><input type="checkbox" id="unseenOnly"> 只看未掌握</label>
  </div>
  <div class="prow"><span id="progText"></span><span id="poolText"></span></div>
  <div class="progress"><i id="progBar"></i></div>
  <div class="flashcard" id="flashcard">
    <div class="chip" id="cardCh"></div>
    <div class="term" id="cardTerm"></div>
    <div class="def hidden" id="cardDef"></div>
    <div class="hint" id="cardHint">点击卡片显示答案</div>
  </div>
  <div class="acts">
    <button class="bad" id="btnBad">不会</button>
    <button class="good" id="btnGood">会了</button>
  </div>
  <div class="nav">
    <button id="btnPrev">上一张</button>
    <button id="btnNext">下一张</button>
    <button id="btnShuffle">打乱</button>
    <button id="btnReset">重置进度</button>
  </div>
</section>

<button id="top" title="回到顶部">↑</button>

<div id="searchWrap" class="hidden">
  <div class="sbar"><input id="q" placeholder="搜索全文：辨证、方剂、穴位…" autocomplete="off"><button id="qclose">关闭</button></div>
  <div id="results"></div>
</div>

<script>var CARDS = __CARDS_JSON__;</script>
<script>__JS__</script>
</body>
</html>
'''

JS = r'''
(function () {
  'use strict';
  var $$ = function (s) { return Array.prototype.slice.call(document.querySelectorAll(s)); };

  /* ---------- 视图切换 ---------- */
  var views = { toc: document.getElementById('view-toc'), text: document.getElementById('view-text'), cards: document.getElementById('view-cards') };
  var tabs = $$('.tab');
  var curView = 'toc';
  function showView(name) {
    curView = name;
    Object.keys(views).forEach(function (k) { views[k].classList.toggle('active', k === name); });
    tabs.forEach(function (t) { t.classList.toggle('active', t.dataset.view === name); });
    document.body.classList.toggle('in-text', name === 'text');
    window.scrollTo(0, 0);
  }
  tabs.forEach(function (t) { t.addEventListener('click', function () { showView(t.dataset.view); }); });

  function flash(el) {
    el.classList.add('flash');
    setTimeout(function () { el.classList.remove('flash'); }, 1500);
  }

  document.addEventListener('click', function (e) {
    var a = e.target.closest ? e.target.closest('a[data-target]') : null;
    if (!a) return;
    e.preventDefault();
    var id = a.getAttribute('data-target');
    showView('text');
    var el = document.getElementById(id);
    if (el) setTimeout(function () { el.scrollIntoView({ block: 'start' }); flash(el); }, 30);
  });

  /* ---------- 字号 / 主题 ---------- */
  var fsBtns = $$('.fs');
  var fs = parseInt(localStorage.getItem('zy_fs') || '17', 10);
  function applyFs() {
    document.documentElement.style.setProperty('--fs', fs + 'px');
    fsBtns.forEach(function (b) { b.classList.toggle('on', +b.dataset.fs === fs); });
  }
  fsBtns.forEach(function (b) { b.addEventListener('click', function () { fs = +b.dataset.fs; localStorage.setItem('zy_fs', fs); applyFs(); }); });
  applyFs();

  var themeBtn = document.getElementById('btnTheme');
  var theme = localStorage.getItem('zy_theme') || 'auto';
  var mq = window.matchMedia ? window.matchMedia('(prefers-color-scheme: dark)') : null;
  function applyTheme() {
    var dark = theme === 'dark' || (theme === 'auto' && mq && mq.matches);
    document.documentElement.dataset.theme = dark ? 'dark' : 'light';
    themeBtn.textContent = dark ? '☀' : '◐';
  }
  themeBtn.addEventListener('click', function () {
    theme = theme === 'auto' ? 'dark' : theme === 'dark' ? 'light' : 'auto';
    localStorage.setItem('zy_theme', theme); applyTheme();
  });
  if (mq && mq.addEventListener) mq.addEventListener('change', applyTheme);
  applyTheme();

  /* ---------- 倒计时 ---------- */
  var dl = new Date('2027-01-08T23:59:00+08:00');
  var cd = document.getElementById('cd');
  function tick() {
    var ms = dl - new Date();
    if (ms <= 0) { cd.textContent = '已截止'; return; }
    var d = Math.floor(ms / 86400000), h = Math.floor(ms % 86400000 / 3600000);
    cd.textContent = '还剩 ' + d + ' 天 ' + h + ' 小时';
  }
  tick(); setInterval(tick, 60000);

  /* ---------- 搜索 ---------- */
  var searchWrap = document.getElementById('searchWrap');
  var qEl = document.getElementById('q');
  var results = document.getElementById('results');
  var INDEX = [];
  function buildIndex() {
    INDEX = [];
    $$('#doc h2, #doc h3, #doc p, #doc li, #doc summary, #doc td, #doc th').forEach(function (el) {
      var text = (el.textContent || '').trim();
      if (text.length < 2) return;
      var sec = el.closest('section');
      var ctx = '';
      if (sec) {
        var h2 = sec.querySelector('h2');
        ctx = h2 ? h2.textContent.trim().split('\n')[0] : '';
        var heads = sec.querySelectorAll('h3');
        for (var i = 0; i < heads.length; i++) {
          var pos = heads[i].compareDocumentPosition(el);
          if (pos & Node.DOCUMENT_POSITION_FOLLOWING) ctx = heads[i].textContent.trim();
          else break;
        }
      }
      INDEX.push({ el: el, text: text, ctx: ctx });
    });
  }
  function escHtml(s) { return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }
  function doSearch() {
    var q = qEl.value.trim();
    results.innerHTML = '';
    if (!q) { results.innerHTML = '<p class="rempty">输入关键词开始搜索</p>'; return; }
    var low = q.toLowerCase(), hits = 0;
    for (var i = 0; i < INDEX.length && hits < 60; i++) {
      var it = INDEX[i], p = it.text.toLowerCase().indexOf(low);
      if (p < 0) continue;
      hits++;
      var b = document.createElement('button');
      b.className = 'ritem';
      var start = Math.max(0, p - 28), end = Math.min(it.text.length, p + q.length + 40);
      var snip = (start > 0 ? '…' : '') + escHtml(it.text.slice(start, p)) + '<mark>' +
        escHtml(it.text.slice(p, p + q.length)) + '</mark>' +
        escHtml(it.text.slice(p + q.length, end)) + (end < it.text.length ? '…' : '');
      b.innerHTML = '<div class="rctx">' + escHtml(it.ctx) + '</div><div>' + snip + '</div>';
      b.dataset.si = String(i);
      results.appendChild(b);
    }
    if (!hits) results.innerHTML = '<p class="rempty">没有找到「' + escHtml(q) + '」</p>';
  }
  results.addEventListener('click', function (e) {
    var b = e.target.closest('.ritem'); if (!b) return;
    var it = INDEX[+b.dataset.si];
    searchWrap.classList.add('hidden');
    showView('text');
    if (it) setTimeout(function () { it.el.scrollIntoView({ block: 'center' }); flash(it.el); }, 30);
  });
  function openSearch() { searchWrap.classList.remove('hidden'); qEl.value = ''; results.innerHTML = '<p class="rempty">输入关键词开始搜索</p>'; qEl.focus(); }
  document.getElementById('btnSearch').addEventListener('click', openSearch);
  document.getElementById('qclose').addEventListener('click', function () { searchWrap.classList.add('hidden'); });
  qEl.addEventListener('input', doSearch);
  document.addEventListener('keydown', function (e) {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); openSearch(); }
    if (e.key === 'Escape' && !searchWrap.classList.contains('hidden')) searchWrap.classList.add('hidden');
  });

  /* ---------- 自测卡片 ---------- */
  var known = {};
  try { known = JSON.parse(localStorage.getItem('zy_known') || '{}') || {}; } catch (err) { known = {}; }
  function saveKnown() { try { localStorage.setItem('zy_known', JSON.stringify(known)); } catch (err) {} }

  var chFilter = document.getElementById('chFilter');
  var starOnly = document.getElementById('starOnly');
  var unseenOnly = document.getElementById('unseenOnly');
  var flashcard = document.getElementById('flashcard');
  var cardCh = document.getElementById('cardCh');
  var cardTerm = document.getElementById('cardTerm');
  var cardDef = document.getElementById('cardDef');
  var cardHint = document.getElementById('cardHint');
  var pool = [], cur = 0, revealed = false;

  function buildPool(keep) {
    var ch = chFilter.value, so = starOnly.checked, uo = unseenOnly.checked;
    pool = [];
    for (var i = 0; i < CARDS.length; i++) {
      var c = CARDS[i];
      if (ch && c.ch !== +ch) continue;
      if (so && !c.star) continue;
      if (uo && known[c.i]) continue;
      pool.push(i);
    }
    if (!keep) cur = 0;
    if (cur >= pool.length) cur = 0;
    paint();
  }

  function paint() {
    var total = CARDS.length, k = 0;
    for (var key in known) if (known[key]) k++;
    document.getElementById('progText').textContent = '已掌握 ' + k + ' / ' + total;
    document.getElementById('progBar').style.width = total ? (k / total * 100) + '%' : '0';
    document.getElementById('poolText').textContent = '本组 ' + pool.length + ' 张';
    if (!pool.length) {
      flashcard.classList.add('empty');
      cardCh.textContent = '';
      cardTerm.textContent = '这一组没有卡片了';
      cardDef.classList.add('hidden');
      cardHint.textContent = '';
      return;
    }
    flashcard.classList.remove('empty');
    var c = CARDS[pool[cur]];
    cardCh.textContent = '第 ' + c.ch + ' 次课' + (c.star ? '　★' : '') + '　·　' + (cur + 1) + ' / ' + pool.length;
    cardTerm.innerHTML = c.term;
    cardDef.innerHTML = c.def;
    cardDef.classList.toggle('hidden', !revealed);
    cardHint.textContent = revealed ? '再点一下收起答案' : '点击卡片显示答案';
  }

  function next(step) {
    if (!pool.length) return;
    cur = (cur + (step || 1) + pool.length) % pool.length;
    revealed = false;
    paint();
  }
  function mark(ok) {
    if (!pool.length) return;
    var idx = pool[cur];
    if (ok) known[idx] = 1; else delete known[idx];
    saveKnown();
    revealed = false;
    if (unseenOnly.checked) buildPool(true); else next(1);
  }

  flashcard.addEventListener('click', function () { if (pool.length) { revealed = !revealed; paint(); } });
  document.getElementById('btnGood').addEventListener('click', function () { mark(true); });
  document.getElementById('btnBad').addEventListener('click', function () { mark(false); });
  document.getElementById('btnPrev').addEventListener('click', function () { next(-1); });
  document.getElementById('btnNext').addEventListener('click', function () { next(1); });
  document.getElementById('btnShuffle').addEventListener('click', function () {
    for (var i = pool.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)); var t = pool[i]; pool[i] = pool[j]; pool[j] = t; }
    cur = 0; revealed = false; paint();
  });
  document.getElementById('btnReset').addEventListener('click', function () {
    if (!window.confirm('确定清空全部自测进度？')) return;
    known = {}; saveKnown(); buildPool(false);
  });
  [chFilter, starOnly, unseenOnly].forEach(function (el) { el.addEventListener('change', function () { buildPool(false); }); });

  document.addEventListener('keydown', function (e) {
    if (curView !== 'cards') return;
    var tag = (e.target.tagName || '').toLowerCase();
    if (tag === 'input' || tag === 'select' || tag === 'textarea') return;
    if (e.key === 'ArrowRight') { e.preventDefault(); next(1); }
    else if (e.key === 'ArrowLeft') { e.preventDefault(); next(-1); }
    else if (e.key === ' ') { e.preventDefault(); revealed = !revealed; paint(); }
  });

  /* ---------- 回到顶部 ---------- */
  var topBtn = document.getElementById('top');
  window.addEventListener('scroll', function () {
    document.body.classList.toggle('top', window.scrollY > 600);
  });
  topBtn.addEventListener('click', function () { window.scrollTo({ top: 0, behavior: 'smooth' }); });

  buildIndex();
  buildPool(false);
  if ('serviceWorker' in navigator && location.protocol.indexOf('http') === 0) {
    navigator.serviceWorker.register('sw.js').catch(function () {});
  }
})();
'''


def make_icons():
    try:
        from PIL import Image, ImageDraw, ImageFont
    except Exception as e:  # noqa
        print('PIL 不可用，跳过图标生成：', e)
        return
    font_path = '/System/Library/Fonts/Hiragino Sans GB.ttc'
    for size in (180, 192, 512):
        img = Image.new('RGB', (size, size), '#8a5a2b')
        d = ImageDraw.Draw(img)
        try:
            f = ImageFont.truetype(font_path, int(size * 0.56))
        except Exception:
            f = ImageFont.load_default()
        ch = '中'
        bb = d.textbbox((0, 0), ch, font=f)
        w, h = bb[2] - bb[0], bb[3] - bb[1]
        d.text(((size - w) / 2 - bb[0], (size - h) / 2 - bb[1]), ch, font=f, fill='#fffdf8')
        img.save(OUT / ('icon-%d.png' % size))
    print('icons ok')


def main():
    lessons = load_lessons()
    docs, toc, cards = build(lessons)
    html_doc = page_html(docs, toc, cards)
    (OUT / 'index.html').write_text(html_doc, encoding='utf-8')

    manifest = {
        'name': '中医学（研）· 期末复习',
        'short_name': '中医学复习',
        'start_url': './index.html',
        'scope': './',
        'display': 'standalone',
        'background_color': '#f7f6f3',
        'theme_color': '#8a5a2b',
        'lang': 'zh-CN',
        'icons': [
            {'src': 'icon-192.png', 'sizes': '192x192', 'type': 'image/png'},
            {'src': 'icon-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'any maskable'},
        ],
    }
    (OUT / 'manifest.webmanifest').write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding='utf-8')

    h = hashlib.sha1(html_doc.encode('utf-8')).hexdigest()[:10]
    sw = SW_TEMPLATE.replace('__CACHE__', 'zymed-' + h)
    (OUT / 'sw.js').write_text(sw, encoding='utf-8')

    make_icons()
    print('lessons:', len(toc), 'sections:', sum(len(t['subs']) for t in toc), 'cards:', len(cards),
          'star:', sum(c['star'] for c in cards), 'html bytes:', len(html_doc.encode('utf-8')))


SW_TEMPLATE = r'''const CACHE = '__CACHE__';
const ASSETS = ['./', './index.html', './manifest.webmanifest', './icon-180.png', './icon-192.png', './icon-512.png'];

self.addEventListener('install', function (e) {
  e.waitUntil(caches.open(CACHE).then(function (c) { return c.addAll(ASSETS); }).then(function () { return self.skipWaiting(); }));
});
self.addEventListener('activate', function (e) {
  e.waitUntil(caches.keys().then(function (ks) {
    return Promise.all(ks.filter(function (k) { return k.indexOf('zymed-') === 0 && k !== CACHE; }).map(function (k) { return caches.delete(k); }));
  }).then(function () { return self.clients.claim(); }));
});
self.addEventListener('fetch', function (e) {
  if (e.request.method !== 'GET') return;
  if (e.request.url.indexOf('/fzbio/') !== -1 || e.request.url.indexOf('/nutrition/') !== -1) return;
  if (e.request.mode === 'navigate') {
    e.respondWith(fetch(e.request).then(function (r) {
      var cp = r.clone();
      caches.open(CACHE).then(function (c) { c.put(e.request, cp); });
      return r;
    }).catch(function () { return caches.match('./index.html'); }));
    return;
  }
  e.respondWith(caches.match(e.request).then(function (r) {
    return r || fetch(e.request).then(function (resp) {
      var cp = resp.clone();
      caches.open(CACHE).then(function (c) { c.put(e.request, cp); });
      return resp;
    });
  }));
});
'''


if __name__ == '__main__':
    main()
