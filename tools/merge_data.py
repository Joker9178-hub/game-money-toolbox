#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""merge_data.py — 合并数据源，生成单文件应用 game-money-toolbox.html。

数据源（均放在 tools/ 目录）：
  - poke_raw.json   ：fetch_pokedex.py 抓取的 PokéAPI 原始数据
  - purukitto.json  ：Purukitto/pokemon-data.json（1–898 中文名）
  - galar.html      ：Serebii 伽勒尔图鉴页（解析剑盾本体图鉴 400 只）
  - parts/          ：页面四段源码（p1–p4）

输出：
  - game-money-toolbox.html（项目根目录，最终单文件应用）

用法：
  python3 merge_data.py
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(ROOT, "tools")
PARTS = os.path.join(ROOT, "parts")
OUT = os.path.join(ROOT, "game-money-toolbox.html")

# Serebii 链接 slug 修正表（撇号/点号/冒号特殊写法）
SLUG_FIX = {
    "farfetch'd": "farfetchd",
    "sirfetch'd": "sirfetchd",
    "mimejr.": "mimejr",
    "mr.mime": "mrmime",
    "mr.rime": "mrrime",
    "type:null": "typenull",
}

# 899–1025 中文名手写映射（Purukitto 数据到 898 为止）
ZH2 = {
    "grookey": "敲音猴", "thwackey": "啪咚猴", "rillaboom": "轰擂金刚猩",
    "scorbunny": "炎兔儿", "raboot": "腾蹴小将", "cinderace": "闪焰王牌",
    "sobble": "泪眼蜥", "drizzile": "变涩蜥", "inteleon": "千面避役",
    "skwovet": "贪心栗鼠", "greedent": "藏饱栗鼠",
    "rookidee": "稚山雀", "corvisquire": "蓝鸦", "corviknight": "钢铠鸦",
    "blipbug": "索侦虫", "dottler": "天罩虫", "orbeetle": "以欧路普",
    "gossifleur": "幼棉棉", "eldegoss": "白蓬蓬",
    "chewtle": "咬咬龟", "drednaw": "暴噬龟",
    "yamper": "来电汪", "boltund": "逐电犬",
    "rolycoly": "小炭仔", "carkol": "大炭车", "coalossal": "巨炭山",
    "silicobra": "沙包蛇", "sandaconda": "沙螺蟒",
    "toxel": "毒电婴", "toxtricity": "颤弦蝾螈",
    "sizzlipede": "烧火蚣", "centiskorch": "焚焰蚣",
    "clobbopus": "拳拳蛸", "grapploct": "八爪武师",
    "snom": "雪吞虫", "frosmoth": "雪绒蛾",
    "barraskewda": "刺梭鱼", "arrokuda": "戽斗尖梭",
    "perrserker": "喵头目", "sirfetchd": "葱游兵", "mrrime": "踏冰人偶", "cursola": "魔灵珊瑚",
    "impidimp": "捣蛋小妖", "morgrem": "诈唬魔", "grimmsnarl": "长毛巨魔",
    "hatenna": "迷布莉姆", "hattrem": "提布莉姆", "hatterene": "布莉姆温",
    "indeedee": "爱管侍", "milcery": "小仙奶", "alcremie": "霜奶仙",
    "falinks": "列阵兵", "pincurchin": "啪嚓海胆",
    "sinistea": "来悲茶", "polteageist": "怖思壶",
    "stonjourner": "巨石丁", "eiscue": "冰砌鹅", "morpeko": "莫鲁贝可",
    "cufant": "铜象", "copperajah": "大王铜象",
    "dreepy": "多龙梅西亚", "drakloak": "多龙奇", "dragapult": "多龙巴鲁托",
    "zacian": "苍响", "zamazenta": "藏玛然特", "eternatus": "无极汰那",
    "kubfu": "熊徒弟", "urshifu": "武道熊师", "zarude": "萨戮德",
    "regieleki": "雷吉艾勒奇", "regidrago": "雷吉铎拉戈",
    "glastrier": "雪暴马", "spectrier": "灵幽马", "calyrex": "蕾冠王",
    "sprigatito": "新叶喵", "floragato": "蒂蕾喵", "meowscarada": "魔幻假面喵",
    "fuecoco": "呆火鳄", "crocalor": "炙烫鳄", "skeledirge": "骨纹巨声鳄",
    "quaxly": "润水鸭", "quaxwell": "涌跃鸭", "quaquaval": "狂欢浪舞鸭",
    "lechonk": "爱吃豚", "oinkologne": "飘香豚",
    "dudunsparce": "土龙节节",
    "pawmi": "布拨", "pawmo": "布土拨", "pawmot": "巴布土拨",
    "tandemaus": "一对鼠", "maushold": "一家鼠",
    "fidough": "狗仔包", "dachsbun": "麻花犬",
    "smoliv": "迷你芙", "dolliv": "奥利纽", "arboliva": "奥利瓦",
    "nacli": "盐石宝", "naclstack": "盐石垒", "garganacl": "盐石巨灵",
    "nymble": "豆蟋蟀", "lokix": "烈腿蝗",
    "rellor": "虫滚泥", "rabsca": "虫甲圣",
    "tarountula": "团珠蛛", "spidops": "操陷蛛",
    "wiglett": "海地鼠", "wugtrio": "三海地鼠",
    "bombirdier": "下石鸟",
    "cyclizar": "摩托蜥",
    "capsakid": "热辣娃", "scovillain": "狠辣椒",
    "bramblin": "纳噬草", "brambleghast": "怖纳噬草",
    "flittle": "飘飘雏", "espathra": "超能艳鸵",
    "gimmighoul": "索财灵", "gholdengo": "赛富豪",
    "klawf": "毛崖蟹", "cetoddle": "走鲸", "cetitan": "浩大鲸",
    "veluza": "轻身鳕", "dondozo": "吃吼霸", "tatsugiri": "米立龙",
    "great-tusk": "雄伟牙", "scream-tail": "吼叫尾", "brute-bonnet": "猛恶菇", "flutter-mane": "振翼发",
    "slither-wing": "爬地翅", "sandy-shocks": "沙铁皮",
    "iron-treads": "铁辙迹", "iron-bundle": "铁包袱", "iron-hands": "铁臂膀", "iron-jugulis": "铁脖颈",
    "iron-moth": "铁毒蛾", "iron-thorns": "铁荆棘", "iron-valiant": "铁武者",
    "roaring-moon": "轰鸣月",
    "ting-lu": "古鼎鹿", "chien-pao": "古剑豹", "wo-chien": "古简蜗", "chi-yu": "古玉鱼",
    "koraidon": "故勒顿", "miraidon": "密勒顿",
    "tinkatink": "小锻匠", "tinkatuff": "巧锻匠", "tinkaton": "巨锻匠",
    "frigibax": "凉脊龙", "arctibax": "冻脊龙", "baxcalibur": "戟脊龙",
    "annihilape": "弃世猴", "finizen": "波普海豚", "palafin": "海豚侠",
    "orthworm": "拖拖蚓", "toedscool": "原野水母", "toedscruel": "陆地水母",
    "shroodle": "滋汁鼹", "grafaiai": "涂标客",
    "varoom": "噗隆隆", "revavroom": "普隆隆姆",
    "kingambit": "仆刀将军", "dipplin": "蜜集大蛇", "poltchageist": "斯魔茶", "sinistcha": "来悲粗茶",
    "okidogi": "够赞狗", "munkidori": "愿增猿", "fezandipiti": "吉雉鸡",
    "ogerpon": "厄诡椪", "archaludon": "铝钢桥龙", "hydrapple": "蜜集大蛇",
    "gouging-fire": "破空焰", "raging-bolt": "猛雷鼓", "iron-boulder": "铁磐岩", "iron-crown": "铁头壳",
    "terapagos": "太乐巴戈斯", "pecharunt": "桃歹郎",
    "walking-wake": "波荡水", "iron-leaves": "铁斑叶",
}

ITEM_ZH = {
    "thunder-stone": "雷之石", "fire-stone": "火之石", "water-stone": "水之石",
    "leaf-stone": "叶之石", "moon-stone": "月之石", "sun-stone": "日之石",
    "shiny-stone": "光之石", "dusk-stone": "暗之石", "dawn-stone": "觉醒之石",
    "ice-stone": "冰之石", "oval-stone": "浑圆之石",
    "tart-apple": "酸酸苹果", "sweet-apple": "甜甜苹果",
    "cracked-pot": "破裂的茶壶", "chipped-pot": "缺损的茶壶",
    "galarica-cuff": "伽勒豆蔻手环", "galarica-wreath": "伽勒豆蔻花圈",
    "linking-cord": "联系绳", "black-augurite": "黑奇石",
}

VER = {
    "sword": "剑", "shield": "盾",
    "scarlet": "朱", "violet": "紫",
    "legends-arceus": "传说 阿尔宙斯",
    "brilliant-diamond": "晶灿钻石", "shining-pearl": "明亮珍珠",
    "lets-go-pikachu": "去吧 皮卡丘", "lets-go-eevee": "去吧 伊布",
    "diamond": "钻石", "pearl": "珍珠", "platinum": "白金",
    "red": "红", "blue": "蓝", "yellow": "黄",
    "gold": "金", "silver": "银", "crystal": "水晶",
    "ruby": "红宝石", "sapphire": "蓝宝石", "emerald": "绿宝石",
    "firered": "火红", "leafgreen": "叶绿",
    "heartgold": "心金", "soulsilver": "魂银",
    "black": "黑", "white": "白", "black-2": "黑2", "white-2": "白2",
    "x": "X", "y": "Y",
    "omega-ruby": "欧米伽红宝石", "alpha-sapphire": "阿尔法蓝宝石",
    "sun": "太阳", "moon": "月亮",
    "ultra-sun": "究极之日", "ultra-moon": "究极之月",
}


def load_json(p):
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


def zh_map(purukitto):
    m = {}
    for row in purukitto:
        nid = row.get("id")
        nm = row.get("name") or {}
        zh = nm.get("zh-Hans") or nm.get("zh-Hant")
        if nid and zh:
            m[int(nid)] = zh
    return m


def gen_range(gid):
    if gid <= 151:
        return "第一世代"
    if gid <= 251:
        return "第二世代"
    if gid <= 386:
        return "第三世代"
    if gid <= 493:
        return "第四世代"
    if gid <= 649:
        return "第五世代"
    if gid <= 721:
        return "第六世代"
    if gid <= 809:
        return "第七世代"
    if gid <= 905:
        return "第八世代"
    return "第九世代"


def walk_chain(chain, acc):
    """把进化链展开成 (species_name, trigger_text) 列表。"""
    acc.append(chain["species"]["name"])
    for evo in chain.get("evolves_to", []):
        walk_chain(evo, acc)
    return acc


def build_evoline(chain_id, chains, zhmap):
    """生成中文进化串，如：小火龙 → 火恐龙 → 喷火龙"""
    c = chains.get(str(chain_id))
    if not c:
        return ""
    chain = c.get("chain")
    if not chain:
        return ""
    names = []
    walk_chain(chain, names)
    zhs = []
    for n in names:
        z = ""
        for pid, zh in zhmap.items():
            pass
        zhs.append(n)
    # 用英文名到中文名的全局映射
    out = []
    for n in names:
        out.append(zhmap.get(en2id(n), n))
    return " → ".join(out)


def en2id(name):
    """英文名→全国图鉴 id（利用 poke_raw 的 name 字段）。"""
    return EN2ID.get(name, 0)


def parse_galar(path):
    """解析 Serebii 伽勒尔图鉴页，返回 {英文名: 伽勒尔编号}。"""
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        html = f.read()
    result = {}
    # 正则匹配每行：/pokedex-swsh/<slug>/ 后面跟图片，图片上方带编号
    pattern = re.compile(r'pokedex-swsh/([a-z0-9\'.\-:]+)/"><img src="[^"]+"')
    pos = 0
    for m in pattern.finditer(html):
        slug = m.group(1)
        name = slug
        for k, v in SLUG_FIX.items():
            if slug == v:
                name = k
                break
        if name not in result:
            result[name] = len(result) + 1
    return result


def main():
    raw = load_json(os.path.join(TOOLS, "poke_raw.json"))
    puru = load_json(os.path.join(TOOLS, "purukitto.json"))
    zhmap = zh_map(puru)
    # 899+ 手写中文名
    for en, zh in ZH2.items():
        for pid, p in raw["pokes"].items():
            if p.get("name") == en:
                zhmap[int(pid)] = zh
    # 建立英文名→id 映射
    global EN2ID
    EN2ID = {}
    for pid, p in raw["pokes"].items():
        EN2ID[p.get("name")] = int(pid)

    galar = parse_galar(os.path.join(TOOLS, "galar.html"))
    print("伽勒尔图鉴解析：%d 只" % len(galar))

    out = []
    for i in range(1, 1026):
        p = raw["pokes"].get(str(i))
        if not p:
            continue
        zh = zhmap.get(i, p.get("name"))
        types = p.get("types", [])
        tzh = []
        T2Z = {"normal": "普通", "fire": "火", "water": "水", "electric": "电", "grass": "草",
               "ice": "冰", "fighting": "格斗", "poison": "毒", "ground": "地面", "flying": "飞行",
               "psychic": "超能力", "bug": "虫", "rock": "岩石", "ghost": "幽灵", "dragon": "龙",
               "dark": "恶", "steel": "钢", "fairy": "妖精"}
        for t in types:
            tzh.append(T2Z.get(t, t))
        galarno = galar.get(p.get("name"), 0)
        hasgalar = galarno > 0
        # 剑盾获取方式（简化规则：本体图鉴内 + 非特殊形态）
        how = ""
        if hasgalar:
            how = "野外/进化/交换可获得（本体图鉴成员）"
        else:
            how = "不在剑盾本体图鉴（需 DLC 或 HOME 转入规则）"
        stats = p.get("stats", {})
        chain_id = ""
        ec = p.get("evolution_chain") or ""
        if ec:
            chain_id = ec.rstrip("/").split("/")[-1]
        evoline = build_evoline(chain_id, raw["chains"], zhmap)
        # 进化串英文→中文
        if evoline:
            parts = evoline.split(" → ")
            zparts = []
            for n in parts:
                zparts.append(zhmap.get(en2id(n), n))
            evoline = " → ".join(zparts)
        out.append({
            "id": i,
            "en": p.get("name"),
            "zh": zh,
            "types": tzh,
            "gen": gen_range(i),
            "stats": {
                "hp": stats.get("hp"),
                "attack": stats.get("attack"),
                "defense": stats.get("defense"),
                "special-attack": stats.get("special-attack"),
                "special-defense": stats.get("special-defense"),
                "speed": stats.get("speed"),
            },
            "galarno": galarno,
            "hasgalar": hasgalar,
            "how": how,
            "evoline": evoline,
        })
    print("宝可梦数据：%d 条，其中剑盾可获 %d" % (len(out), sum(1 for x in out if x["hasgalar"])))

    p1 = open(os.path.join(PARTS, "p1.html"), "r", encoding="utf-8").read()
    p2 = open(os.path.join(PARTS, "p2.html"), "r", encoding="utf-8").read()
    p3 = open(os.path.join(PARTS, "p3.html"), "r", encoding="utf-8").read()
    p4 = open(os.path.join(PARTS, "p4.html"), "r", encoding="utf-8").read()
    data_js = "<script>window.POKEDEX_DATA=" + json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "</script>"
    html = p1 + p2 + p3 + data_js + p4
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(html)
    print("输出：%s（%d 字节）" % (OUT, os.path.getsize(OUT)))


if __name__ == "__main__":
    main()
