#!/usr/bin/env python3
"""从 CC98 结构化原题生成《中医学》历年题题库 past/tcm.json。

只读原始检索材料与 content/tcm.json；不调用 build_site.py，也不改 UI。
运行：python3 tools/build_past_tcm.py
"""

from __future__ import annotations

import collections
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from tcm_past_cards import CARDS as RAW_CARDS  # noqa: E402

STAGE = Path(
    os.environ.get(
        "TCM_STRUCTURED",
        "/Volumes/mly/Documents/学习/大四上/_cc98_stage/tcm/structured-items.json",
    )
)
CONTENT = ROOT / "content" / "tcm.json"
OUT = ROOT / "past" / "tcm.json"

# 逐卡纠正为最贴近答案的课程笔记出处（只在此生成层覆盖，不改原始卡片字典）。
REF_OVERRIDES = {
    "tcm_tedian": (2, "ch2-7"),
    "zhengti": (2, "ch2-7"),
    "bianzhenglunzhi": (2, "ch2-7"),
    "tongbing_yibing": (10, "ch10-16"),
    "yinyang_pianshuai": (10, "ch10-14"),
    "shengji_jiebiao": (8, "ch8-15"),
    "zhiGancaoTang": (8, "ch8-12"),
    "buzhongYiqitang": (10, "ch10-16"),
    "qingreji": (11, "ch11-21"),
    "buyi_fenlei": (12, "ch12-13"),
    "renshen": (12, "ch12-13"),
    "cangzhu": (12, "ch12-1"),
    "danggui": (12, "ch12-7"),
    "liuyisan": (13, "ch13-17"),
    "zhongzhi_naoshen": (7, "ch7-5"),  # 不存在则忽略；显式表便于后继维护
    # 病例卡：用笔记里直接对应的证型/病案节。
    "case_ganqi_fanwei": (14, "ch14-3"),
    "case_piwei_xuhan": (14, "ch14-4"),
    "case_shizhi_weiwan": (14, "ch14-3"),
    "case_piqi_xu": (9, "ch9-8"),
    "case_yanghuang_shire": (14, "ch14-7"),
    "case_yinhuang_hanshi": (14, "ch14-14"),
    "case_fengshui_fanlan": (14, "ch14-10"),
    "case_shenyang_shuifan": (14, "ch14-11"),
    "case_piyang_shuizhong": (14, "ch14-11"),
    "case_fenghan_biaoshi": (9, "ch9-5"),
    "case_fengre_ganmao": (9, "ch9-5"),
    "case_xinxue_xu": (9, "ch9-2"),
    "case_xinshen_bujiao": (9, "ch9-23"),
    "case_feishen_yinxu": (9, "ch9-4"),
    "case_hanning_tongjing": (8, "ch8-5"),
    "case_pifei_qixu": (9, "ch9-8"),
}
# 所有 ch10-* 的旧稿把章号误写成 8，自动以 ref 前缀归位。
for _c in RAW_CARDS:
    _k = _c["key"]
    if _k not in REF_OVERRIDES and str(_c["ref"]).startswith("ch10-") and _c["ch"] != 10:
        REF_OVERRIDES[_k] = (10, _c["ref"])

TITLES = {
    "3923615": "新鲜出炉的三系中医学考试题",
    "4407130": "就没有人吐槽在医院考试吗？？顺便开个二系中医学回忆",
    "4407864": "11级三系口腔回忆（见习前），二层补中医学",
    "4541522": "三系见习前内科学Ⅰ、外科学Ⅰ、口腔科学、中医学历年试题整理",
    "4647713": "(2016.8) 13级见习前 中医学+内科学+外科学 考题回忆（三系联考）",
    "4722411": "14级中医回忆",
    "4783925": "15级中医回忆",
    "4862131": "16级中医学回忆（2019.8）",
    "4862153": "中医学历年题",
    "4950304": "17级｜中医学回忆",
    "5025344": "14级八年制 中医学回忆",
    "5133442": "18级中医学回忆一系",
    "5234051": "15级八年制中医学回忆",
    "5383540": "19级见习前课程《中医学》回忆",
    "5505724": "2022-2023秋冬中医学回忆题",
    "5665333": "【回忆卷】2020级见习前考试——中医学",
    "5914186": "【回忆卷】2021级见习前中医学",
    "6088776": "24-25八年制《中医学》考题回忆",
    "6167042": "23级25年春学期中医学回忆卷",
    "6221690": "2022级中医学回忆卷",
    "6221804": "中医学之纯背文档-幕布资料",
}

TERMS = {
    "3923615": "2012年5月（三系）",
    "4407130": "2014年7月（二系）",
    "4407864": "2014年7月（三系）",
    "4541522": "2014年7月（三系）",
    "4647713": "2016年8月（13级三系）",
    "4722411": "2017年8月（14级）",
    "4783925": "2018年8月（15级）",
    "4862131": "2019年8月（16级）",
    "4950304": "2020年8月（17级）",
    "5025344": "2021年1月（14级八年制）",
    "5133442": "2021年8月（2018级）",
    "5234051": "2022年1月（15级八年制）",
    "5383540": "2022年8月（19级）",
    "5505724": "2022–2023 秋冬（2023年1月）",
    "5665333": "2022–2023 春夏（2023年7–8月）",
    "5914186": "2023–2024 春夏（2024年6月）",
    "6088776": "2024–2025 秋冬（2025年1月，八年制）",
    "6167042": "2024–2025 春夏（2025年4月，2023级）",
    "6221690": "2024–2025 春夏（2025年6月，2022级）",
}

# 4862153 是历年题合辑：按文档内的年级段落作相对标签，不把它们当确切年份。
OLD_LABELS = [
    ("11级一系", "附件标11级一系（年份未明）"),
    ("12级", "附件标12级（年份未明）"),
    ("10级一系", "附件标10级一系（年份未明）"),
    ("10级二系", "附件标10级二系（年份未明）"),
    ("09二系", "附件标09二系（年份未明）"),
]
TERM_ORDER = list(TERMS.values()) + [label for _, label in OLD_LABELS]
RECENT_TERMS = set(
    TERM_ORDER[TERM_ORDER.index("2022–2023 秋冬（2023年1月）") : TERM_ORDER.index("附件标11级一系（年份未明）")]
)


def old_term(raw: str) -> str:
    for needle, label in OLD_LABELS:
        if needle in raw:
            return label
    raise ValueError(f"未识别的4862153考期：{raw!r}")


def original_q(item: dict) -> str:
    """保留原帖或附件的条目原文；对结构稿空值给出可读占位。"""
    q = str(item.get("q", "")).strip()
    return q or "（原帖未记清题目）"


DATA = json.loads(STAGE.read_text())
CONTENT_DATA = json.loads(CONTENT.read_text())
CHAPTER_IDS = {
    ch["n"]: {n["id"] for n in ch["notes"]}
    for ch in CONTENT_DATA["chapters"]
}


def build_cards() -> list[dict]:
    cards = []
    for c in RAW_CARDS:
        key = c["key"]
        d = dict(c)
        if key in REF_OVERRIDES:
            d["ch"], d["ref"] = REF_OVERRIDES[key]
        cards.append(d)
    return cards


CASE_KEY_BY_FRAGMENT = {
    "咳痰略黄": "case_fengre_fanfei",
    "秋季干咳无痰": "case_fengzao_shangfei",
    "咳嗽反复，痰多色白": "case_tanshi_zuifei",
    "饮食不节后咳嗽气促": "case_tanre_yongfei",
    "一月前与人口角后": "case_ganhuo_fanfei",
    "胃脘胀满疼痛，痛连胁肋": "case_ganqi_fanwei",
    "胃脘隐痛反复多年": "case_piwei_xuhan",
    "聚餐后胃脘胀痛": "case_shizhi_weiwan",
    "食少纳呆，口淡无味": "case_piqi_xu",
    "身目俱黄1周": "case_yanghuang_shire",
    "慢性肝病反复多年": "case_yinhuang_hanshi",
    "起病急，初起眼睑浮肿": "case_fengshui_fanlan",
    "水肿反复，腰以下为甚": "case_shenyang_shuifan",
    "下肢浮肿，腰以下为甚": "case_piyang_shuizhong",
    "恶寒重、发热轻": "case_fenghan_biaoshi",
    "发热微恶风寒": "case_fengre_ganmao",
    "心悸失眠，多梦健忘": "case_xinxue_xu",
    "心烦失眠，心悸健忘": "case_xinshen_bujiao",
    "咳嗽痰少或痰中带血": "case_feishen_yinxu",
    "经前或经期小腹冷痛": "case_hanning_tongjing",
    "久咳气短": "case_pifei_qixu",
}


def case_key_for_fragment(fragment: str) -> str:
    for needle, key in CASE_KEY_BY_FRAGMENT.items():
        if needle in fragment:
            return key
    raise KeyError(fragment)


# 结构化材料中能对应到具体病例卡的条目；孤立到只写“咳嗽/黄疸”而没病案的
# 条目（18、29、37、388、448 前的概述类）不给硬配，保留原文 card=""。
ITEM_CASE = {
    8: case_key_for_fragment("发热微恶风寒"),
    9: "case_hanning_tongjing",
    36: "case_pifei_qixu",
    76: "case_shenyang_shuifan",
    77: "case_tanshi_zuifei",
    100: "case_piwei_xuhan",
    101: "case_tanre_yongfei",
    140: "case_piwei_xuhan",
    141: "case_fengre_fanfei",
    154: "case_piqi_xu",
    155: "case_tanshi_zuifei",
    188: "case_ganhuo_fanfei",
    189: "case_shizhi_weiwan",
    198: "case_fengre_fanfei",
    228: "case_ganqi_fanwei",
    229: "case_piwei_xuhan",
    238: "case_fengre_fanfei",
    239: "case_piqi_xu",
    269: "case_fengzao_shangfei",
    270: "case_piwei_xuhan",
    296: "case_tanre_yongfei",
    297: "case_fengre_fanfei",
    326: "case_shenyang_shuifan",
    327: "case_ganqi_fanwei",
    358: "case_yanghuang_shire",
    359: "case_piwei_xuhan",
    360: "case_yanghuang_shire",
    361: "case_piwei_xuhan",
    362: "case_yanghuang_shire",
    363: "case_piwei_xuhan",
    417: "case_ganqi_fanwei",
    418: "case_shenyang_shuifan",
    448: "case_fengre_fanfei",
    449: "case_yinhuang_hanshi",
    500: "case_fenghan_biaoshi",
    501: "case_piqi_xu",
    532: "case_xinxue_xu",
    533: "case_feishen_yinxu",
    547: "case_piqi_xu",
    548: "case_xinshen_bujiao",
}
ITEM_CASE = {str(k): v for k, v in ITEM_CASE.items()}

# 多正则命中时，少数题须明确指定归属；None 表示原帖只是笼统回忆/残句，不制卡。
ITEM_PICK = {
    "13": None, "37": None,
    "16": "pi_gongneng", "135": "piqi_xu", "185": "wenHanRe", "201": "tongbingyizhi_zhiliao",
    "207": "shen_zhushui", "216": "sijunzi", "225": "zangfu_fenlei", "307": "wuwei",
    "311": "zhengzhi", "385": "pi_gongneng", "396": "zuoyao", "401": "hefa",
    "404": "qi_gongneng", "405": "gan_gongneng", "422": "fei_xuanfa", "424": "xin_shenzhi",
    "435": "wuse_zhubing", "454": "qixing", "457": "bagang", "461": "wuxing_xiangsheng",
    "470": "pi_gongneng", "490": "qixing", "508": "zhengzhi", "527": "neijing",
    "538": "zangfu_fenlei", "540": "bagang", "482": "hanShi_kunpi", "543": "xue_xu",
    "44": "qiji_shichang", "87": "sijunzi", "155": "tanshi_zuifei",
    "312": "fenghan_shufei",
}

# 首轮审计后，将高复现但初版漏配的基础概念归入新增卡；病例卡优先于此处。
ITEM_PICK.update({
    "43": "wuxing_guilei", "70": "case_ganyin_xu", "87": "buzhongYiqitang",
    "94": "zhengti", "115": "yinyang_xue", "160": "shixie",
    "190": "yinyang_xiaozhang", "167": "wuwei", "260": "wuwei",
    "221": "huangdan", "223": "jiebiaoyao", "240": "fei_gongneng",
    "247": "bagang", "248": "qixing", "273": "xushi_bianzheng",
    "275": "wangshe_yiyi", "299": "siqi_wuwei", "318": "sizhen",
    "352": "xuzheng", "365": "qi_xue", "371": "yuxue_tezheng",
    "374": "shenyin_xu", "378": "wuse_zhubing", "380": "wuwei",
    "382": "zhengqi", "415": "zuoyao", "420": "yinyang_xue",
    "430": "wuxing_xiangcheng", "436": "liufu", "441": "yinyang_husun",
    "451": "sizhen", "488": "sizhen", "515": "wuxing_xiangcheng",
    "516": "wuxing_xiangcheng", "522": "xushi_bianzheng",
    "524": "wangshe_yiyi", "529": "zangfu_fenlei", "536": "zheng",
    "541": "liufu", "555": "sizhen", "559": "xuzheng",
    "173": "liufu", "30": "zhengqi",
})

# 第二轮防误配：多正则如命中宽泛或仅部分重合的卡，改为语义更精确的卡。
ITEM_PICK.update({
    "23": "zangfu_fenlei", "85": "huanglian_huangqin", "103": "fei_gongneng",
    "105": "zangfu_fenlei", "108": "qixing", "179": "xushi_bianzheng",
    "184": "qixing", "196": "xin_xuzheng_jianbie", "197": "yongyao_zhuyi",
    "93": "xushi_bianzheng",
    "205": "wuxing_xiangcheng", "242": "qihuan_zhifu", "244": "zangfu_fenlei",
    "290": "xushi_bianzheng", "308": "hanre_bianzheng",
    "314": "biaoLi_guanxi", "316": "yanghuang",
    "395": "biaoLi_guanxi", "453": "sijunzi", "528": "yinyang_xue",
    "146": "pingmai", "246": "pingmai",
})


def compile_cards() -> list[dict]:
    out = []
    for c in build_cards():
        d = dict(c)
        pat = str(d.pop("match", "") or "")
        if pat.startswith("__") and pat.endswith("__"):
            d["_regex"] = None
        else:
            d["_regex"] = re.compile(pat) if pat else None
        out.append(d)
    return out


def map_items(cards: list[dict]) -> tuple[dict[str, str], dict[str, list[str]], list[dict]]:
    by_key = {c["key"]: c for c in cards}
    mapping: dict[str, str] = {}
    multi: dict[str, list[str]] = {}
    unmatched: list[dict] = []
    for it in DATA["items"]:
        iid = str(it["itemId"])
        if iid in ITEM_CASE:
            if ITEM_CASE[iid] not in by_key:
                raise KeyError(f"病例映射键不存在：{ITEM_CASE[iid]}")
            mapping[iid] = ITEM_CASE[iid]
            continue
        if iid in ITEM_PICK:
            key = ITEM_PICK[iid]
            if key is not None and key not in by_key:
                raise KeyError(f"人工归并键不存在：{key}")
            if key is not None:
                mapping[iid] = key
            continue
        q = it.get("q", "")
        hits = [c["key"] for c in cards if c["_regex"] and c["_regex"].search(q)]
        if not hits:
            unmatched.append(it)
            continue
        # 知识卡按章节顺序定义，多数情况下越后的匹配越具体；宽泛总论卡放前。
        mapping[iid] = hits[-1]
        if len(hits) > 1:
            multi[iid] = hits
    return mapping, multi, unmatched


def canonical_term(topic_id: str, raw: str) -> str | None:
    # 6221804是资料红字；4862153是旧卷合辑，附件标称年级不能当考试年份，
    # 且其中不少内容与具体回忆帖重贴，均不直接贡献独立考期。
    if topic_id in ("6221804", "4862153"):
        return None
    return TERMS[topic_id]


PAPER_NOTES = {
    "3923615": "2012年5月三系回忆；转载附件对年级有08/09级两说，不能据此反推考试年份。",
    "4407130": "2014年7月二系回忆；与4407864（三系）为不同考次。4862153另重贴其11级二系段，不另计频。",
    "4407864": "11级三系2014年7月回忆，二层/F4补记中医；与4541522历年题附件同场，合计算一个考期。",
    "4541522": "附件标“11级”不等于考试在2011年：原题实指4407864（11级三系，2014年7月）；按同一考期计频，不重复计次。",
    "4647713": "13级三系2016年8月回忆；该场次含判断、选择及两道病例（10分+15分），是较早旧制。",
    "4722411": "14级2017年8月回忆；含判断10×1、名解4×4等旧制，不是近年五段式。",
    "4783925": "15级2018年8月回忆；含较早题型；与同年多帖互证、合并计频。",
    "4862131": "16级2019年8月回忆；同一楼主另帖只作互证，不另计考期。",
    "4950304": "17级2020年8月回忆；当时仍有判断题，简答/病例分值与近年接近但题型尚未固定为五段式。",
    "5025344": "14级八年制2021年1月回忆；条目较少，题型仅作补充。",
    "5133442": "18级2021年8月回忆；与5133434同考期互证，同一场只计一次。",
    "5234051": "15级八年制2022年1月回忆；旧制含判断题，不代表近年本科主流；不宜与2025年八年制变体混为固定题型。",
    "5383540": "19级2022年8月回忆；单选16+多选5+名解5+简答3+病例2，和近年本科主流一致。",
    "5505724": "2020级2022–2023秋冬（2023年1月）回忆；与2023年7–8月春夏考次不同，分别计期。",
    "5665333": "2020级2023年7–8月回忆；主流题型与5914186、6167042等互证。",
    "5914186": "2021级2024年6月回忆；完整主流题型，与近年其他回忆卷互证。",
    "6088776": "24–25学年秋冬（2025年1月）八年制回忆；原帖记简答2题、论述2题、案例分析2题，为八年制变体，不把总分强行视为100。",
    "6167042": "2023级2025年4月回忆；主流16×1+5×2+5×4+3×10+2×12=100；病案注明临床诊断2+病型2+分析4+治法2+方药2。",
    "6221690": "2022级2025年6月回忆；与6167042（2023级2025年4月）同属2024–2025春夏但为不同年级/场次，分别计期。",
    "6221804": "幕布资料中的红字是资料整理者标注的“近三年考过”，不是老师官方划重点；未标具体考期，不单独贡献times，列在“资料标注考点”。",
}

PAPER_TERMS = {
    "3923615": "2012年5月（三系）",
    "4407130": "2014年7月（二系）",
    "4407864": "2014年7月（三系）",
    "4541522": "2014年7月（三系；附件误标11级，已回链）",
    "4647713": "2016年8月（13级三系）",
    "4722411": "2017年8月（14级）",
    "4783925": "2018年8月（15级）",
    "4862131": "2019年8月（16级）",
    "4862153": "历年题附件（标11级一系/12级/10级一系/10级二系/09二系）",
    "4950304": "2020年8月（17级）",
    "5025344": "2021年1月（14级八年制）",
    "5133442": "2021年8月（2018级）",
    "5234051": "2022年1月（15级八年制）",
    "5383540": "2022年8月（19级）",
    "5505724": "2022–2023 秋冬（2023年1月）",
    "5665333": "2022–2023 春夏（2023年7–8月）",
    "5914186": "2023–2024 春夏（2024年6月）",
    "6088776": "2024–2025 秋冬（2025年1月，八年制）",
    "6167042": "2024–2025 春夏（2025年4月，2023级）",
    "6221690": "2024–2025 春夏（2025年6月，2022级）",
    "6221804": "资料标注（非官方红字；无具体考期）",
}

GROUPS = ["考后回忆题", "资料标注考点"]
KIND_POINTS = {"病例": 6, "简答": 5, "名解": 4, "单选": 2, "多选": 2, "判断": 2}
KIND_ORDER = {"病例": 0, "名解": 1, "简答": 2, "单选": 3, "多选": 4, "判断": 5}

EXAM_INFO = [
    {
        "label": "主流题型与分值（近年本科）",
        "text": "单选16×1＋多选5×2（少选、错选不得分）＋名词解释5×4＋简答3×10＋病例分析2×12＝100分。2021–2025年多个普通本科年级的回忆互相印证；更早年份有判断题、问答等旧制，不能倒推套到近年。",
        "url": "https://www.cc98.org/topic/5914186",
        "source": "CC98 回忆帖（2021级，2024-06）",
    },
    {
        "label": "八年制变体",
        "text": "2025年1月八年制卷原帖记：单选16×1、多选5×2、名解5×4、简答10×2、论述12×2、案例分析2题；题型比本科主流多论述，原帖未可靠说明总分，不要机械套用100分。2022年1月另一届八年制仍有判断题，单班特情不能当稳定主流。",
        "url": "https://www.cc98.org/topic/6088776",
        "source": "CC98 回忆帖（24–25秋冬八年制）",
    },
    {
        "label": "旧制与单班特情",
        "text": "2016–2020年若干年级曾考判断题、简答/问答4题或分值与题量不同的题型（如16级方向选择15×1、判断10×1、名解4×4、病例2题）。这些是旧制或单班特情，复习主线仍按近年五段式，并用病例分析练熟辨证论治。",
        "url": "https://www.cc98.org/topic/4950304",
        "source": "CC98 回忆帖（17级，2020-08）",
    },
    {
        "label": "近年高频方向",
        "text": "四气五味与药性理论、正治反治、痰饮/六淫、四君子汤/四物汤/大承气汤、宗气与正气、脾/肺/肝生理功能以及脾胃虚寒等反复出现。先背高频名解简答，再用病例题把证型—治法—方剂连起来。",
        "url": "https://www.cc98.org/topic/5383540",
        "source": "CC98 历年回忆汇总（2012–2025）",
    },
    {
        "label": "病例分析答题四步",
        "text": "通常先写中医病名及证型，再写辨证依据（病位、病性、主要症状舌脉），随后写治法、方剂与药物组成。2025年4月23级回忆帖载病案分值：临床诊断2＋病型2＋分析4＋治法2＋方药2，共12分；另一题可能问具体药物，不能只背方名。",
        "url": "https://www.cc98.org/topic/6167042",
        "source": "CC98 回忆帖（2023级，2025-04）",
    },
    {
        "label": "红字标注不是官方划重点",
        "text": "“资料标注考点”来自幕布纯背文档的整理者红字，不是任课老师官方划重点；它没有具体考期，不参与考频次数。答案仍以课程笔记为准，名解/方剂组成请以课堂与教材为准；本页互证整理也不是教务处或老师发布的官方标准答案。",
        "url": "https://www.cc98.org/topic/6221804",
        "source": "CC98 资料帖（整理者个人红字）",
    },
]

TOP_NOTE = (
    "本题库由 CC98 历年《中医学》考后回忆帖、历年题附件与资料帖整理，按考点合并去重；"
    "同一考期的多帖互证只计一次考频，附件标称年级不直接当作考试年份。"
    "答案优先依据用户的中医学课程笔记与已按笔记校订的原帖自答整理，不是教务处或任课老师发布的官方标准答案；"
    "“资料标注考点”的红字只是资料整理者标注，并非官方划重点。"
)


def build() -> dict:
    cards = compile_cards()
    mapping, multi, unmatched = map_items(cards)
    by_key = {c["key"]: c for c in cards}
    topic_by_id = {str(t["id"]): t for t in DATA["topics"]}
    items_by_topic: dict[str, list[dict]] = collections.defaultdict(list)
    for it in DATA["items"]:
        items_by_topic[str(it["topicId"])].append(it)

    card_terms: dict[str, set[str]] = collections.defaultdict(set)
    card_old_only_terms: dict[str, set[str]] = collections.defaultdict(set)
    card_has_purple: set[str] = set()
    for it in DATA["items"]:
        key = mapping.get(str(it["itemId"]))
        if not key:
            continue
        tid = str(it["topicId"])
        if it.get("isPurple"):
            card_has_purple.add(key)
        else:
            term = canonical_term(tid, it.get("examTerm", ""))
            if term is not None:
                card_terms[key].add(term)
            elif tid == "4862153":
                card_old_only_terms[key].add(old_term(it.get("examTerm", "")))

    # 仅见旧合辑、没有任何可确认考期的少数题（7道旧病例/基础题）仍为真实附件题：
    # 只取其附件段落标签，按1个独立场次计，不冒充具体年份，也不混入其他高频卡。
    for key, old_terms in card_old_only_terms.items():
        if not card_terms.get(key):
            card_terms[key] = set(old_terms)

    records = []
    for c in cards:
        key = c["key"]
        terms = sorted(card_terms.get(key, set()), key=TERM_ORDER.index)
        times = len(terms)
        kind = c["kind"]
        recent_bonus = 3 if any(t in RECENT_TERMS for t in terms) else 0
        weight = times * 10 + KIND_POINTS.get(kind, 2) + recent_bonus
        # 真实年份来源优先计入“考后回忆题”；只有红字标注而无具体考期的才是标注组。
        group = "考后回忆题" if terms else "资料标注考点"
        note = c.get("note", "") or ""
        if not terms and key in card_has_purple:
            prefix = "来源为6221804资料整理者标注的红字（非老师官方划重点，无具体考期）；"
            if prefix not in note:
                note = prefix + note
        d = {
            "key": key,
            "ch": c["ch"],
            "ref": c["ref"],
            "kind": kind,
            "group": group,
            "q": c["q"],
            "a": c["a"],
            "times": times,
            "weight": weight,
            "terms": terms,
            "hits": list(terms) if terms else ["资料标注"],
            "answerSource": "",  # 依映射结果填写
            "papers": [],      # 依映射结果填写
            "note": note,
            "verify": bool(c.get("verify", False)),
        }
        if c.get("choices"):
            d["choices"] = list(c["choices"])
        records.append(d)

    # 按权重降序、再以题型/原始键稳定排序，随后赋 p1..pN。
    records.sort(
        key=lambda d: (
            -d["weight"],
            -(d["times"]),
            KIND_ORDER.get(d["kind"], 99),
            -d["ch"],
            d["key"],
        )
    )
    for i, d in enumerate(records, 1):
        d["_id"] = f"p{i}"
    rec_by_key = {d["key"]: d for d in records}

    # 从入卡项目反推 papers 列表与答案来源。
    cards_by_key_per_paper: dict[str, list[str]] = collections.defaultdict(list)
    authored_keys: set[str] = set()
    for it in DATA["items"]:
        iid = str(it["itemId"])
        key = mapping.get(iid)
        if not key:
            continue
        tid = str(it["topicId"])
        if key not in cards_by_key_per_paper[tid]:
            cards_by_key_per_paper[tid].append(key)
        if not it.get("isPurple") and (it.get("aGiven") or "").strip():
            authored_keys.add(key)

    for d in records:
        key = d["key"]
        if d["times"] == 0:
            d["answerSource"] = (
                "资料整理红字标注 + 课程笔记校订（非官方划重点）"
                if key in card_has_purple
                else "据中医课程笔记整理"
            )
        elif key in authored_keys:
            d["answerSource"] = "原帖自答 + 课程笔记校订"
        else:
            d["answerSource"] = "据中医课程笔记整理（原帖未给答案）"
        if key in card_has_purple:
            d["answerSource"] += "；另见6221804资料整理红字（非老师官方划重点，不另计考期）"

    papers = []
    for tid in sorted(items_by_topic, key=lambda x: TERMS.get(x, "9999"), reverse=False):
        items = items_by_topic[tid]
        if not items:
            continue
        # 若某卡没有任何匹配项，将不会出现在paper，稍后由严格校验发现。
        paper_id = "T" + tid
        item_list = []
        for it in sorted(items, key=lambda x: int(x["itemId"])):
            key = mapping.get(str(it["itemId"]))
            if key:
                rec = rec_by_key[key]
                # 同一考帖可能有多楼/多题命中同一张卡，papers只保留唯一来源。
                if paper_id not in rec["papers"]:
                    rec["papers"].append(paper_id)
            item_list.append(
                {
                    "t": original_q(it),
                    "card": rec_by_key[key]["_id"] if key else "",
                }
            )
        papers.append(
            {
                "id": paper_id,
                "tid": tid,
                "title": TITLES.get(tid, topic_by_id[tid].get("title", f"主题 {tid}")),
                "term": PAPER_TERMS.get(tid, TERMS.get(tid, "资料标注")),
                "group": "资料标注考点" if tid == "6221804" else "考后回忆题",
                "url": f"https://www.cc98.org/topic/{tid}",
                "note": PAPER_NOTES.get(tid, ""),
                "items": item_list,
            }
        )

    # paper.items 的 card 已引用 _id；移除内部字段并固定顶层顺序。
    cards_out = []
    for d in records:
        out = {
            "id": d["_id"],
            "ch": d["ch"],
            "ref": d["ref"],
            "kind": d["kind"],
            "group": d["group"],
            "q": d["q"],
            "a": d["a"],
            "times": d["times"],
            "weight": d["weight"],
            "terms": d["terms"],
            "hits": d["hits"],
            "answerSource": d["answerSource"],
            "papers": sorted(d["papers"], key=lambda p: next(i for i, pp in enumerate(papers) if pp["id"] == p)),
            "note": d["note"],
            "verify": d["verify"],
        }
        if "choices" in d:
            out["choices"] = d["choices"]
        cards_out.append(out)

    result = {
        "note": TOP_NOTE,
        "groups": GROUPS,
        "examInfo": EXAM_INFO,
        "papers": papers,
        "cards": cards_out,
    }
    # 为 --audit 返回诊断数据但不写入 JSON。
    result["_audit"] = {
        "multi": multi,
        "unmatched": [str(x["itemId"]) for x in unmatched],
        "cards_without_items": [d["_id"] + ":" + d["key"] for d in records if not d["papers"]],
    }
    return result


def validate(result: dict) -> None:
    content = json.loads(CONTENT.read_text())
    ch_refs = {ch["n"]: {n["id"] for n in ch["notes"]} for ch in content["chapters"]}
    cards = result["cards"]
    papers = result["papers"]
    ids = [c["id"] for c in cards]
    assert len(ids) == len(set(ids)), "卡片 id 不唯一"
    pids = {p["id"] for p in papers}
    assert len(pids) == len(papers), "paper id 不唯一"
    for c in cards:
        assert re.fullmatch(r"p\d+", c["id"]), f"id 非法：{c['id']}"
        assert type(c["ch"]) is int and c["ch"] in ch_refs, f"ch 非法：{c['id']}"
        assert c["ref"] in ch_refs[c["ch"]], f"ref 不在本章：{c['id']} {c['ch']} {c['ref']}"
        assert c["group"] in result["groups"], f"group 非法：{c['id']}"
        assert c["kind"] and c["q"] and c["a"] and c["answerSource"]
        assert type(c["times"]) is int and c["times"] >= 0
        assert type(c["weight"]) in (int, float)
        assert len(c["terms"]) == c["times"]
        assert c["terms"] == c["terms"] and len(c["terms"]) == len(set(c["terms"]))
        assert len(c["hits"]) == c["times"] if c["times"] else c["hits"] == ["资料标注"]
        assert c["papers"] and all(x in pids for x in c["papers"]), f"卡片 papers 无效：{c['id']}"
        assert type(c["verify"]) is bool
        if "choices" in c:
            chs = c["choices"]
            assert len(chs) == 3 and all(isinstance(x, str) and x.strip() for x in chs), f"choices 不合规：{c['id']}"
            assert len(set(chs)) == 3, f"choices 重复：{c['id']}"
    for p in papers:
        assert p["group"] in result["groups"]
        assert p["url"].startswith("https://www.cc98.org/topic/")
        assert p["items"], f"空 paper：{p['id']}"
        for it in p["items"]:
            assert isinstance(it["t"], str) and it["t"].strip()
            if it["card"]:
                assert it["card"] in ids, f"paper item 指向不存在卡：{p['id']} {it['card']}"
    assert result["groups"] == ["考后回忆题", "资料标注考点"]
    assert len(result["examInfo"]) in (4, 5, 6)
    # 硬性纠错：四君子汤不能出现“干姜”。
    sjz = next(c for c in cards if "四君子汤" in c["q"] and c["kind"] == "简答")
    assert "人参、白术、茯苓、炙甘草" in sjz["a"]
    assert "干姜" not in sjz["a"]
    assert "干姜" in sjz["note"] and "更正" in sjz["note"]
    # 附件标称年级不等于考试年份：4541522与4407864 使用同一考期标签。
    p454 = next(p for p in papers if p["tid"] == "4541522")
    p440 = next(p for p in papers if p["tid"] == "4407864")
    assert "2014年7月" in p454["term"] and "2014年7月" in p440["term"]
    # 红字资料绝不能说成老师官方划重点；只检查资料组论文/卡片说明有没有误写肯定表述。
    for p in papers:
        if p["tid"] == "6221804":
            assert p["group"] == "资料标注考点"
            assert "不是老师官方划重点" in p["note"]
    for c in cards:
        if c["group"] == "资料标注考点":
            assert c["times"] == 0
            assert "官方划重点" in c["answerSource"] or "非官方" in c["answerSource"]
            assert "老师官方" not in c["note"] or "不是" in c["note"]


def print_stats(result: dict, audit: bool = False) -> None:
    cards = result["cards"]
    print("总卡片数:", len(cards))
    print("按 group:", dict(collections.Counter(c["group"] for c in cards)))
    print("times>=2:", sum(c["times"] >= 2 for c in cards))
    print("名解题:", sum(c["kind"] == "名解" for c in cards))
    print("简答题:", sum(c["kind"] == "简答" for c in cards))
    print("病例分析:", sum(c["kind"] == "病例" for c in cards))
    print("选择题:", sum(c["kind"] in ("单选", "多选") for c in cards))
    print("papers:", len(result["papers"]))
    print("独立考期数:", len(set(t for c in cards for t in c["terms"])))
    if audit:
        a = result["_audit"]
        print("未入卡items:", len(a["unmatched"]))
        print("无原题对应cards:", a["cards_without_items"])
        print("多重匹配items:", len(a["multi"]))
        # 打印未匹配和多重匹配的明细，便于调正则而非改原始数据。
        byid = {str(x["itemId"]): x for x in DATA["items"]}
        for iid in a["unmatched"]:
            it = byid[iid]
            print("  未配:", iid, it["topicId"], it["kind"], it["q"][:100])
        for iid, hits in a["multi"].items():
            it = byid[iid]
            print("  多配:", iid, it["q"][:100], "=>", hits[:6])
        print("最高频卡:")
        for c in cards[:15]:
            print(f"  {c['id']} t={c['times']} w={c['weight']} {c['kind']} {c['q'][:55]}")


def main() -> int:
    result = build()
    audit = "--audit" in sys.argv
    if audit:
        print_stats(result, audit=True)
        return 0
    validate(result)
    result.pop("_audit", None)
    if not any(c["group"] == "资料标注考点" for c in result["cards"]):
        result["groups"] = [g for g in result["groups"] if g == "考后回忆题"]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print_stats(result)
    print("已写出:", OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
