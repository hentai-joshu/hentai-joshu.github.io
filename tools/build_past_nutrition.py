# -*- coding: utf-8 -*-
"""生成 past/nutrition.json（临床营养学 CC98 历年题层）。
卡片来自 A/B/C 三组＋本文件补充卡；原题条目直接解析自课程工作区的 CC98-历年题.md。
运行：python3 -B tools/build_past_nutrition.py
"""
import importlib.util
import json
from pathlib import Path

from parse_cc98_md import parse_all

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
OUT = REPO / 'past' / 'nutrition.json'


def load_cards():
    allc = []
    for mod, attr in [
        ('nutrition_past_cards_a', 'CARDS_A'),
        ('nutrition_past_cards_b', 'CARDS_B'),
        ('nutrition_past_cards_c', 'CARDS_C'),
    ]:
        spec = importlib.util.spec_from_file_location(mod, HERE / f'{mod}.py')
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        allc.extend(getattr(m, attr))

    allc.extend([
        dict(
            k='pew', ch=5, kind='名词解释',
            q='名词解释：PEW（蛋白质能量消耗，Protein-Energy Wasting）及其诊断标准',
            a=('【定义】蛋白质能量消耗（Protein-Energy Wasting, PEW）由 2008 年国际肾脏病与代谢学会提出，指慢性肾脏病（CKD）患者体内蛋白质和能量储备过度消耗、不能满足代谢需要的状态；CKD 2 期即可出现（透析患者 18%–48%，终末期高达 75%）。\n'
               '【诊断标准】4 大类中满足至少 3 项（每项至少满足 1 条）：\n'
               '1. 生化指标：血清白蛋白 <38 g/L、前白蛋白 <300 mg/L、总胆固醇 <2.59 mmol/L；\n'
               '2. 肌肉量减少：肌肉量 3 个月内下降 >5% 或半年内 >10%，或上臂肌围较参照人群中位数下降 >10%；\n'
               '3. 体重/体脂异常：BMI <22 kg/m²（<65 岁）或 <23 kg/m²（≥65 岁）；非预期体重下降 3 个月内 >5% 或半年内 >10%；体脂 <10%；\n'
               '4. 饮食摄入不足：蛋白质摄入 DPI <0.8 g/(kg·d) 持续至少 2 个月，或能量摄入 DEI <25（课件原文单位写 kJ/kg·d，临床按能量通常为 kcal 量级，作答按课件数值记）持续至少 2 个月。'),
            ref='ch5-10',
        ),
        dict(
            k='zhifanggan-td', ch=1, kind='论述/简答',
            q='脂肪肝的特点和发病机制是什么？',
            a=('【特点】1. 肝内总脂量占肝重 10% 以上，严重时可达 40%–50%；2. 主要成分为三酰甘油、脂肪酸和磷脂，胆固醇及胆固醇酯轻度增多。\n'
               '【非酒精性脂肪肝机制】多重打击学说：第一次打击是肥胖、糖尿病等导致的胰岛素抵抗，引起肝内脂质过量沉积；第二次打击是过量沉积脂质的肝细胞发生氧化应激和脂质过氧化，导致线粒体功能损伤、肝细胞炎症。\n'
               '【酒精性脂肪肝机制】1. 乙醇中间代谢产物乙醛与蛋白结合形成复合物，对肝细胞有直接损伤；2. 乙醇代谢中间过程耗氧，导致肝小叶中央区缺氧；3. 长期饮酒引起肝内血管收缩、血流氧供减少。\n'
               '（附：国内常见病因——肥胖、糖尿病、高脂血症、病毒性肝炎。）'),
            ref='ch1-4',
        ),
        dict(
            k='zhifanggan-yl', ch=1, kind='简答',
            q='脂肪肝营养治疗的指导思想和治疗目的是什么？',
            a=('【指导思想】找出病因、治疗原发病；合理应用抗脂肪肝药物；积极调整饮食结构（提倡低脂肪、低糖、高蛋白、高维生素饮食）；干预生活方式（增加运动、控制体重）后多可恢复，必要时配合护肝药物，注意补硒以恢复肝谷胱甘肽过氧化物酶水平。\n'
               '【治疗目的】1. 给予足量的能量和必需营养素（不能不吃、不能极端饥饿）；2. 防止和避免加重肝性脑病；3. 防止肝功能进一步恶化。'),
            ref='ch1-4',
        ),
        dict(
            k='feipang-fa', ch=5, kind='案例/论述',
            q='一个肥胖（合并睡眠呼吸暂停 / 高血压）的患者，如何制定饮食与体重干预方案？（限糖限盐、减重方向）',
            a=('核心方向：需要减轻体重（减重 5%–10% 即可明显改善代谢与睡眠呼吸暂停），同时限总能量、限盐、控添加糖。\n'
               '1. 控制总能量：按理想体重（或目标体重）和活动量计算能量需要，在目标能量基础上每日减少约 500–750 kcal 制造能量负平衡（常用 1200–1500 kcal/d 起步个体化），不要极端断食。\n'
               '2. 三大营养素比例：蛋白质适当提高到总能量的 15%–20%（约 1.2 g/kg，保肌减脂），碳水 45%–55%（选低 GI 全谷物杂豆，严格限制含糖饮料、甜点和精制糖），脂肪 20%–30%（少用饱和脂肪，选用植物油、鱼类）。\n'
               '3. 限盐与限酒：食盐 <5 g/d（合并高血压更严格，警惕隐形盐），戒烟限酒（酒精能量高且促进内脏脂肪堆积）。\n'
               '4. 增加膳食纤维与蔬果，规律三餐、晚餐不过饱、细嚼慢咽；合并睡眠呼吸暂停者晚餐尤其忌过饱与饮酒。\n'
               '5. 配合每周 ≥150 分钟中等强度有氧运动＋抗阻训练（减少肌肉流失），定期监测体重、腰围、血压、血脂、血糖。'),
            ref='ch5-7',
        ),
        dict(
            k='manbing-wuda', ch=4, kind='简答/论述',
            q='简述重大慢性疾病与膳食的关系（并列举常见主要致死慢性疾病与营养防治策略）。',
            a=('【关系】长期不合理的膳食模式（高能量、高盐、高脂、低膳食纤维、蔬果不足）是多种慢性非传染性疾病的重要危险因素：高能量摄入与超重/肥胖、2 型糖尿病、高血压、非酒精性脂肪肝、高脂血症、高尿酸血症（痛风）、多囊卵巢综合征、睡眠呼吸暂停综合征等密切相关；高盐与高血压、胃癌相关；反式脂肪酸/饱和脂肪过量与动脉粥样硬化性心血管病相关。\n'
               '【常见主要慢性致死疾病】心脑血管疾病（脑卒中、冠心病）、恶性肿瘤、慢性呼吸系统疾病、糖尿病等慢性病长期居我国居民死因前列（具体年份排序略有变动，作答时写出 4–5 类并附营养防治即可）。\n'
               '【营养防治策略】遵循平衡膳食与东方健康膳食（江南膳食）原则：1. 食物多样、谷类为主、粗细搭配（增加全谷物杂豆）；2. 多吃蔬果、奶类、大豆；3. 适量鱼禽蛋瘦肉，少吃肥肉、加工肉制品；4. 少盐（<5 g/d）少油（25–30 g/d）控糖限酒；5. 吃动平衡、健康体重（BMI 18.5–23.9，男腰围 <90 cm、女 <85 cm）。'),
            ref='ch4-5',
        ),
    ])
    for c in allc:
        c['ch'] = int(c['ref'][2:].split('-')[0])
    byk = {c['k']: c for c in allc}
    assert len(byk) == len(allc), '卡片 key 有重复'
    # 兼容 PEW 卡键名
    if 'pew' not in byk:
        for k, c in byk.items():
            if 'PEW' in c['q'] or '蛋白质能量消耗' in c['q']:
                byk['pew'] = c
                break
        else:
            raise RuntimeError('找不到 PEW 卡片')
    return allc, byk


LINK = {
    'A1': {
        0: 'nrs-fangfa', 1: 'dris-ear-rni-ul', 2: 'bcaa-hdbingdu', 3: 'feipang-fa',
        4: 'nrs-xuezheng', 5: 'en-formula-zhuan', 6: 'gu-ku-zhi', 7: 'gaozhixue-yl',
        8: 'jiyaogong-zhu', 9: 'juyou-pin', 10: 'en-pn-bu-liang', 11: 'pn-bu-fa-zheng',
        12: 'tongfeng', 13: 'wujieti', 14: 'jiangnan', 15: 'picc', 16: 'bixu-aa',
        17: 'pew', 18: 'ga-dun', 19: 'tangniaobing-anli', 20: 'zhongliu-weishou-shu-anli',
    },
    'A2': {
        0: None, 1: 'zaisi-yang', 2: 'ga-dun', 3: 'pn-mingjie', 4: 'dash',
        5: 'zhuyuan-wenti', 6: 'shiliao-tiaocha', 7: None, 8: None, 9: 'tangniaobing-mnt',
        10: 'ru-tang-bu-nai', 11: 'en-youdian', 12: 'shiliang-gongneng', 13: 'zhongliu-guanxi',
        14: 'shen-zonghe-danbai', 15: 'pem', 16: 'qianzhi-yingyang', 17: 'zhichi-mudi',
    },
    'A3': {
        0: 'pem', 1: 'tangniaobing-mnt', 2: 'shen-zonghe', 3: 'en-mingjie', 4: 'shenjiehe',
        5: 'dizhi-chongk', 6: 'shen-danwei', 7: 'yaowei-shengyu', 8: 'qianzhi-yingyang',
        9: 'zhifang-ai', 10: 'zhichi-mudi', 11: 'tangniaobing-mnt', 12: 'shen-gongneng',
        13: 'zhongliu-jieju', 14: 'dasha-danwei', 15: 'sga-tige', 16: 'jishuai', 17: 'jidian',
        18: 'shu-need', 19: 'danbai-xh', 20: 'pn-mingjie', 21: 'yingyang-fengxian',
        22: 'zaisi-yang', 23: 'dris-ear-rni-ul', 24: 'gongneng-zhidan', 25: 'dizhi-chongk',
        26: 'feipang-fa', 27: 'keluoen-anli',
    },
    'A4': {
        0: 'pem', 1: 'yingyang-zhichi-mj', 2: 'feiyaowu-zhiliao', 3: 'zhongdishan',
        4: 'tangniaobing-wm', 5: 'nrs-xuezheng', 6: 'changwai-fenlei', 7: 'zhongliu-jieju',
        8: 'shen-gong-linzheng', 9: 'tangniaobing-zhenduan', 10: 'bmi-fenlei',
        11: 'xiaohua-fenlei', 12: 'gaozhixue-yl', 13: 'shenyan-mudi', 14: 'hualiao-duxing',
        15: 'xiaohuaxing-kuiyang', 16: 'gaoxueya-woguo',
    },
    'A5': {
        0: 'shen-gong-rensu', 1: 'yingyang', 2: 'en-mingjie', 3: 'hongliang-wei', 4: 'e-bing-zhi',
        5: 'heli-yingyang', 6: 'na-daixie', 7: 'bixu-zfshuan', 8: 'guanxin-shenghuo',
        9: 'peng-yong', 10: 'jiechang-ai', 11: 'ru-tang-bu-nai', 12: 'shen-zonghe-yan',
        13: 'zhifanggan-td', 14: 'zhongliu-chujian',
    },
    'A6': {
        0: 'shen-gong-rensu', 1: 'en-mingjie', 2: 'e-bing-zhi', 3: 'yingyang', 4: 'hongliang-wei',
        5: 'heli-yingyang', 6: 'na-daixie', 7: 'guanxin-shenghuo', 8: 'bixu-zfshuan',
    },
    'A7': {
        0: 'yingyang-pingjia', 1: 'dan-gu-zhi-csi', 2: 'weijingxia', 3: 'e-bing-zhi',
        4: 'mianyi-zengqiang', 5: 'shen-gong-linzheng', 6: 'xiaohua-fenlei',
        7: 'qianzhi-yingyang', 8: 'zhuyuan-wenti', 9: 'gaoxueya-yinsu',
        10: 'shen-zonghe-danbai', 11: 'zhifanggan-yl', 12: 'zhongliu-yufang',
        13: 'idf-daixie', 14: 'nvbaoling-tlc',
    },
    'A8': {
        0: 'shen-danwei', 1: 'xiaohua-fenlei', 2: 'ru-tang-bu-nai', 3: 'shiliao-tiaocha',
        4: None, 5: 'manbing-wuda', 6: 'manxing-weiyan', 7: 'tie-gongneng',
        8: 'zhifanggan-yl', 9: 'manbing-wuda',
    },
    'A9': {
        0: 'nrs-fangfa', 1: 'pn-mingjie', 2: 'sga-mingjie', 3: 'e-bing-zhi',
        4: 'pi-zhe-yiyi', 5: 'mianyi-zengqiang', 6: 'qianzhi-yingyang',
        7: 'shen-gong-linzheng', 8: 'xiaohua-fenlei', 9: 'gaoxueya-yinsu',
        10: 'shiliao-tiaocha', 11: 'niaosuan-shen', 12: 'tangniaobing-mnt',
        13: 'zhongliu-yufang', 14: 'baoling-tlc-a9', 15: 'shiliao-tiaocha', 16: 'shiliao-tiaocha',
    },
    'B1': {
        0: 'dris-ear-rni-ul', 1: 'shiliao-tiaocha', 2: 'pem', 3: 'zaisi-yang', 4: 'weijingxia',
        5: 'yingyang-fengxian', 6: 'nrs-fangfa', 7: 'sga-mingjie', 8: 'sga-tige',
        9: 'yingyang-zhichi-mj', 10: 'zhichi-mudi', 11: 'xiaohua-fenlei', 12: 'en-mingjie',
        13: 'pn-mingjie', 14: 'zhifanggan-td', 15: 'zhifanggan-yl', 16: 'zhifanggan-td',
        17: 'tangniaobing-wm', 18: 'tangniaobing-mnt', 19: 'tangniaobing-mnt',
        20: 'tangniaobing-mnt', 21: 'tangniaobing-mnt', 22: 'peng-yong', 23: 'gongneng-zhidan',
        24: 'idf-daixie', 25: 'e-bing-zhi', 26: 'zhongliu-jieju', 27: 'hualiao-duxing',
        28: 'zhongliu-chujian', 29: 'zhongliu-yufang', 30: 'zhongliu-jieju', 31: 'jiechang-ai',
        32: 'mianyi-zengqiang', 33: 'mianyi-zengqiang', 34: 'zhongdishan', 35: 'shen-gongneng',
        36: 'shen-zonghe', 37: 'shenjiehe', 38: 'shen-gong-rensu', 39: 'shen-danwei',
        40: 'shen-gong-linzheng', 41: 'shenyan-mudi', 42: 'shen-zonghe-yan',
        43: 'shen-zonghe-danbai', 44: 'niaosuan-shen', 45: 'gaoxueya-woguo',
        46: 'gaoxueya-yinsu', 47: 'gaozhixue-yl',
    },
    'B2': {
        0: 'nrs-fangfa', 1: 'yingyang-pingjia', 2: 'zhichi-mudi', 3: 'sga-tige',
        4: 'yaowei-celiang', 5: 'xiaohua-fenlei', 6: 'shaozha', 7: 'zhongliu-jieju',
    },
    'B3-16': {
        0: 'weiyan-mj', 1: 'pn-mingjie', 2: 'yingyang-pingjia', 3: 'e-bing-zhi',
        4: 'jingshen-shenshang', 5: 'tangniaobing-zhenduan', 6: 'ru-tang-bu-nai',
        7: 'qianzhi-yingyang', 8: 'tangshui-vldl', 9: 'shen-xiangguan-yys',
        10: 'yaowei-celiang', 11: 'shiliao-tiaocha', 12: 'niaosuan-shen',
        13: 'zhongliu-yufang', 14: 'shaozha', 15: 'feipang-fa', 16: 'shen-xiangguan-yys',
    },
}

EXAM_SITTING = {
    'A1': '24–25秋冬', 'A2': '23–24春夏', 'A4': '18–19冬', 'A5': '18夏', 'A6': '18夏',
    'A7': '17冬', 'A8': '18级未注学期', 'A9': '14–15', 'B3-16': '2016年',
}
RECENCY = {
    '24–25秋冬': 24, '23–24春夏': 16, '18–19冬': 8, '19夏': 8, '19冬': 8, '18夏': 4,
    '17冬': 2, '2016年': 2, '14–15': 1, '18级未注学期': 2,
}
TERM_LABEL = {
    'A1': '24–25秋冬', 'A2': '23–24春夏', 'A4': '18–19冬', 'A5': '18夏', 'A6': '18夏',
    'A7': '17冬', 'A8': '2018级', 'A9': '14–15', 'B1': '紫字讲义（年份未标）',
    'B2': '讲义自标（年份未标）', 'B3-16': '2016年',
}


def clean_short_kind(kind):
    k = str(kind or '').replace('名词解释', '名解').replace('简答题', '简答').replace('填空题', '填空')
    k = k.replace('论述', '').replace('选择/填空', '').strip(' ·/')
    return k[:6] if k else '考点'


def main():
    allc, by_key = load_cards()
    papers, _ = parse_all()

    # 1. 先为所有被引用的卡片分配稳定 id（按考频出现顺序先收集，后面按 weight 排完再统一编号）
    agg = {c['k']: dict(papers=[], sittings=set(), term_kinds={}, has_b1=False, has_b2=False, kinds=[]) for c in allc}
    link_keys = {}

    raw_out_papers = []
    for p in papers:
        pid = p['id']
        lm = LINK[pid]
        expected = set(range(len(p['rawItems'])))
        assert set(lm.keys()) == expected, f'{pid} LINK 索引不匹配: missing={expected - set(lm)}, extra={set(lm) - expected}'

        items = []
        for i, it in enumerate(p['rawItems']):
            k = lm[i]
            if not k:
                items.append(dict(t=it['t'], key=''))
                continue
            assert k in by_key, f'{pid}[{i}] 未知卡片 key: {k}'
            link_keys[k] = True
            a = agg[k]
            if pid not in a['papers']:
                a['papers'].append(pid)
            sit = EXAM_SITTING.get(pid)
            if pid == 'A3':
                sit = '19夏' if it['tag'].startswith('19夏') else '19冬'
            term_label = (sit + '考期') if pid == 'A3' else TERM_LABEL[pid]
            if sit:
                a['sittings'].add(sit)
            else:
                if pid == 'B1':
                    a['has_b1'] = True
                if pid == 'B2':
                    a['has_b2'] = True
            kd = clean_short_kind(it.get('kind', ''))
            a['term_kinds'].setdefault(term_label, set()).add(kd)
            if it['kind'] not in a['kinds']:
                a['kinds'].append(it['kind'])
            items.append(dict(t=it['t'], key=k))

        note = p['note']
        if pid == 'B2':
            note = '同学在分章笔记旁标注「历年题：/考过：」的 7 处原话（第 53 行并列两问拆开列出），非独立试卷，不计入明确考期次数。'
        raw_out_papers.append(dict(
            id=pid, tid=p['tid'], term=p['term'], group=p['group'],
            title=p['title'], note=note, url=p['url'], items=items,
        ))

    # 2. 计算每张卡的考频、优先级与标签
    meta_by_key = {}
    for k in link_keys:
        c = by_key[k]
        a = agg[k]
        times = len(a['sittings'])
        has_b1, has_b2 = a['has_b1'], a['has_b2']
        rec = max([RECENCY.get(s, 0) for s in a['sittings']] or [0])
        weight = times * 100 + (18 if has_b1 else 0) + (12 if has_b2 else 0) + rec
        if times == 0:
            weight += (25 if has_b1 else 0) + (10 if has_b2 else 0)

        # 按年份新旧排序标签；同年考期内的多个题型合并成一枚简洁标签
        ordered_terms = sorted(a['term_kinds'].keys(), key=lambda t: ('年份未标' in t, -max([RECENCY.get(s, 0) for s in a['sittings'] if s in t] or [0])))
        hits = []
        for tl in ordered_terms:
            ks = sorted(a['term_kinds'][tl])
            short = '/'.join(ks[:2])
            hits.append(f'{tl}·{short}' if short and short != '考点' and '年份未标' not in tl else tl)

        group = '讲义标注考点（年份未标）' if times == 0 else '考后回忆卷'
        main_kind = str(c['kind']).split('（')[0].split('(')[0].strip()[:6]

        at = c['a']
        if '原帖自答' in at or '帖内答案' in at:
            answer_source = '参考原帖/帖内自答线索，结合课程笔记核对整理（非官方答案）'
        elif '讲义' in at:
            answer_source = 'CC98 讲义要点整理（非官方真题答案）'
        else:
            answer_source = '课程课件与复习笔记作答（非官方真题答案）'

        verify = k in ('dan-gu-zhi-csi', 'dishan-liangfa')
        if times == 0:
            note = '来自讲义「紫字历年题 / 历年题自标」标注，原文未注具体考期年份，故不计「考过几次」；建议先背上面标有明确考期的题。'
        elif verify:
            note = '原帖/讲义存在口径或系数争议，已按教材与讲义常见口径给出参考答案，建议结合课堂讲义核对。'
        elif has_b1:
            note = '同时出现在明确考期回忆帖与讲义紫字/历年题标注中。'
        else:
            note = ''

        meta_by_key[k] = dict(
            kind=main_kind or c['kind'], group=group, terms=hits[:6], hits=hits[:6],
            weight=weight, times=times, answerSource=answer_source, papers=a['papers'],
            note=note, verify=verify,
        )

    # 3. 排序并编号 p1..pN
    ordered_keys = sorted(link_keys, key=lambda k: (-meta_by_key[k]['weight'], by_key[k]['ch'], k))
    key_to_id = {k: f'p{i}' for i, k in enumerate(ordered_keys, 1)}

    cards_out = []
    for k in ordered_keys:
        c = by_key[k]
        m = meta_by_key[k]
        cards_out.append(dict(
            id=key_to_id[k], ch=c['ch'], kind=m['kind'], group=m['group'],
            q=c['q'], a=c['a'], ref=c['ref'], weight=m['weight'], times=m['times'],
            terms=m['terms'], hits=m['hits'], answerSource=m['answerSource'],
            papers=m['papers'], note=m['note'], verify=m['verify'],
        ))

    out_papers = []
    for rp in raw_out_papers:
        items = [dict(t=it['t'], card=key_to_id[it['key']] if it['key'] else '') for it in rp['items']]
        out_papers.append(dict(
            id=rp['id'], tid=rp['tid'], term=rp['term'], group=rp['group'],
            title=rp['title'], note=rp['note'], url=rp['url'], items=items,
        ))

    groups = ['考后回忆卷', '讲义标注考点（年份未标）']

    exam_info = [
        dict(label='最新 24–25 秋冬（#6090028）',
             text='单选 20 题 20 分；多选 15 题 30 分（少选 1 个扣 1 分、错选无分）；名词解释 6 题 30 分；案例分析 2 题 20 分。病例考「糖尿病算 BMI＋膳食方案」和「胃癌营养不良围手术期营养计划」。',
             url='https://www.cc98.org/topic/6090028', source='原帖 #6090028'),
        dict(label='23–24 春夏（#5925767）',
             text='名解 25 分、填空 5 分、选择 20 分、简答 30 分、论述 20 分；楼主当时仅 8 人上课。名解考 GI、DASH、肠外营养、再营养综合征等。',
             url='https://www.cc98.org/topic/5925767', source='原帖 #5925767'),
        dict(label='另一同名课：张片红老师（#6404044，25 年冬）',
             text='帖子标题写「张片红老师」，我们课程总负责人也是张片红，但原帖未明说是研究生课。楼主自述题型「20 单选 10 多选、6 名解、2 案例分析，题目与近两年历年卷极其类似」，并建议「重点看前三周（到膳食模式）＋糖尿病＋癌症」。可印证本院系命题重点高度重合，但仍按参考看待。',
             url='https://www.cc98.org/topic/6404044', source='原帖 #6404044'),
        dict(label='题型会随年份与开课人数变化',
             text='早年（14–15、16、17、18、19）名解与填空、简答、论述比例经常调整，还曾考计算与 TLC 制定；近年稳定在「选择＋名解＋案例/简答」。以上是考生回忆与讲义标注，不是教务处官方题型说明。',
             url='https://www.cc98.org/topic/4821045', source='原帖 #4821045'),
    ]

    data = dict(
        note='这里汇总了 CC98 上能找到的历年回忆题与讲义里标出的「历年题」考点。排名优先看「考过几个明确年份」，同年多帖互证只算一次；讲义紫字和「考过」自标没写年份，单独标「年份未标」排在后面。题目都是同学考后回忆、不是官方真题，答案主要由我们的 7 讲笔记和 CC98 讲义整理，少数原帖自答或口径有争议处已注明「待核对」。',
        papers=out_papers, examInfo=exam_info, groups=groups, cards=cards_out,
    )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')

    linked_total = sum(1 for p in out_papers for it in p['items'] if it['card'])
    total_items = sum(len(p['items']) for p in out_papers)
    exam_linked = sum(1 for p in out_papers if p['group'] == '考后回忆原帖' for it in p['items'] if it['card'])
    exam_total = sum(len(p['items']) for p in out_papers if p['group'] == '考后回忆原帖')
    hot = sum(1 for c in cards_out if c['times'] >= 2)
    print(f'写入 {OUT}')
    print(f'历年题卡 {len(cards_out)} 张（其中明确考期考过≥2次的 {hot} 张）')
    print(f'条目映射：全部 {linked_total}/{total_items}；明确考后回忆原帖 {exam_linked}/{exam_total}')
    for p in out_papers:
        n = sum(1 for it in p['items'] if it['card'])
        print(f'  {p["id"]:6s} {p["term"]:32s} 可练 {n}/{len(p["items"])}')
    unmapped_nonnull = [(p['id'], i, it['t'][:40]) for p in out_papers if p['id'] in ('A1','A2','A3','A4','A5','A6','A7','A8','A9') for i, it in enumerate(p['items']) if not it['card'] and '原帖未回忆出' not in it['t'] and '无具体题干' not in it['t']]
    print('原帖有题干但未映射的条目：', unmapped_nonnull)


if __name__ == '__main__':
    main()
