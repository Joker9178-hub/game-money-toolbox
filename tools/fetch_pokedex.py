#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""fetch_pokedex.py — 抓取 PokéAPI 1–1025 的宝可梦基础数据、物种信息与进化链，
生成 tools/poke_raw.json（供 merge_data.py 合并）。

用法：
  python3 fetch_pokedex.py [批大小]

参数：
  批大小（可选，默认 25）：每批抓取多少只宝可梦。

说明：
  - 支持断点续传：已存在于 tools/poke_raw.json 中的宝可梦会跳过。
  - 每批结束时落盘，中断后可重新运行继续。
  - 请求失败自动重试（最多 3 次），并等待后继续。
  - 进化链按链 ID 去重抓取。
"""
import json
import os
import sys
import time
import urllib.request

API = "https://pokeapi.co/api/v2"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "poke_raw.json")
BATCH = int(sys.argv[1]) if len(sys.argv) > 1 else 25
MAX_ID = 1025


def load():
    if os.path.exists(OUT):
        try:
            with open(OUT, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"pokes": {}, "chains": {}}


def save(data):
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)


def get(path, retries=3):
    url = API + path
    for i in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "pokedex-builder/1.0"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:
            print("  retry %d/%d: %s (%s)" % (i + 1, retries, url, e))
            time.sleep(2 + i * 2)
    return None


def main():
    data = load()
    done = set(int(k) for k in data["pokes"].keys())
    todo = [i for i in range(1, MAX_ID + 1) if i not in done]
    print("已有 %d，待抓 %d，批大小 %d" % (len(done), len(todo), BATCH))

    for idx in range(0, len(todo), BATCH):
        batch = todo[idx:idx + BATCH]
        for i in batch:
            p = get("/pokemon/%d" % i)
            if p is None:
                print("!! 宝可梦 %d 抓取失败，跳过（下次运行会重试）" % i)
                continue
            sp = get("/pokemon-species/%d" % i)
            if sp is None:
                sp = {"id": i, "names": []}
            data["pokes"][str(i)] = {
                "id": p.get("id"),
                "name": p.get("name"),
                "types": [t["type"]["name"] for t in p.get("types", [])],
                "height": p.get("height"),
                "weight": p.get("weight"),
                "base_experience": p.get("base_experience"),
                "stats": {s["stat"]["name"]: s["base_stat"] for s in p.get("stats", [])},
                "abilities": [a["ability"]["name"] for a in p.get("abilities", [])],
                "names": sp.get("names", []),
                "genera": sp.get("genera", []),
                "evolution_chain": (sp.get("evolution_chain") or {}).get("url"),
                "capture_rate": sp.get("capture_rate"),
                "is_legendary": sp.get("is_legendary"),
                "is_mythical": sp.get("is_mythical"),
            }
            chain_url = data["pokes"][str(i)].get("evolution_chain")
            if chain_url:
                chain_id = chain_url.rstrip("/").split("/")[-1]
                if chain_id not in data["chains"]:
                    c = get("/evolution-chain/%s" % chain_id)
                    if c is not None:
                        data["chains"][chain_id] = c
            print("%d/1025 done" % i)
        save(data)
        print("== 批次落盘：%d/%d ==" % (idx + len(batch), len(todo)))

    print("全部完成：宝可梦 %d，进化链 %d" % (len(data["pokes"]), len(data["chains"])))


if __name__ == "__main__":
    main()
