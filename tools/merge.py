#!/usr/bin/env python3
"""Build site/data.js from the JSON files in data/.

  python3 tools/merge.py        run by tools/build.py, which also checks what it prints

The files in data/ are never changed. Problems are printed as warnings, and tools/gates.py stops the build on any that nobody
has accepted. docs/data-format.md describes the files.
"""
import datetime, glob, json, os, re, sys, unicodedata
import config, stamps

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA, SITE = (os.path.join(BASE, d) for d in ("data", "site"))
CONFIG = config.load()
ROOT = CONFIG["centre"]
try:
    from PIL import Image, ImageOps
    Image.MAX_IMAGE_PIXELS = None
except ImportError:
    Image = None

warnings = []


def warn(msg):
    warnings.append(msg)


def load(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        warn(f"could not read {os.path.basename(path)}: {e}")
        return None


def as_list(data, key):
    """Accept a plain list, {"people": [...]}, or {id: record}."""
    if data is None:
        return []
    if isinstance(data, list):
        return [x for x in data if isinstance(x, dict)]
    if isinstance(data.get(key), list):
        return [x for x in data[key] if isinstance(x, dict)]
    if data and all(isinstance(v, dict) for v in data.values()):
        return [dict(v, id=v.get("id", k)) for k, v in data.items()]
    lists = [v for v in data.values() if isinstance(v, list)]
    return [x for x in lists[0] if isinstance(x, dict)] if len(lists) == 1 else []


def files(*patterns):
    out = []
    for p in patterns:
        out += [f for f in sorted(glob.glob(os.path.join(DATA, p))) if f not in out]
    return out


def collect(label, *patterns):
    """Records from every matching file, for example people.json and then people-*.json."""
    recs, seen = [], {}
    for path in files(*(patterns or (f"{label}.json", f"{label}-*.json"))):
        name = os.path.basename(path)
        for r in as_list(load(path), label):
            rid = r.get("id")
            if not rid:
                warn(f"{name}: {label} record without an id skipped ({str(r)[:70]})")
            elif rid in seen:
                extra = ""
                if label == "people":
                    kept = next(x for x in recs if x["id"] == rid)
                    gains = [f"{k}={r[k]}" for k in ("father", "mother") if r.get(k) and not kept.get(k)]
                    extra = f"; the skipped copy has {', '.join(gains)}" if gains else ""
                if label != "sources" or r != next(x for x in recs if x["id"] == rid):
                    warn(f"{label} id clash: {rid} in {name} skipped, kept the one from {seen[rid]}{extra}")
            else:
                seen[rid] = name
                recs.append(r)
    return recs


def ids(people):
    return {p["id"]: p for p in people}


def fact(v):
    if isinstance(v, str):
        return {"date": v, "place": ""}
    v = dict(v or {})
    v["date"], v["place"] = str(v.get("date") or ""), v.get("place") or ""
    return v


# data/highlights.json: [{"story": id, "hook": headline, "tag": one of these}, ...], best first
TAGS = ("Mysteries", "Journeys", "War and service", "Work and trade", "Love and loss", "Faith", "Sport", "Firsts")


def add_highlights(stories):
    """Put feature (rank, 1 is best), hook and tag on the chosen stories. A bad entry is skipped with a warning."""
    for s in stories:
        for k in ("feature", "hook", "tag"):
            s.pop(k, None)
    path = os.path.join(DATA, "highlights.json")
    if not os.path.exists(path):
        warn("highlights.json missing: no Highlights view")
        return 0
    data = load(path)
    by_id, rank = ids(stories), 0
    if data is not None and not isinstance(data, list):
        warn("highlights.json: expected a list, ignored")
    for n, e in enumerate(data if isinstance(data, list) else [], 1):
        sid = e.get("story") if isinstance(e, dict) else None
        s = by_id.get(sid) if isinstance(sid, str) else None
        if not s:
            warn(f"highlights.json: entry {n}, story {sid} not found, skipped")
            continue
        if "feature" in s:
            warn(f"highlights.json: entry {n}, story {sid} is listed twice, first one kept")
            continue
        rank += 1
        hook, tag = (str(e.get(k) or "").strip() for k in ("hook", "tag"))
        if not hook:
            warn(f"highlights.json: {sid} has no hook, its title is used")
        elif len(hook) > 70:
            warn(f"highlights.json: the hook of {sid} is long ({len(hook)} characters)")
        if tag not in TAGS:
            warn(f"highlights.json: {sid} has the tag {tag!r}, not one of the usual ones")
        s["feature"], s["hook"], s["tag"] = rank, hook or s.get("title") or sid, tag
    return rank


def make_thumb(src, rel):
    """Small copy for the gallery, so a phone does not load every full scan."""
    out_rel = "img/thumb/" + os.path.splitext(os.path.basename(rel))[0] + ".jpg"
    out = os.path.join(SITE, out_rel)
    if not stamps.fresh(out, [src], [640, 1400, 80]):
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with Image.open(src) as im:
            im = ImageOps.exif_transpose(im).convert("RGB")
            im.thumbnail((640, 1400))
            im.save(out, quality=80)
        stamps.done(out, [src], [640, 1400, 80])
    return out_rel


def main():
    # People -----------------------------------------------------------------
    people = collect("people")
    P = ids(people)
    if ROOT not in P:                                            # nothing can be drawn without a centre
        sys.exit(f"family.config.json says the centre person is {ROOT}, but no file in data/ has a person with that id")
    ov = os.path.join(DATA, "overrides.json")
    if os.path.exists(ov):
        for o in as_list(load(ov), "overrides"):
            if o.get("id") in P:
                P[o["id"]].update(o.get("set", {}))
            else:
                warn(f"overrides.json: no person {o.get('id')}")

    # Other collections --------------------------------------------------------
    sources, places, artifacts = collect("sources"), collect("places"), collect("artifacts")
    stories = collect("stories", "stories.json")
    path = os.path.join(DATA, "summary.json")
    summary = (load(path) if os.path.exists(path) else None) or {"title": "", "intro": "", "sections": [], "notes": []}
    S, L = ids(sources), ids(places)

    # Validate people -----------------------------------------------------------
    for p in people:
        pid = p["id"]
        p["name"] = p.get("name") or pid
        p["born"], p["died"] = fact(p.get("born")), fact(p.get("died"))
        for side in ("father", "mother"):
            v = p.get(side) or None
            if v and (v not in P or v == pid):
                warn(f"{pid}: {side} {v} not found, dropped")
                v = None
            p[side] = v
        others = []
        for o in p.get("other_parents") or []:                   # beyond the two on the chart, such as a birth mother beside adoptive parents
            if isinstance(o, dict) and o.get("id") in P and o["id"] not in (pid, p["father"], p["mother"]):
                others.append(dict(o))
            else:
                warn(f"{pid}: other parent {o.get('id') if isinstance(o, dict) else o} not found or already a parent, dropped")
        if "other_parents" in p:
            p["other_parents"] = others
        good = []
        for s in p.get("spouses") or []:
            s = {"id": s} if isinstance(s, str) else dict(s)
            if s.get("id") in P and s["id"] != pid:
                good.append(s)
            elif s.get("name") and not s.get("id"):
                good.append(s)
            else:
                warn(f"{pid}: spouse {s.get('id')} not found, dropped")
        p["spouses"] = good
        keep = []
        for s in p.get("sources") or []:
            sid = s.get("id") if isinstance(s, dict) else s
            if sid in S:
                keep.append(s)
            else:
                warn(f"{pid}: source {sid} not found, dropped")
        p["sources"] = keep
        if p.get("status") not in ("confirmed", "compiled", "open", "told"):
            warn(f"{pid}: status {p.get('status')!r} treated as open")
            p["status"] = "open"
        p.pop("adult", None)  # tools/gates.py reads it from the files in data/. It is never published
        p["living"] = bool(p.get("living"))
        if p["living"]:  # living people are published by name only
            p["born"], p["died"], p["bio"] = fact(None), fact(None), ""
            p.pop("events", None)
            for o in p.get("other_names") or []:
                o.pop("seen", None)
        for o in p.get("other_parents") or []:
            if p["living"] or P[o["id"]].get("living"):
                o.pop("note", None)
        for x in p["spouses"]:  # and no date or place for a marriage of someone living
            if p["living"] or (x.get("id") in P and P[x["id"]].get("living")):
                x["date"] = x["place"] = ""

    # A parent link that touches someone living and has no checked record behind it is marked, so that the site can say so
    proven = {(c.get("about"), c.get("link"), c.get("to")) for path in files("checks.json", "checks-*.json") for c in as_list(load(path), "checks")
              if c.get("verdict") in ("confirmed", "corrected") and c.get("grade_after") == "PROVEN"}
    for p in people:
        p.pop("told", None)
        told = [s for s in ("father", "mother") if p[s] and (p["living"] or P[p[s]].get("living")) and (p["id"], s, p[s]) not in proven]
        told += [o["id"] for o in p.get("other_parents") or [] if (p["living"] or P[o["id"]].get("living")) and (p["id"], "parent", o["id"]) not in proven]
        if told:
            p["told"] = told

    # Break any loop in the parent links
    state = {}

    def visit(i, trail):
        state[i] = 1
        for side in ("father", "mother"):
            v = P[i][side]
            if v and state.get(v) == 1:
                warn(f"loop: {i} -> {side} {v}, link dropped")
                P[i][side] = None
            elif v and v not in state:
                visit(v, trail + [v])
        for o in list(P[i].get("other_parents") or []):
            if state.get(o["id"]) == 1:
                warn(f"loop: {i} -> other parent {o['id']}, link dropped")
                P[i]["other_parents"].remove(o)
            elif o["id"] not in state:
                visit(o["id"], trail + [o["id"]])
        state[i] = 2
    for i in P:
        if i not in state:
            visit(i, [i])

    def yr(s):
        m = re.search(r"\b(1[0-9]{3}|20[0-9]{2})\b", s or "")
        return int(m.group(1)) if m else None

    # Artifacts --------------------------------------------------------------------
    kept = []
    for a in artifacts:
        rel = a.get("file") or ""
        path = os.path.join(SITE, rel)
        if not rel or not os.path.isfile(path):
            warn(f"artifact {a['id']}: image {rel or '(none)'} missing, left out")
            continue
        if Image:
            try:
                with Image.open(path) as im:
                    a["width"], a["height"] = ImageOps.exif_transpose(im).size
                a["thumb"] = make_thumb(path, rel)
            except Exception as e:
                warn(f"artifact {a['id']}: cannot read image ({e}), left out")
                continue
        src = a.get("source")
        if isinstance(src, str):
            src = a["source"] = {"id": src}
        if src and src.get("id") and src["id"] not in S:
            warn(f"artifact {a['id']}: source {src['id']} not found")
        for i in a.get("people") or []:
            if i not in P:
                warn(f"artifact {a['id']}: person {i} not found, dropped")
        a["people"] = [i for i in a.get("people") or [] if i in P]
        if a.get("place") and a["place"] not in L:
            warn(f"artifact {a['id']}: place {a['place']} not found, dropped")
            a["place"] = None
        a["reading"] = [r if isinstance(r, dict) else {"label": "", "text": str(r)} for r in a.get("reading") or []]
        kept.append(a)
    A = ids(kept)

    for s in stories:
        for i in s.get("people") or []:
            if i not in P:
                warn(f"story {s['id']}: person {i} not found, dropped")
        s["people"] = [i for i in s.get("people") or [] if i in P]
        for key, pool in (("artifact", A), ("place", L)):
            if s.get(key) and s[key] not in pool:
                warn(f"story {s['id']}: {key} {s[key]} not found, dropped")
                s[key] = None
        if not isinstance(s.get("year"), int):
            s["year"] = yr(str(s.get("year") or s.get("date") or "")) or 0
    featured = add_highlights(stories)

    nums = {n.get("n") for n in summary.get("notes", [])}
    body = " ".join(t for s in summary.get("sections", []) for t in s.get("paragraphs", [])) + " " + str(summary.get("intro", ""))
    for grp in re.findall(r"\[(\d+(?:\s*,\s*\d+)*)\]", body):
        for n in re.split(r"\s*,\s*", grp):
            if int(n) not in nums:
                warn(f"summary: marker [{n}] has no note")
    for label, blob in (("people", people), ("artifacts", [dict(a, transcription="") for a in kept]), ("stories", stories), ("summary", summary)):
        n = json.dumps(blob, ensure_ascii=False).count("\u2014")
        if n:
            warn(f"{label}: {n} em dash(es) in the text")

    # Counts ---------------------------------------------------------------------
    depth, frontier, g = {}, [ROOT], 1
    while frontier:
        for i in frontier:
            depth[i] = g
        frontier = list({P[i][s] for i in frontier for s in ("father", "mother") if P[i][s]})
        g += 1
    meta = {
        "updated": datetime.date.today().isoformat(),
        "counts": {"people": len(people), "ancestors": max(0, len(depth) - 1),
                   "generations": max(depth.values(), default=0), "artifacts": len(kept),
                   "places": len(places), "stories": len(stories), "sources": len(sources)},
    }

    # Write, one record per line ---------------------------------------------------
    def js(o):
        return (json.dumps(o, ensure_ascii=False).replace("</", "<\\/")
                .replace("\u2028", "\\u2028").replace("\u2029", "\\u2029"))

    def block(name, recs):
        return f'"{name}": [\n' + ",\n".join(js(r) for r in recs) + "\n]"
    summ = ('"summary": {\n"title": ' + js(summary.get("title", "")) + ',\n"intro": ' + js(summary.get("intro", ""))
            + ",\n" + block("sections", summary.get("sections", [])) + ",\n" + block("notes", summary.get("notes", [])) + "\n}")
    parts = [f'"root": {js(ROOT)}', f'"config": {js(config.public(CONFIG))}', block("people", people), block("sources", sources), block("places", places),
             block("artifacts", kept), block("stories", stories),
             summ, f'"meta": {js(meta)}']
    out = os.path.join(SITE, "data.js")
    text = "window.FAMILY = {\n" + ",\n".join(parts) + "\n};\n"
    if os.path.exists(out):  # nothing but the date is different: keep the old date, so that an unchanged build changes no file
        with open(out, encoding="utf-8") as f:
            old = f.read()
        same = re.search(r'"meta": \{"updated": "(\d{4}-\d\d-\d\d)"', old)
        if same:
            undated = text.replace(f'"meta": {{"updated": "{meta["updated"]}"', same.group(0))
            text = undated if undated == old else text
    with open(out, "w", encoding="utf-8") as f:
        f.write(text)
    stamps.save()

    c = meta["counts"]
    print(f"Wrote {out} ({os.path.getsize(out)//1024} KB): " + ", ".join(f"{v} {k}" for k, v in c.items()))
    print(f"Highlights: {featured} stories")
    others = [p["id"] for p in people if p["id"] not in depth]
    print(f"Not in the direct line above {ROOT}: {len(others)}" + (f" ({', '.join(others)})" if others else ""))
    words = lambda t: " " + " ".join(re.findall(r"\w+", "".join(c for c in unicodedata.normalize("NFD", t.lower()) if not unicodedata.combining(c)))) + " "
    named = [words(p["name"]) for p in places]
    said = {x.get("place") for p in people for x in (p["born"], p["died"], *p["spouses"], *(p.get("events") or [])) if x.get("place")}
    lost = sorted(t for t in said if not any(n in words(t) or "," in t and n.startswith(words(t)) for n in named))
    if lost:                                                     # not an error, but no pin is drawn for them
        print("Places with no pin, because no record in places.json has that name: " + "; ".join(lost))
    if warnings:
        print(f"\nWarnings ({len(warnings)}):\n  " + "\n  ".join(warnings))
    return 0


if __name__ == "__main__":
    sys.exit(main())
