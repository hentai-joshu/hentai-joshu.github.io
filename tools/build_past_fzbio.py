# -*- coding: utf-8 -*-
"""生成 past/fzbio.json（发育生物学 CC98 历年题层）。
运行：python3 -B tools/build_past_fzbio.py
输入：tools/fzbio_papers.json（21 组原卷/附件题录快照，426 条）
      tools/fzbio_past_cards_{a,b,c,d}.py（考点卡片，按考点跨年份合并）
输出：past/fzbio.json
不修改 ui/、content/、build_site.py，不运行 build_site.py。
"""
import importlib.util
import json
import re
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
OUT = REPO / 'past' / 'fzbio.json'

GROUPS = ["本班 陈军/余超", "平行班（黄晓/hx 等）", "求科班（宋海）· 补充"]
G_BEN, G_PAR, G_QK = GROUPS
PRIORITY = {G_BEN: 0, G_PAR: 1, G_QK: 2}

# 每张卷/附件 paper 的条目顺序与 tools/fzbio_papers.json 中 items 一一对应；
# 空字符串表示原帖“忘了/记不清”或非题目元信息，保留纯文本展示。
LINK = {
    'T4317846-2013': [
        'primary-induction', 'cell-diff', 'spermiogenesis', 'germinal-vesicle', 'syncytium',
        'cortical-reaction', 'germ-plasm', 'choice-btb', 'choice-follicle', 'choice-xenopus-dv',
        'choice-organizer', 'choice-fly-sex', 'choice-fsh-lh', 'choice-egg-membrane', 'choice-cleavage',
        'choice-germ-layers', 'spermatogenesis', 'yolk-types', 'sea-urchin-fertilization', 'paracrine-four',
        'judge-determ', 'judge-blastula', 'judge-mosaic', 'fly-ap-seg', 'organizer-mechanism',
        'sex-genes', 'fate-modes',
    ],
    'T4317846-2014': [
        'cortical-granule', 'dorsal-lip', 'determinant', 'fate-map', 'maternal-effect', 'competence',
        'choice-blastula-type', 'choice-germ-layers', 'choice-fly-posterior', 'germ-layers',
        'fertilization-mammal', 'dev-big-questions', 'gastrulation-movements', 'judge-oocyte-growth',
        'calcium-fertilization', 'fly-ap-seg', 'xenopus-dv', 'sex-primary', 'organizer-mechanism',
        'fate-map', 'maternal-effect', 'dorsal-lip', 'choice-fsh-lh', 'choice-zp', 'choice-blastula-type',
        'judge-primary-membrane', 'fly-ap-seg', 'calcium-fertilization',
    ],
    'T4820484': [
        'morphogenesis', 'germinal-vesicle', 'cortical-reaction', 'choice-follicle-occur', 'germ-layers',
        'dev-big-questions', 'organizer-transplant', 'oocyte-meiosis-block', 'nematode-gonad',
        'bicoid-mutant', 'organizer-origin-essay', '',
    ],
    'T6082591': [
        'syncytial-spec', 'maternal-effect', 'primary-sex-def', 'organizer', 'cortical-reaction',
        'spermiogenesis', 'germinal-vesicle', 'syncytium', 'choice-autonomous', 'choice-notch',
        'choice-tgfb', 'choice-bicoid-mutant', 'choice-torso', 'choice-organizer-antag', 'choice-pgc-origin',
        'choice-sry-sox9', 'choice-spermatogenesis-sync', 'choice-insect-oocyte-mrna', 'choice-slow-block',
        'choice-resact', 'choice-embryonic-disc', 'choice-fsh-lh', 'choice-follicle', 'choice-egg-membrane',
        'judge-dax1', 'judge-pgc-fate', 'judge-nematode-distal', 'judge-spec-reversible', 'judge-bmp4-axis',
        'judge-mesoderm-induction', 'judge-hb-gradient', 'judge-genome-loss', 'judge-centriole',
        'judge-fast-block', 'judge-protein-synthesis-ca', 'judge-mbt', 'judge-vegetal-plate', 'judge-hensen',
        'judge-oocyte-localization', 'organizer-transplant', 'lineage-tracing', 'nematode-gonad',
        'bicoid-mutant', 'sea-urchin-fertilization', 'oocyte-meiosis-block',
    ],
    'T4901507': [
        'primary-induction', 'germ-plasm', 'germinal-vesicle', 'gastrulation', 'autonomous-spec',
        'cortical-reaction', 'choice-spermatogenesis', 'choice-sperm-egg', 'choice-sex-mech',
        'choice-fly-anterior', 'choice-fly-dorsal', 'choice-organizer', 'choice-blastula-type',
        'spermatogenesis', 'maternal-effect', 'germ-layers', 'paracrine-four', 'judge-recognition',
        'judge-polyspermy', 'judge-blastula', 'judge-determinant', 'fly-axis-all', 'sex-primary',
        'organizer-mechanism', 'oocyte-meiosis-block', 'reprogramming',
    ],
    'T5027103': [
        'commitment', 'inert-genome', 'gastrulation', 'spermatogenesis', 'cortical-reaction',
        'grey-crescent', 'secondary-sex-def', 'germ-plasm', 'choice-yolk', 'choice-blastula-type',
        'sea-urchin-fertilization', 'organizer-mechanism', 'seminiferous-tubule', 'oocyte-meiosis-block',
        'determination-irrev', 'nematode-gonad', 'organizer-mechanism', 'sea-urchin-fertilization',
        'lineage-tracing', 'gene-function-study', 'calcium-fertilization',
    ],
    'T5027395': [
        'commitment', 'inert-genome', 'grey-crescent', 'germ-plasm', 'spermiogenesis', 'gastrulation',
        'cortical-reaction', 'secondary-sex-def', 'choice-paracrine-four', 'choice-maternal',
        'choice-germ-layers', 'choice-organizer-gene', 'choice-yolk', 'organizer-mechanism',
        'sea-urchin-fertilization', 'maternal-effect', 'lineage-tracing', 'determination-irrev',
        'polyspermy-block', 'seminiferous-tubule', 'oocyte-meiosis-block', 'organizer-mechanism',
        'nematode-gonad', 'gene-function-study', 'calcium-fertilization',
    ],
    'T5235729': [
        'metamorphosis', 'placode', 'morphogen', 'autonomous-spec', 'gastrulation', 'primitive-streak',
        'polar-body', 'capacitation', 'organoid', 'choice-cap-cell', 'choice-germ-layers',
        'choice-paracrine-four', 'choice-sertoli', 'choice-acrosome-origin', 'choice-regeneration',
        'choice-neural-crest', 'pgc-germplasm', 'calcium-fertilization', 'gene-function-study',
        'fly-ap-seg', 'mhp-dlhp', 'skin', 'sex-primary', 'wnt-pathway',
    ],
    'T5506623': [
        'primary-sex-def', 'commitment', 'maternal-effect', 'spermatogonium', 'grey-crescent',
        'amniote-egg', 'lateral-plate', 'neural-crest', 'imaginal-disc', 'hox', 'choice-blastula-type',
        'choice-xenopus-movement', 'choice-bird-gastrulation', 'choice-paracrine', 'choice-egg-membrane',
        'choice-mitochondria', 'choice-acrosome-origin', 'choice-liver-regen', 'choice-rtk-ligand',
        'judge-ascidian', 'mammalian-cleavage', 'neural-crest-fourth', 'fly-ap-seg', 'polyspermy-block',
        'affinity-migration', 'gcr-exp', 'oocyte-meiosis-block', 'organizer-transplant',
    ],
    'T5506629': [
        'hox', 'morphogen', 'imaginal-disc', 'commitment', 'acrosome-reaction', 'amniote-egg',
        'grey-crescent', 'primary-sex-def', 'lateral-plate', 'choice-liver-regen', 'choice-twins',
        'choice-gastrulation-start', 'judge-fly-xo', 'choice-somite-mesoderm', 'choice-oocyte-polarity',
        'choice-sertoli', 'choice-tsd', 'choice-insect-hormone', 'gcr-exp', 'affinity-migration',
        'mammalian-cleavage', 'neural-crest-fourth', 'polyspermy-block', 'nanos', 'organizer-transplant',
        'oocyte-meiosis-block',
    ],
    'T5801204': [
        'epigenesis', 'compensatory', 'double-negative', 'nmp', 'pattern-formation', 'cortical-reaction',
        'yolk-syncytium', 'cell-specification', 'choice-grey-crescent', 'choice-oocyte-polarity',
        'choice-pgc-xenopus', 'wnt-pathway', 'organizer-mechanism', 'gastrulation-movements',
        'mesoderm-five', 'neural-crest-trunk', 'sex-primary', 'fly-dv', 'neural-induction-essay',
    ],
    'T6082513': [
        'imprinted-gene', 'mosaic', 'extraembryonic', 'placode', 'morphogen', 'pgc', 'acrosome-reaction',
        'embryonic-induction', 'primitive-streak', 'metamorphosis', 'choice-cap-cell', 'choice-compaction',
        'choice-egg-membrane', 'choice-resact', 'choice-acrosome-reaction', 'choice-neural-crest',
        'choice-lens', 'choice-endochondral', 'choice-amphibian-metamorphosis', 'choice-satellite',
        'choice-rtk-ligand', 'choice-acrosome-reaction', 'choice-sry-sox9', 'choice-tubule-cells',
        'choice-fly-anterior', 'choice-left-right', 'choice-ntd', 'choice-salamander',
        'choice-hematopoiesis', 'judge-commit', 'judge-cortical', 'judge-discoidal', 'judge-fly-y',
        'judge-regen-diff', 'judge-lung', 'crispr-activate', 'zp2-zp3', 'icm-formation', 'fly-ap-seg',
        'bone-lineage', 'sea-urchin-gastrulation', 'oocyte-meiosis-block', 'zjucls-essay',
    ],
    'T6395712': [
        'satellite-cell', 'apoptosis', 'germinal-crescent', 'emt', 'acrosome-reaction', 'organoid',
        'grey-crescent', 'embryonic-inducer', 'autonomous-spec', 'choice-liver-regen', 'choice-rtk-ligand',
        'choice-bicoid', 'choice-zebrafish-cleavage', 'choice-tsd', 'judge-folate', 'judge-hox',
        'judge-wnt4', 'judge-fertilization-life', 'judge-ureter', 'judge-eye', 'liver-tracing',
        'neural-crest-trunk', 'sperm-oocyte-meiosis-diff', 'organizer-mechanism', 'imprinted-features',
        'wnt-pathway',
    ],
    'T6097321': [
        'epigenesis', 'compensatory', 'double-negative', 'nmp', 'pattern-formation', 'cortical-reaction',
        'yolk-syncytium', 'cell-specification', 'hox', 'morphogen', 'imaginal-disc', 'commitment',
        'acrosome-reaction', 'amniote-egg', 'grey-crescent', 'primary-sex-def', 'lateral-plate',
    ],
    'T5641808-2019': [
        'evolution-preconditions', 'oogenesis', 'cell-signaling-forms', 'fly-early-divisions',
        'plant-female-unit', 'zebrafish-endoderm-cas', 'heart-tracing', 'bone-lineage',
    ],
    'T5641808-2020': [
        'evolution-preconditions', 'fly-segmentation-mutants', 'plant-embryo-sac', 'spermiogenesis',
        'enhancer-trap', 'zebrafish-endoderm-cas', 'limb-fgf-shh', 'morphogen-essay',
    ],
    'T5641808-2022': [
        'bird-expression-experiment', 'fly-seg-and-asymmetry', 'cre-loxp', 'spermiogenesis',
        'gametogenesis-diff', 'gastrulation-movements', 'limb-fgf-shh', 'rtk-tgfb-compare',
    ],
    'T5641808-2023': [
        'promoter-tf', 'cortical-acrosome-compare', 'germ-layers', 'plant-gametophyte', 'cgas-sting',
        'fly-segmentation-mutants', 'cleavage-compare', 'bird-expression-experiment',
    ],
    'T5924895': [
        'crispr-activate', 'maternal-age-meiosis', 'self-assembly-experiment', 'fly-segmentation-mutants',
        'root-phenotyping', 'paralog-ortholog', 'bone-lineage', 'morphogen-essay',
    ],
    'T6223770': [
        'crispr-conditional', 'early-fate-decisions', 'head-detach-experiment', 'pollen-wall',
        'mechanical-force-gastrulation', 'germ-layers', 'morphogen-essay',
    ],
    'T6553967': [
        'choice-morphogenesis-process', 'choice-radial-glia', 'choice-limb-factors',
        'choice-muscle-multinucleate', 'fly-dv', 'morphogenesis-cell-activities',
        'evolution-expression-changes', 'morphogen-essay', 'bird-expression-experiment', 'germ-layers',
        'cgas-sting', 'organizer-ectoderm',
    ],
}

# 原卷展示顺序：本班 4 期 → 平行班（含官方 A 卷、名解附件）→ 求科班 7 期
PAPER_ORDER = [
    'T5506629', 'T5801204', 'T6082513', 'T6395712',
    'T4317846-2013', 'T4317846-2014', 'T4820484', 'T6082591', 'T4901507',
    'T5027103', 'T5027395', 'T5235729', 'T5506623', 'T6097321',
    'T5641808-2019', 'T5641808-2020', 'T5641808-2022', 'T5641808-2023',
    'T5924895', 'T6223770', 'T6553967',
]

TERM_SHORT = {
    '2013–2014 秋冬': '13-14', '2014–2015 秋冬': '14-15', '2018–2019 秋冬': '18-19',
    '2019–2020 秋冬': '19-20', '2020–2021 秋冬': '20-21', '2021–2022 秋冬': '21-22',
    '2022–2023 秋冬': '22-23', '2023–2024 秋冬': '23-24', '2024–2025 秋冬': '24-25',
    '2025–2026 秋冬': '25-26',
    '2018–2019 春夏': '19夏', '2019–2020 春夏': '20夏', '2021–2022 春夏': '22夏',
    '2022–2023 春夏': '23夏', '2023–2024 春夏': '24夏', '2024–2025 春夏': '25夏',
    '2025–2026 春夏': '26夏',
}
TERM_ORDER = {t: i for i, t in enumerate([
    '2013–2014 秋冬', '2014–2015 秋冬', '2018–2019 秋冬', '2019–2020 秋冬', '2020–2021 秋冬',
    '2021–2022 秋冬', '2022–2023 秋冬', '2023–2024 秋冬', '2024–2025 秋冬', '2025–2026 秋冬',
    '2018–2019 春夏', '2019–2020 春夏', '2021–2022 春夏', '2022–2023 春夏',
    '2023–2024 春夏', '2024–2025 春夏', '2025–2026 春夏',
])}

EXAM_INFO = [
    {"label": "本班题型结构（2024–2025 秋）",
     "text": "名解 10×2＋中文选择 10×1＋英文选择 10×1＋判断 10×1＋问答 6×5＋论述 2 题共 20 分。2022–2023 与 2021–2022 骨架基本一致。",
     "url": "https://www.cc98.org/topic/6082513", "source": "原帖 6082513"},
    {"label": "题型演变（2022–2026 秋冬，陈军/余超）",
     "text": "2022-23、2023-24、2024-25 均为“名解＋中/英文选择＋判断＋简答＋2 道论述”的五类骨架；2025-26 回忆仍按名解/选择/判断/简答/大题列出，但未记题量与分值。名解与简答/论述反复从同一词库和作业题抽取。",
     "url": "https://www.cc98.org/topic/6395712", "source": "原帖 6395712；5506623；5801204；6082513"},
    {"label": "考频统计重点（陈军/余超，两年卷＋一张 18 年卷）",
     "text": "第 6、7 章动物生殖约 28.6%~32% 最高（两年平均约 34%）；第 18 章以后与第 10/11 章次之（约 15%~17%）；第 9 章果蝇约 9%；信号通路具体流程机制几乎没考；18–22 章分少又难记但考的都是简单的。帖主结论仅作时间分配参考。",
     "url": "https://www.cc98.org/topic/6395381", "source": "原帖 6395381"},
    {"label": "平行班与“两班同卷”说法的性质",
     "text": "平行班资料含 2013-2015、2018-2023 黄晓/hx 等班回忆、2018-19 官方 A 卷（6082591 附件，文件名年份与帖标题不符）及 6097321 名解整理红字考点。5235729 3楼（2021-22）称“两个班级考试内容是一样的”，5795954 4楼（2023-24）答“应该是一样的 跟黄晓”——均为学生口径、非官方；本班复习仍以陈军/余超班为主。",
     "url": "https://www.cc98.org/topic/5235729", "source": "原帖 5235729 3楼；5795954 4楼"},
    {"label": "求科班（宋海）差异说明（仅作补充）",
     "text": "求科班为春夏学期，2019–2025 夏基本为 8 道简答（2025 夏因端午少一节课仅 7 题），2026 夏改为 10 选择×2＋8 大题×10；内容偏植物生殖、遗传学工具、信号通路交叉、发育力学与实验设计。5924895 11楼称与陈军课授课形式和考核方式差很多、基本无互相参考意义；本库中求科卡片仅作补充，权重最低。",
     "url": "https://www.cc98.org/topic/5641808", "source": "原帖 5641808；5924895；6223770；6553967"},
    {"label": "2018–2019 秋冬官方 A 卷",
     "text": "6082591 的 docx 附件实为 2018-2019 秋冬《发育生物学》官方期末 A 卷（空白无答案）：名解 8×3＝24、选择 16×1＝16、是非 15×1＝15、问答 6 题 45 分。与 4820484 回忆帖同考期，卡片考期计数合并为 1 次；官方卷多出的题也计入 2018-2019 秋冬。",
     "url": "https://www.cc98.org/topic/6082591", "source": "6082591 附件官方 A 卷"},
]

NOTE = ("收录 2013–2026 年 CC98 发育生物学历年回忆卷、2018-2019 秋冬官方 A 卷及 6097321 名解整理红字考点，按考点跨年份合并去重；"
        "优先级：本班 陈军/余超（秋冬）＞ 平行班（黄晓/hx 等）＞ 求科班 宋海（春夏，仅作补充）。"
        "“考过 N 次”按不同考期去重（同年多帖只计 1 次，求科班卡片最多记 1），不代表押题概率。")


def load_cards():
    cards = []
    for mod in ['fzbio_past_cards_a', 'fzbio_past_cards_b', 'fzbio_past_cards_c', 'fzbio_past_cards_d']:
        spec = importlib.util.spec_from_file_location(mod, HERE / f'{mod}.py')
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        attr = 'CARDS_' + mod[-1].upper()
        cards.extend(getattr(m, attr))
    seen = set()
    for c in cards:
        assert c['k'] not in seen, f"重复卡片 key: {c['k']}"
        seen.add(c['k'])
        assert isinstance(c['ch'], int) and 1 <= c['ch'] <= 14
        if 'choices' in c:
            assert len(c['choices']) == 3 and len(set(c['choices'])) == 3, c['k']
    return cards


def main():
    cards_raw = load_cards()
    by_key = {c['k']: c for c in cards_raw}
    papers_raw = json.load(open(HERE / 'fzbio_papers.json'))
    pmeta = {p['id']: p for p in papers_raw}
    # 任务口径：2022-23 属于本班 4 个考期之一；5506623 与 5506629 同考期互证，按本班考期计。
    pmeta['T5506623']['group'] = G_BEN
    pmeta['T5506623']['note'] = '与5506629同考期互证（两帖名解略有差异）；按任务口径归入本班2022-23考期，计数只算1个考期。'

    # 校验 LINK 与原卷条目对齐
    assert set(LINK) == set(pmeta), (set(LINK) ^ set(pmeta))
    for pid, keys in LINK.items():
        n = len(pmeta[pid]['items'])
        assert len(keys) == n, f"{pid}: LINK {len(keys)} != items {n}"
        for k in keys:
            if k:
                assert k in by_key, f"{pid}: 未知卡片 key {k}"
    linked_keys = {k for keys in LINK.values() for k in keys if k}
    unlinked_cards = [c['k'] for c in cards_raw if c['k'] not in linked_keys]
    assert not unlinked_cards, f"未被任何原题引用的卡片: {unlinked_cards}"

    # 每张卡出现的 paper 与考期（T6097321 为附件整理，不计入年份考期）
    card_papers = defaultdict(list)
    term_occ = defaultdict(lambda: defaultdict(set))  # key -> term -> set(group)
    for pid, keys in LINK.items():
        p = pmeta[pid]
        for k in keys:
            if not k:
                continue
            if pid not in card_papers[k]:
                card_papers[k].append(pid)
            if pid != 'T6097321':
                term_occ[k][p['term']].add(p['group'])

    def term_group(groups):
        return sorted(groups, key=lambda g: PRIORITY[g])[0]

    final_cards = []
    for c in cards_raw:
        k = c['k']
        occ = term_occ[k]
        terms_sorted = sorted(occ, key=lambda t: TERM_ORDER[t])
        ben_terms = [t for t in terms_sorted if term_group(occ[t]) == G_BEN]
        par_terms = [t for t in terms_sorted if term_group(occ[t]) == G_PAR]
        qk_terms = [t for t in terms_sorted if term_group(occ[t]) == G_QK]
        if ben_terms:
            group = G_BEN
        elif par_terms:
            group = G_PAR
        else:
            group = G_QK
        n_ben, n_par, n_qk = len(ben_terms), len(par_terms), len(qk_terms)
        weight = round(100 * n_ben + 55 * n_par + 1 * n_qk, 1)
        if group == G_QK:
            # 求科班只作补充：times 最多 1，只展示最近一次考期，避免挤占高频必练
            times = 1 if qk_terms else 0
            shown_terms = [qk_terms[-1]] if qk_terms else []
            extra_qk = qk_terms[:-1]
        else:
            times = n_ben + n_par + n_qk
            shown_terms = terms_sorted
            extra_qk = []
        hits = shown_terms
        terms = [TERM_SHORT[t] for t in shown_terms]
        note = c.get('note', '')
        if extra_qk:
            extra = '、'.join(TERM_SHORT[t] for t in extra_qk)
            note = (note + '；' if note else '') + f'求科班另于 {extra} 考过，按规则 times 记 1'
        NOTES_COVERED = {'cell-signaling-forms', 'fly-early-divisions', 'fly-segmentation-mutants',
                         'fly-seg-and-asymmetry', 'cleavage-compare', 'gametogenesis-diff', 'limb-fgf-shh',
                         'rtk-tgfb-compare', 'morphogen-essay', 'zebrafish-endoderm-cas',
                         'crispr-conditional', 'gene-function-study', 'lineage-tracing', 'promoter-tf',
                         'morphogenesis-cell-activities', 'germ-layers', 'organizer-ectoderm',
                         'early-fate-decisions', 'heart-tracing', 'liver-tracing', 'cortical-acrosome-compare'}
        verify = bool(c.get('verify', False))
        if group == G_QK and not verify and k not in NOTES_COVERED:
            verify = True
            note = (note + '；' if note else '') + '求科班题，课程复习笔记未覆盖，答案据发育生物学通用教材与经典实验整理，待核对'
        src = c.get('src')
        if not src:
            if group == G_QK and k not in NOTES_COVERED:
                src = '据发育生物学通用教材与经典实验整理（原帖未给答案）'
            else:
                src = '据课程复习笔记整理（原帖未给答案）'
        row = {
            'k': k, 'ch': c['ch'], 'ref': c['ref'], 'kind': c['kind'], 'group': group,
            'q': c['q'], 'a': c['a'], 'times': times, 'weight': weight,
            'terms': terms, 'hits': hits, 'answerSource': src,
            'papers': card_papers[k], 'note': note, 'verify': verify,
        }
        if 'choices' in c:
            row['choices'] = list(c['choices'])
            # 选项会在前端打乱：去掉“答案：A（原题 C）”这类原卷字母，改写成正确选项原文
            stem = re.sub(r'^\s*答案\s*[：:]\s*A\s*(?:（原题[^）]*）)?\s*[。.、：:\s]*', '', row['a'])
            stem = stem.replace('，C、D 为干扰项', '')
            row['a'] = '正确答案：' + c['choices'][0] + '。' + stem.lstrip()
            row['q'] = re.sub(r'（英文原题选项：[^）]*）', '', row['q'])
        final_cards.append(row)

    # 排序：weight 降序 → times 降序 → ch 升序 → 原定义顺序
    final_cards.sort(key=lambda r: (-r['weight'], -r['times'], r['ch']))
    key_to_id = {}
    for i, r in enumerate(final_cards, 1):
        cid = f'p{i}'
        key_to_id[r['k']] = cid
        r['id'] = cid
        del r['k']

    papers = []
    for pid in PAPER_ORDER:
        p = pmeta[pid]
        items = []
        for it, key in zip(p['items'], LINK[pid]):
            items.append({'t': it['t'], 'card': key_to_id[key] if key else ''})
        papers.append({
            'id': p['id'], 'tid': p['tid'], 'title': p['title'], 'term': p['term'],
            'group': p['group'], 'url': p['url'], 'note': p['note'], 'items': items,
        })

    # 字段顺序整理
    card_fields = ['id', 'ch', 'ref', 'kind', 'group', 'q', 'a', 'choices', 'times', 'weight',
                   'terms', 'hits', 'answerSource', 'papers', 'note', 'verify']
    cards_out = []
    for r in final_cards:
        row = {f: r[f] for f in card_fields if f in r}
        cards_out.append(row)

    out = {
        'note': NOTE,
        'groups': GROUPS,
        'examInfo': EXAM_INFO,
        'papers': papers,
        'cards': cards_out,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
        f.write('\n')
    print(f'已写入 {OUT}：{len(cards_out)} 张卡，{len(papers)} 组原卷/附件，'
          f'{sum(len(p["items"]) for p in papers)} 条原题')
    validate(out)


def validate(out):
    content = json.load(open(REPO / 'content' / 'fzbio.json'))
    chap = {ch['n']: ch for ch in content['chapters']}
    assert out['groups'] == GROUPS
    assert len(set(out['groups'])) == 3
    paper_ids = [p['id'] for p in out['papers']]
    assert len(set(paper_ids)) == len(paper_ids), 'paper id 重复'
    paper_by_id = {p['id']: p for p in out['papers']}
    card_ids = [c['id'] for c in out['cards']]
    assert len(set(card_ids)) == len(card_ids), 'card id 重复'
    for cid in card_ids:
        assert re.fullmatch(r'p\d+', cid), cid
    assert sorted(int(x[1:]) for x in card_ids) == list(range(1, len(card_ids) + 1)), '卡片编号不连续'
    card_set = set(card_ids)
    for p in out['papers']:
        assert p['title'] and p['term'] and p['url'].startswith('https://www.cc98.org/'), p['id']
        assert p['group'] in GROUPS
        for it in p['items']:
            assert isinstance(it['t'], str) and it['t'].strip(), p['id']
            assert it['card'] == '' or it['card'] in card_set, (p['id'], it)
    for c in out['cards']:
        assert isinstance(c['ch'], int) and c['ch'] in chap, c['id']
        refs = {n['id'] for n in chap[c['ch']]['notes']}
        assert c['ref'] and c['ref'] in refs, (c['id'], c['ch'], c['ref'])
        assert c['q'].strip() and c['a'].strip()
        assert c['kind'] in ('名解', '简答', '论述', '选择', '判断', '考点'), c['kind']
        assert c['group'] in GROUPS
        assert c['papers'] and all(pid in paper_by_id for pid in c['papers']), c['id']
        assert isinstance(c['times'], int) and c['times'] >= 0
        assert isinstance(c['weight'], (int, float))
        assert c['answerSource'].strip()
        assert len(c['hits']) == len(c['terms'])
        if c['group'] == G_QK:
            assert c['times'] <= 1, c['id']
        if 'choices' in c:
            chs = c['choices']
            assert len(chs) == 3 and len(set(chs)) == 3 and all(isinstance(x, str) and x.strip() for x in chs), c['id']
    # 打印统计
    print('\n=== 自检通过 ===')
    print('总卡片数:', len(out['cards']))
    by_g = defaultdict(int)
    for c in out['cards']:
        by_g[c['group']] += 1
    for g in GROUPS:
        print(f'  {g}: {by_g[g]}')
    hot = [c for c in out['cards'] if c['times'] >= 2 and c['group'] in (G_BEN, G_PAR)]
    print('times>=2 的本班+平行班卡片数:', len(hot))
    print('求科班卡片数:', by_g[G_QK], '（其中 times>1 的:',
          sum(1 for c in out['cards'] if c['group'] == G_QK and c['times'] > 1), '）')
    print('\n各 paper 可练/总条数:')
    for p in out['papers']:
        n = len(p['items'])
        k = sum(1 for it in p['items'] if it['card'])
        print(f"  {p['id']:16s} {p['group'][:8]:10s} {p['term']:22s} {k:2d}/{n:2d}")
    unmapped = []
    for p in out['papers']:
        for i, it in enumerate(p['items']):
            if not it['card'] and not re.search(r'忘了|记不清|不记得', it['t']):
                unmapped.append((p['id'], i, it['t'][:60]))
    print('\n未映射非“忘了”原题清单:', len(unmapped))
    for x in unmapped:
        print('  ', x)
    # 原卷覆盖汇总
    print('\n覆盖原卷/附件组数:', len(out['papers']),
          '| 不同考期数:', len({p['term'] for p in out['papers'] if p['id'] != 'T6097321'}))


if __name__ == '__main__':
    main()
