#!/usr/bin/env python3
"""Offline checks for plans/maps.json (Map of the Week). Run from the repo root: python3 tests/test_plan.py"""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
plan = json.load(open(os.path.join(ROOT, "plans", "maps.json"), encoding="utf-8"))
res = []
def check(name, ok, info=""):
    res.append((name, bool(ok), info))

RIGHTS_OK = ("free to use and reuse", "in the public domain", "unaware of any copyright or other restrictions")
meta, maps = plan["meta"], plan["maps"]
check("24 maps", len(maps) == 24, len(maps))
check("meta weeks matches", meta["weeks"] == len(maps))
for k in ("us", "world", "cities"):
    check("8 maps in theme " + k, sum(m["theme"] == k for m in maps) == 8)
check("ids unique and in order", [m["id"] for m in maps] == ["motw-%02d" % i for i in range(1, 25)])
check("LoC ids unique", len({m["loc_id"] for m in maps}) == 24)
check("mixed order rotates us, world, cities", [m["theme"] for m in maps[:6]] == ["us", "world", "cities"] * 2)
check("contact line", meta["contact"] == "Questions or ideas? Contact Omega Games at john@playomega.games.")
check("length modes", meta["length"]["quick"]["find_its"] == 3 and meta["length"]["full"]["find_its"] == 5)
for p in meta["next_shelf"]["picks"]:
    check("next shelf link " + p["name"], p["url"].startswith("https://x.ai/bot/"))

blob = json.dumps(plan, ensure_ascii=False)
check("no em dashes or en dashes anywhere", "\u2014" not in blob and "\u2013" not in blob)
check("no email other than the contact", {e.rstrip(".") for e in re.findall(r"[\w.+-]+@[\w-]+\.[\w.]+", blob)} == {"john@playomega.games"})
check("no secrets", not re.search(r"(api[_-]?key|token|secret|password|ghp_|sk-[A-Za-z0-9])", blob, re.I))

for m in maps:
    i = m["id"]
    rec = json.load(open(os.path.join(ROOT, "data", "items", m["loc_id"] + ".json"), encoding="utf-8"))["item"]
    years = [int(y) for y in re.findall(r"\d{4}", m["year"])]
    check(i + " made before 1931", years and max(years) < 1931, m["year"])
    check(i + " no Rights Advisory on the saved record", not rec.get("rights_advisory"))
    check(i + " rights statement is free to use or public domain", any(s in m["rights"]["statement"] for s in RIGHTS_OK), m["rights"]["statement"][:60])
    check(i + " rights statement is on the saved record", m["rights"]["statement"][:60] in re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", " ".join(rec["rights"]) if isinstance(rec["rights"], list) else rec["rights"])))
    check(i + " item URL is loc.gov", m["item_url"].startswith("https://www.loc.gov/"))
    check(i + " image is a LoC IIIF URL", m["image_url"].startswith("https://tile.loc.gov/image-services/iiif/") and m["image_url"].endswith("/default.jpg"))
    check(i + " intro and maker", len(m["intro"]) > 40 and m["maker"])
    check(i + " five find-its with hints", len(m["find_its"]) == 5 and all(f["find"] and len(f["hint"]) > 8 for f in m["find_its"]))
    check(i + " a challenge with a hint", m["challenge"]["find"] and len(m["challenge"]["hint"]) > 8)
    s = m["skills"]
    check(i + " skills question has 3 choices with the answer among them", len(s["choices"]) == 3 and s["answer"] in s["choices"] and len(set(s["choices"])) == 3, s["answer"])
    check(i + " skill buttons short enough for a card", all(len(c) <= 50 for c in s["choices"]), max(len(c) for c in s["choices"]))
    check(i + " skill name and why", s["skill"] and len(s["why"]) > 20)
    t = m["then_now"]
    check(i + " then-and-now note with a source URL and check phrase", t["then"] and t["now"] and t["source_url"].startswith("https://") and t["check"])
    if m["then_now"]["source_url"].startswith("https://www.loc.gov/item/" + m["loc_id"]):
        text = " ".join(rec.get("summary") or []) + " " + " ".join(rec.get("notes") or [])
        check(i + " record-based facts appear on the saved record", all(c in text for c in t["check"]), t["check"])
    for f in m["find_its"] + [m["challenge"]]:
        if f.get("place"):
            check(i + " place name is short: " + f["place"], len(f["place"]) <= 45)

fails = [r for r in res if not r[1]]
for r in fails:
    print("FAIL", r[0], r[2])
print("%d of %d checks passed" % (len(res) - len(fails), len(res)))
sys.exit(1 if fails else 0)
