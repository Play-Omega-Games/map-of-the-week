#!/usr/bin/env python3
"""Live checks for Map of the Week (loc.gov can be slow or briefly refuse; every request retries before failing).

1. Each map's Library of Congress item record (JSON): still no Rights Advisory, and the rights statement in the plan
   is still on the record.
2. Each map's IIIF image URL returns a JPEG.
3. Each then-and-now source URL returns 200 and still contains every check phrase.
4. Next shelf links return 200.
--raw: also confirm the plan at the raw GitHub URL the bot loads equals plans/maps.json (after the repo is pushed).
Writes link-report.json. Run from the repo root: python3 scripts/check_links.py [--raw]
"""
import html, json, os, re, sys, time, urllib.request, urllib.error
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = "https://raw.githubusercontent.com/Play-Omega-Games/map-of-the-week/main/plans/maps.json"
UAS = ["Mozilla/5.0 (X11; Linux x86_64; rv:132.0) Gecko/20100101 Firefox/132.0",
       "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"]


def get(url, tries=4, timeout=120):
    last = None
    for i in range(tries):
        for ua in UAS:
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": ua}), timeout=timeout) as r:
                    return r.status, r.headers.get("Content-Type", ""), r.read()
            except urllib.error.HTTPError as e:
                last = e.code
                if e.code == 404:
                    return 404, "", b""
            except Exception as e:
                last = str(e)[:80]
        time.sleep(8 * (i + 1))
    return last, "", b""


def text(b):
    t = b.decode("utf-8", "ignore")
    t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", t, flags=re.S)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    t = t.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    return re.sub(r"\s+", " ", t)


plan = json.load(open(os.path.join(ROOT, "plans", "maps.json"), encoding="utf-8"))
bad, lines, cache = [], [], {}
for m in plan["maps"]:
    i = m["id"]
    st, _, b = get("https://www.loc.gov/item/%s/?fo=json" % m["loc_id"])
    if st != 200:
        bad.append("%s record %s" % (i, st)); lines.append("BAD %s record %s" % (i, st)); continue
    it = json.loads(b)["item"]
    cache[m["loc_id"]] = it
    rights = text((" ".join(it["rights"]) if isinstance(it.get("rights"), list) else it.get("rights") or "").encode())
    ok = not it.get("rights_advisory") and m["rights"]["statement"] in rights
    (lines.append if ok else bad.append)(("OK  %s rights: no Rights Advisory; statement present" if ok else "%s rights changed or advisory present") % i)
    st, ct, b = get(m["image_url"])
    ok = st == 200 and ct.startswith("image/") and len(b) > 20000
    (lines.append if ok else bad.append)(("OK  %s image %d KB" % (i, len(b) // 1024)) if ok else "%s image %s %s %d" % (i, st, ct, len(b)))

srcs = {}
for m in plan["maps"]:
    srcs.setdefault(m["then_now"]["source_url"], set()).update(m["then_now"]["check"])
for u, checks in srcs.items():
    lid = re.match(r"https://www\.loc\.gov/item/([\w-]+)/$", u)
    if lid:
        it = cache.get(lid.group(1))
        if it is None:
            st, _, b = get("https://www.loc.gov/item/%s/?fo=json" % lid.group(1))
            it = json.loads(b)["item"] if st == 200 else None
        t = text(json.dumps([it.get("summary"), it.get("notes"), it.get("description")], ensure_ascii=False).encode()) if it else ""
        st = 200 if it else "fail"
    else:
        st, _, b = get(u)
        t = text(b)
    miss = [c for c in checks if c.replace("\u2019", "'") not in t]
    if st == 200 and not miss:
        lines.append("OK  source %s (%s)" % (u, "; ".join(sorted(checks))))
    else:
        bad.append("source %s status %s missing %s" % (u, st, miss)); lines.append("BAD source %s %s %s" % (u, st, miss))

for p in plan["meta"]["next_shelf"]["picks"]:
    st, _, _ = get(p["url"])
    (lines.append if st == 200 else bad.append)(("OK  next shelf %s" if st == 200 else "next shelf %s " + str(st)) % p["url"])

if "--raw" in sys.argv:
    st, _, b = get(RAW, tries=2)
    same = st == 200 and json.loads(b) == plan
    (lines.append if same else bad.append)(("OK  raw plan matches" if same else "raw plan %s (not pushed yet, or differs)" % st))

for l in lines:
    print(l)
for x in bad:
    print("FAIL", x)
json.dump({"checked": time.strftime("%Y-%m-%d %H:%M %Z"), "ok": len(lines), "bad": bad, "lines": lines}, open(os.path.join(ROOT, "link-report.json"), "w"), indent=1)
print("%d OK, %d failed" % (sum(l.startswith("OK") for l in lines), len(bad)))
sys.exit(1 if bad else 0)
