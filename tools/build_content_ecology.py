# -*- coding: utf-8 -*-
"""Assemble ecology review content and past-paper archive for build_site.py."""
import copy, json
from pathlib import Path
import ecology_data_1 as d1, ecology_data_2 as d2, ecology_data_3 as d3, ecology_data_4 as d4
from ecology_past_data import PAST

ROOT = Path(__file__).resolve().parent.parent

CLEAN = {
    '实际上 Kehec? 先…': '实际上小种消失后中种喙向小种子方向变宽（Grant 夫妇达夫尼岛观测）。',
    '相位捕食者落后约四分之一周期？实际先': '相位上捕食者落后猎物约四分之一周期',
    '，1.5 个? 请算': '。请算',
    '三大经典脆性? 例子？': '三大经典例子？',
    '（4级：鱼→海獭? 实际 虎鲸→海獭→海胆→海藻）': '（虎鲸→海獭→海胆→海藻）',
    'M≠? 若': '。若',
    '复合庄? 复合胁迫': '复合胁迫',
    '非生物? 非平衡': '失衡',
    'a=1,b=3,c=3→J=1/7': 'a=1,b+c=6→J=1/7',
}

def clean(obj):
    if isinstance(obj, str):
        for a, b in CLEAN.items():
            obj = obj.replace(a, b)
        return obj
    if isinstance(obj, list):
        return [clean(x) for x in obj]
    if isinstance(obj, dict):
        return {k: clean(v) for k, v in obj.items()}
    return obj

chapters = []
for mod in (d1, d2, d3, d4):
    chapters.extend(copy.deepcopy(getattr(mod, [k for k in dir(mod) if k.startswith('CHAPTERS')][0])))
cards = []
for ch in chapters:
    cs = ch.pop('cards', [])
    for c in cs:
        row = {k: c[k] for k in ('id', 'ch', 'ref', 'q', 'a') if k in c}
        if 'choices' in c:
            row['choices'] = c['choices']
            if 'explain' in c:
                row['explain'] = c['explain']
        cards.append(row)

# Ensure at least three three-choice cards per chapter.
EXTRA_CHOICES = {
 'r106': ['适应是遗传变异经自然选择代际固定；驯化/ acclimation 是个体一生内可逆的表型生理调整', '二者完全相同，都是可遗传变化', '适应只能发生在胚胎期，驯化发生在成年期'],
 'r305': ['MSY = rK/4，种群维持在 K/2 时获得', 'MSY = rK/2，种群维持在 K/4', 'MSY = 2rK，种群维持在 K'],
 'r404': ['组成型防御持续耗能但随时生效；诱导型防御平时节约成本、受伤害后启动且有延迟', '组成型防御只在受虫害后产生，诱导型一直存在', '两种防御都不消耗代谢资源'],
 'r413': ['互利共生靠双向互惠奖励稳定：宿主多奖励高磷伙伴、真菌多奖励高碳伙伴，并惩罚作弊者', '互利共生只能靠亲缘选择稳定，与资源交易无关', '菌根只从宿主夺取碳，不传递养分'],
 'r604': ['基础生态位是理论上可利用的全部资源与条件范围；实际生态位因竞争、天敌和扩散限制更窄', '基础生态位是自然中实际占有的生态位，实际生态位是理论最大值', '二者含义相同，只是研究对象不同'],
 'r704': ['抵抗力是受扰后偏离小，恢复力是回到原状态快，时间稳定性是长期变异小，持久性是可长期存在', '抵抗力是恢复速度，恢复力是受扰偏离，其余二者均指物种数不变', '四者都只由物种丰富度决定，彼此完全独立'],
 'r706': ['初生演替始于无土壤、无繁殖体的裸岩等，需成土；次生演替有土壤和种库，因而更快', '初生演替发生在弃耕农田，次生演替发生在火山熔岩', '初生演替比亚顶极演替更快，因为先锋种生长快'],
 'r1105': ['升温使珊瑚排出共生藻而白化；酸化降低碳酸根与文石饱和度、抑制钙化；二者可叠加', '酸化直接使共生藻飘出变白，升温只损害贝壳钙化', '二者是同一过程的不同名称，都只影响热带'],
 'r1109': ['人类健康、动物健康与生态系统健康相互依存，需跨学科保护生物多样性与生态系统功能', '只研究人类医院内疾病治疗，与野外生态无关', '仅指动物传染病防控，不考虑人类健康'],
}
byid = {c['id']: c for c in cards}
for cid, opts in EXTRA_CHOICES.items():
    c = byid[cid]
    assert 'choices' not in c
    c['choices'] = opts
    c['explain'] = c['a'][:160] + ('…' if len(c['a']) > 160 else '')
chapters = clean(chapters)
cards = clean(cards)

FIX = {
 '竞争物种在资源利用的维度（食物颗粒大小、取食层、时间、根系深度）上分化，使种间竞争弱于种内竞争（α&lt;1）。如两种达尔文雀喙大小分化取食不同大小的种子，小型种消失后中型种喙变宽？实际上小种消失后中种喙向小种子方向变宽（Grant 夫妇达夫尼岛观测）。': '竞争物种在资源利用的维度（食物颗粒大小、取食层、时间、根系深度）上分化，使种间竞争弱于种内竞争（α&lt;1）。例如达夫尼岛达尔文雀的喙大小分化取食不同大小的种子；小种子竞争者消失后，中型地雀喙向小种子方向变宽，说明竞争塑造了性状分化。',
 '捕食者对猎物的响应有反馈但无时滞/密度制约：猎物多→捕食者增长→压猎物下降→捕食者缺食减少→猎物回升。零增长线正交围成闭合中心轨道，任意初始条件决定振幅，呈中性稳定周期（相位捕食者落后猎物约四分之一周期？实际先），不是收敛或稳定的极限环。': '猎物多→捕食者增长→猎物被压下降→捕食者缺食减少→猎物回升，构成负反馈循环。模型未加入猎物密度制约，零增长线围成闭合中心轨道，任意初始条件决定振幅与周期，呈中性稳定振荡；相位上捕食者峰值落后猎物峰值约四分之一周期。',
 '海獭是顶级/关键捕食者（keystone species），强烈捕食海胆限制其爆发；海獭被过度捕猎后海胆数量激增啃食海带林，海带森林崩塌为海胆荒漠，固碳、鱼类育幼、底栖生物多样性与海岸防护等生态服务下降。灰鲸? 虎鲸捕食海獭是外来干扰，海岸带鳕鱼过度捕捞可能使海獭? 实践显示恢复海獭有助于海带恢复。': '海獭是关键捕食者，强烈捕食海胆限制其爆发；海獭被过度捕猎后海胆数量激增、啃食海带林，海带森林崩塌为海胆荒漠，导致固碳、鱼类育幼、底栖生物多样性与海岸防护等生态服务下降。虎鲸转向捕食海獭、近岸鳕鱼过度捕捞等也是可能扰动因素；恢复海獭有助于海带林恢复。',
 'CDR 是从大气中主动移除已排放的 CO₂并长期储存（造林、土壤固碳、生物炭、BECCS、DACCS），改善浓度；SRM 是反射更多太阳辐射或增加云反照率降低升温，如平流层气溶胶、海洋云增亮，不减少 CO₂浓度，属于地球工程；若突然停止有快速“终止冲击”变暖风险，还改变降水落差? 降雨分配模式与区域气候，治理和伦理风险大；减排是根? 根本措施，CDR可辅助，SRM 不应替代减排且污染大气扩散。': 'CDR 是从大气中移除已排放的 CO₂ 并长期储存（造林、土壤固碳、生物炭、BECCS、DACCS），直接降低大气 CO₂ 浓度；SRM 是反射太阳辐射或增加云反照率以减少升温（平流层气溶胶、海洋云增亮），不减少大气 CO₂ 浓度，属于太阳辐射干预地球工程。突然停止 SRM 会带来快速“终止冲击”增温，且可能改变降水格局与区域气候。减排是根本措施，CDR 可作为辅助，SRM 不能替代减排。',
 '复湿后微生物呼吸快速激增导致脉冲，pH? 植物恢复慢': '复湿后微生物呼吸快速激增导致脉冲，植物恢复慢',
}
for obj in (chapters, cards):
    pass
def apply_fix(obj):
    if isinstance(obj, str):
        return FIX.get(obj, obj)
    if isinstance(obj, list):
        return [apply_fix(x) for x in obj]
    if isinstance(obj, dict):
        return {k: apply_fix(v) for k, v in obj.items()}
    return obj
chapters = apply_fix(chapters)
cards = apply_fix(cards)
# validation preflight
for n in range(1, 12):
    cc = [c for c in cards if c['ch'] == n]
    assert len(cc) >= 8, (n, len(cc))
    assert sum(1 for c in cc if 'choices' in c) >= 3, (n, [c['id'] for c in cc if 'choices' in c])
    assert all(len(c['choices']) == 3 and len(set(c['choices'])) == 3 for c in cc if 'choices' in c)

(ROOT / 'content' / 'ecology.json').write_text(json.dumps({'chapters': chapters, 'cards': cards}, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')

# ---- past paper archive schema (same as past/nutrition.json) ----
PAPERS = [
 {'id':'M1','tid':'5231974','term':'2021–2022 秋冬','group':'本班考后回忆原帖','title':'2021–2022 秋冬 生态学基础及实验回忆卷','note':'原帖发帖标题误写为「2020-2021回忆」，2 楼及原帖补充明确更正为 2021–22 学年；全英文、可用中文答。','url':'https://www.cc98.org/topic/5231974','items':[]},
 {'id':'M2','tid':'5509492','term':'2022–2023 秋冬','group':'本班考后回忆原帖','title':'2022–2023 秋冬 生态学基础及实验期末回忆卷','note':'4*8 比较、3*12 简答、2*10 分析、2*6 观点；附件另有主班回忆卷 docx。','url':'https://www.cc98.org/topic/5509492','items':[]},
 {'id':'M3','tid':'5804234','term':'2023–2024 秋冬','group':'本班考后回忆原帖','title':'2023–2024 秋冬 生态学基础及实验回忆卷','note':'程磊、陈欣、何磊等老师；同考期 5804282 仅附件无正文，同日回忆互证只计一个考期。','url':'https://www.cc98.org/topic/5804234','items':[]},
 {'id':'M4','tid':'6089156','term':'2024–2025 秋冬','group':'本班考后回忆原帖','title':'2024–2025 秋冬 生态学基础及实验期末回忆卷','note':'4*8 比较 + 3*12 简答 + 2*10 分析 + 2*6 观点。','url':'https://www.cc98.org/topic/6089156','items':[]},
 {'id':'M5','tid':'6406086','term':'2025–2026 秋冬','group':'本班考后回忆原帖','title':'2025–2026 秋冬 生态学基础及实验回忆卷','note':'同帖 6406107 为同场补充回忆，合并为一个考期；原帖附注全英文仅少量中文对照，可问老师。','url':'https://www.cc98.org/topic/6406086','items':[]},
 {'id':'P1','tid':'5507698','term':'2022–2023 秋冬 平行班','group':'平行班参考','title':'2022–2023 秋冬 生态学（求生班 cx/cl）回忆卷','note':'平行班考卷，教师组合/学分可能不同，仅作风格与重叠考点参考，不计入本班考期次数。','url':'https://www.cc98.org/topic/5507698','items':[]},
 {'id':'P2','tid':'5799301','term':'2023–2024 秋冬 平行班','group':'平行班参考','title':'2023–2024 秋冬 生态学（求科班）回忆卷','note':'求科班 3 学分生态学，教学内容和老师与本班同名课相同，题量与形式略异，仅作对照。','url':'https://www.cc98.org/topic/5799301','items':[]},
 {'id':'P3','tid':'6122085','term':'2024–2025 秋冬 平行班','group':'平行班参考','title':'2024–2025 秋冬 生态学（求科班）期末回忆卷','note':'求科班 3 学分平行班；座位 8 考场 409，全英文出题，可中文作答。','url':'https://www.cc98.org/topic/6122085','items':[]},
]
PAPER_BY_YEAR={'2025-2026':'M5','2024-2025':'M4','2023-2024':'M3','2022-2023':'M2','2021-2022':'M1'}
CH_MAP = {
'e-c01':1,'e-c02':10,'e-c03':1,'e-c04':2,'e-c05':1,'e-c06':6,'e-c07':3,'e-c08':1,'e-c09':2,'e-c10':6,'e-c11':1,'e-c12':2,'e-c13':9,'e-c14':4,'e-c15':8,'e-c16':7,'e-c17':1,
'e-s01':4,'e-s02':11,'e-s03':3,'e-s04':2,'e-s05':2,'e-s06':9,'e-s07':9,'e-s08':4,'e-s09':8,'e-s10':2,'e-s11':8,'e-s12':2,'e-s13':9,'e-s14':6,
'e-m01':3,'e-m02':3,'e-m03':5,'e-m04':5,'e-m05':8,'e-m06':8,'e-m07':2,
'e-a01':11,'e-a02':11,'e-a03':11,'e-a04':4,'e-a05':11,'e-a06':5,'e-a07':10,'e-a08':10,'e-a09':10,'e-a10':5,'e-a11':4,'e-a12':5,'e-a13':11,'e-a14':10,'e-a15':11,'e-a16':8,'e-a17':1,'e-a18':9,'e-a19':11,'e-a20':2,'e-a21':11,'e-a22':11,
}
CH_ORDER=[1,6,3,1,4,11,3,9,3,5,3,11,11,1,10,1,2,4,8,2,10,10,11,11,8,2,6,1,2,9,5,4,2,2,9,5,4,9,4,8,11,8,2,11]
pcards=[]
for i,x in enumerate(PAST,1):
    y=x['year']; yr=y[:9] if y[:4].isdigit() else '2025-2026'
    if yr=='2020-2021': yr='2021-2022'
    if yr.startswith('平行') or '平行班' in y: yr='parallel'
    papers=[]
    if yr in PAPER_BY_YEAR:
        papers=[PAPER_BY_YEAR[yr]]
        group='本班考后回忆'
    else:
        group='平行班与讲座补充'
        if '求科' in y: papers=['P2']
        if '2023-2024' in y and '平行' in y: papers=['P2']
        if '讲座' in x.get('title','') and yr=='2025-2026': papers=['M5']
    if '三学分' in x.get('title','') or '求科' in x.get('title',''): papers=['P2']
    row={
      'id':f'p{i}','ch':CH_ORDER[i-1],'kind':x['type'],'group':group,
      'q':x['q'],'a':x['a'],'ref':'','weight':1,'times':1,
      'terms':[yr],'hits':[yr],'answerSource':'依据课程课件、课堂字幕及 CC98 回忆帖整理（非官方真题答案）',
      'papers':papers,'note':'','verify':False,
    }
    # Attach original teacher class refs where the question maps clearly to our notes.
    refs={'e-c01':'ch1-1','e-c02':'ch10-1','e-c03':'ch1-1','e-c04':'ch2-1','e-c05':'ch1-1','e-c06':'ch6-1','e-c07':'ch3-2','e-c08':'ch1-1','e-c09':'ch2-1','e-c10':'ch6-1','e-c11':'ch1-1','e-c12':'ch2-1','e-c13':'ch9-1','e-c14':'ch4-1','e-c15':'ch8-1','e-c16':'ch7-1','e-c17':'ch1-1','e-s01':'ch4-1','e-s02':'ch11-1','e-s03':'ch3-1','e-s04':'ch2-1','e-s05':'ch2-1','e-s06':'ch9-1','e-s07':'ch9-1','e-s08':'ch4-1','e-s09':'ch8-1','e-s10':'ch2-1','e-s11':'ch8-1','e-s12':'ch2-1','e-s13':'ch9-1','e-s14':'ch6-1','e-m01':'ch3-2','e-m02':'ch3-1','e-m03':'ch5-1','e-m04':'ch5-1','e-m05':'ch8-2','e-m06':'ch8-1','e-m07':'ch2-1','e-a01':'ch11-1','e-a03':'ch11-1','e-a04':'ch4-1','e-a05':'ch11-1','e-a06':'ch5-1','e-a07':'ch10-1','e-a08':'ch10-1','e-a09':'ch10-1','e-a10':'ch5-1','e-a11':'ch4-1','e-a12':'ch5-1','e-a13':'ch11-1','e-a14':'ch10-1','e-a15':'ch11-1','e-a16':'ch8-1','e-a17':'ch1-1','e-a18':'ch9-1','e-a19':'ch11-1','e-a20':'ch2-1','e-a21':'ch11-1','e-a22':'ch11-1'}
    # note: refs validated by build_site against correct chapter; leave blank if mismatch
    row['ref']=''
    if 'choices' in x:
        if len(x['choices'])==3 and len(set(x['choices']))==3:
            row['choices']=x['choices']; row['explain']=x.get('explain','');
    pcards.append(row)

past={
 'note':'汇总 CC98 可检索到的本课程历年回忆帖，以 2026 秋季本班授课老师（程磊、陈欣、陈伟乐、蒋明凯、李鸿杰、肖璟等）及 4 学分《生态学基础及实验》为主线，整理 5 个本班考期（2021–22 至 2025–26）。求科班/求生班平行卷、同考期重复帖、其它老师课程已区分，不混计次数。回忆来自同学考后复述，非官方真题；答案依据本课程课件与课堂讲解整理。',
 'papers':PAPERS,
 'examInfo':[
   {'label':'2026–2027 秋冬 本班（蒋明凯老师最后一次课）','text':'全英文出题，关键名词给中文注释，可用中文作答，不带词典，生词可问老师；闭卷 120 分钟。题型：Comparison & contrasting 配对名词比较；Questions 简答/公式与计算；Analysis 材料/图表分析（与论述相近）；Opinions 开放性观点论述（含本学期印象最深讲座）。老师承诺范围出自讲义，覆盖全部内容；提醒复习 PPT 官方 Key Terms（第 13 次 P167–168）和课堂快问。','url':'https://www.cc98.org/topic/6406086','source':'第 14 次课字幕 7116–7220s & 第 1 次课口述'},
   {'label':'考情：近五年稳定为五大板块','text':'比较题 4×8 分 = 32 分；简答/论述 3×12 = 36 分；分析题 2×10 = 20 分；观点题 2×6 = 12 分；计算/模型推导融入简答或小问（Logistic、LV 竞争/捕食/寄生、生物多样性指数、GPP/NPP/NEP/NEE、能量传递）。本班 5 期回忆卷互证，题型和分值分布很稳定。','url':'https://www.cc98.org/topic/6406086','source':'本班 5 期回忆帖汇总（非官方）'},
   {'label':'平行班参考：求科班（3 学分）','text':'2022–23 求生班、2023–24 与 2024–25 求科班同样有全英文回忆卷流出，重叠考点包括食物链/营养级联、Logistic/LV 模型、分解、碳氮循环、生物多样性、全球变化；但不与本班 4 学分卷混算次数。','url':'https://www.cc98.org/topic/6122085','source':'CC98 #5507698 / #5799301 / #6122085'},
   {'label':'本班课程讲座专题（吴纪华）','text':'2025–26 观点题明确考「本学期印象最深讲座主题 + 印象最深点（4 分）」；本班本季海报讲座为吴纪华教授《生物多样性-可入侵性关系及其影响因素》（2026-10-26，启真讲坛 501 期）。卡片 e-a02 已整理 4–6 分答题要点。','url':'https://www.cc98.org/topic/6406086','source':'第 14 次课提醒 & 官方海报'}
 ],
 'groups':['本班考后回忆','平行班与讲座补充'],
 'cards':pcards,
}
(ROOT/'past').mkdir(exist_ok=True)
(ROOT/'past'/'ecology.json').write_text(json.dumps(past, ensure_ascii=False, indent=1)+'\n',encoding='utf-8')
print('chapters',len(chapters),'base cards',len(cards),'past cards',len(pcards),'total',len(cards)+len(pcards))
