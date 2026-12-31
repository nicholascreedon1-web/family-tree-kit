#!/usr/bin/env python3
"""Say how far the tree has come and what would help it most. It is a guide for the next sitting and never stops a build.

  python3 tools/scorecard.py            everything
  python3 tools/scorecard.py --short    the few lines that tools/build.py prints at its end
  python3 tools/scorecard.py --json     the same facts for a program, with every list in full

It reads what the last build merged (site/data.js) and the check rows in data/checks*.json. Generations are counted with the person at
the centre as 1. A picture counts as showing the record behind a parent link when its source is one that the check row names, and it
lists the child or the parent. What it prints can name living people, so it is for the person who keeps the tree."""
import argparse, collections, glob, json, os, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAP = 20
YARDSTICK = "the tree this kit was made from, after about ten days of sittings"
# Only numbers, to show what is possible. No tree has to reach them.
REFERENCE = {"people": 391, "ancestors": 325, "generations": 16, "confirmed": 132, "open": 135, "compiled": 124, "sources": 370, "places": 134, "pictures": 127,
             "stories": 93, "featured": 36, "people_with_picture": 177, "people_with_biography": 386,
             "pictures_by_kind": {"record": 38, "newspaper": 38, "book page": 38, "photograph": 9, "postcard": 4}, "pictures_read_and_transcribed": 120}
SIDES = (("father", "father", "Father's father"), ("father", "mother", "Father's mother"), ("mother", "father", "Mother's father"), ("mother", "mother", "Mother's mother"))


def load():
    with open(B + "/site/data.js", encoding="utf-8") as f:
        s = f.read()
    rows = []
    for path in sorted(glob.glob(B + "/data/checks.json") + glob.glob(B + "/data/checks-*.json")):
        with open(path, encoding="utf-8") as f:
            rows += json.load(f)
    return json.loads(s[s.index("{"):s.rindex("}") + 1]), rows


def climb(P, start, gen):
    """{person: generation} for someone and all their direct ancestors."""
    out, todo = {start: gen}, [start]
    for i in todo:
        for side in ("father", "mother"):
            q = P[i][side]
            if q and q not in out:
                out[q] = out[i] + 1
                todo.append(q)
    return out


def score(F, rows):
    P, S = ({x["id"]: x for x in F[k]} for k in ("people", "sources"))
    line, dead = climb(P, F["root"], 1), [p for p in F["people"] if not p["living"]]
    missing = lambda i: [s for s in ("father", "mother") if not P[i][s]]
    end = lambda i, g: {"id": i, "name": P[i]["name"], "generation": g, "missing": missing(i)}
    pics, stories = F["artifacts"], F["stories"]
    pictured = {i for a in pics for i in a["people"]}
    status = collections.Counter(p["status"] for p in F["people"])
    totals = {"people": len(P), "living": len(P) - len(dead), "ancestors": len(line) - 1, "generations": max(line.values()),
              **{k: status[k] for k in ("confirmed", "open", "compiled")}, "sources": len(S), "places": len(F["places"]), "pictures": len(pics),
              "pictures_by_kind": dict(collections.Counter(a.get("kind") or "other" for a in pics).most_common()),
              "stories": len(stories), "featured": sum(1 for s in stories if s.get("feature"))}
    lines = []
    for a, b, label in SIDES:
        parent = P[F["root"]][a]
        top = P[parent][b] if parent else None
        if not top:
            lines.append({"line": label, "grandparent": None, "generations": 2 if parent else 1, "people": 0, "stops": [], "nearest_gap": end(parent or F["root"], 2 if parent else 1)})
            continue
        up = climb(P, top, 3)
        far = max(up.values())
        gaps = sorted((g, i) for i, g in up.items() if missing(i))
        lines.append({"line": label, "grandparent": P[top]["name"], "generations": far, "people": len(up), "stops": [end(i, g) for i, g in up.items() if g == far],
                      "nearest_gap": end(gaps[0][1], gaps[0][0]) if gaps else None})

    def shows(c):
        """A picture of a record that the check row names, about the child or the parent."""
        urls = {S[s].get("url") for s in c.get("sources") or [] if s in S} - {None, ""}
        for a in pics:
            src = a.get("source") or {}
            if (src.get("id") in (c.get("sources") or []) or src.get("url") and src["url"] in urls) and {c["about"], c["to"]} & set(a["people"]):
                return True
        return False
    proven = {(c["about"], c["link"]): c for c in rows if c.get("link") in ("father", "mother") and c.get("verdict") in ("confirmed", "corrected")
              and c.get("grade_after") == "PROVEN" and c.get("to") and P.get(c.get("about"), {}).get(c["link"]) == c["to"]}
    bare = [{"child": c["about"], "child_name": P[c["about"]]["name"], "link": c["link"], "parent_name": P[c["to"]]["name"],
             "sources": [S[s]["title"] if s in S else s for s in c.get("sources") or []]}
            for c in sorted(proven.values(), key=lambda c: line.get(c["about"], 99)) if not shows(c)]
    ids = lambda recs: [r["id"] for r in recs]
    return {"title": F["config"].get("title"), "centre": P[F["root"]]["name"], "totals": totals, "grandparent_lines": lines,
            "pictures": {"proven_links": len(proven), "proven_links_with_picture": len(proven) - len(bare), "proven_links_without_picture": bare,
                         "people_with_picture": len(pictured), "no_reading": ids(a for a in pics if not a.get("reading")),
                         "no_transcription": ids(a for a in pics if not str(a.get("transcription") or "").strip()),
                         "read_and_transcribed": sum(1 for a in pics if a.get("reading") and str(a.get("transcription") or "").strip())},
            "writing": {"no_biography": ids(p for p in dead if not p["bio"].strip()), "people_with_biography": sum(1 for p in F["people"] if p["bio"].strip()),
                        "stories_without_picture": ids(s for s in stories if not s.get("artifact"))},
            "yardstick": {"what": YARDSTICK + ". Not a pass mark", **REFERENCE}}


def some(names):
    return ", ".join(names[:CAP]) + (f" and {len(names) - CAP} more" if len(names) > CAP else "")


def lack(e):
    who = e["name"]
    return f"{who} (generation {e['generation']}), " + ("both parents missing" if len(e["missing"]) == 2 else f"{e['missing'][0]} missing" if e["missing"] else "both parents known")


def full(r):
    t, y, p, w = r["totals"], REFERENCE, r["pictures"], r["writing"]
    out = [f"HOW FAR THE TREE HAS COME: {r['title']}, centred on {r['centre']}", "",
           f"In brackets: {YARDSTICK}. It shows what is possible. It is not a pass mark.", "", "Totals"]
    for label, k in (("People", "people"), ("Direct ancestors", "ancestors"), ("Generations on the deepest line, the centre person being 1", "generations"), ("Confirmed", "confirmed"),
                     ("Open, shown as uncertain", "open"), ("Compiled, from printed genealogies", "compiled"), ("Sources", "sources"), ("Places on the map", "places"),
                     ("Pictures", "pictures"), ("Stories", "stories"), ("Stories featured as highlights", "featured")):
        out.append(f"  {label}: {t[k]} ({y[k]})")
    kinds = lambda d: ", ".join(f"{n} {k}" for k, n in d.items()) or "none yet"
    out += [f"  Pictures by kind: {kinds(t['pictures_by_kind'])} ({kinds(y['pictures_by_kind'])})", "", "The four grandparent lines"]
    for g in r["grandparent_lines"]:
        if not g["grandparent"]:
            out.append(f"  {g['line']}: not on the tree yet. Start from {g['nearest_gap']['name']}")
            continue
        n = len(g["stops"])
        out.append(f"  {g['line']}, {g['grandparent']}: reaches generation {g['generations']}, {g['people']} {'person' if g['people'] == 1 else 'people'}")
        out.append("    Stops at: " + "; ".join(lack(e) for e in g["stops"][:3]) + (f"; and {n - 3} more in that generation" if n > 3 else ""))
        if g["nearest_gap"] and g["nearest_gap"]["id"] not in [e["id"] for e in g["stops"][:3]]:
            out.append(f"    Nearest gap: {lack(g['nearest_gap'])}")
    out += ["", "Pictures", f"  Proven parent links with a picture of the record behind them: {p['proven_links_with_picture']} of {p['proven_links']}",
            f"  People with at least one picture: {p['people_with_picture']} of {t['people']} ({y['people_with_picture']} of {y['people']})",
            f"  With both a close reading and a transcription: {p['read_and_transcribed']} of {t['pictures']} ({y['pictures_read_and_transcribed']} of {y['pictures']})"]
    for label, k in (("No close reading", "no_reading"), ("No transcription", "no_transcription")):
        if p[k]:
            out.append(f"  {label}, {len(p[k])}: {some(p[k])}")
    bare = p["proven_links_without_picture"]
    if bare:
        out.append(f"  Proven links that still have no picture, {len(bare)}, nearest to the centre first:")
        out += [f"    {b['child_name']}, {b['link']} {b['parent_name']}. Look in: {'; '.join(b['sources']) or 'no source named'}" for b in bare[:CAP]]
        if len(bare) > CAP:
            out.append(f"    and {len(bare) - CAP} more")
    out += ["", "Writing", f"  People with a biography: {w['people_with_biography']} of {t['people']} ({y['people_with_biography']} of {y['people']}). Living people have none on purpose"]
    for label, k in (("People who have died and have no biography", "no_biography"), ("Stories with no picture", "stories_without_picture")):
        out.append(f"  {label}: {len(w[k])}" + (f": {some(w[k])}" if w[k] else ""))
    return "\n".join(out)


def short(r):
    t, y, p, w = r["totals"], REFERENCE, r["pictures"], r["writing"]
    reach = ", ".join(f"{(g['grandparent'] or g['line'] + ' (not known yet)')} {g['generations']}" for g in r["grandparent_lines"])
    return "\n".join([
        f"How far the tree has come (in brackets, {YARDSTICK}, not a pass mark):",
        f"  {t['people']} people ({y['people']}), {t['ancestors']} direct ancestors ({y['ancestors']}), {t['generations']} generations ({y['generations']}), {t['sources']} sources ({y['sources']}), "
        f"{t['pictures']} pictures ({y['pictures']}), {t['stories']} stories ({y['stories']})",
        f"  {t['confirmed']} confirmed, {t['open']} open, {t['compiled']} compiled. Generation reached by each grandparent line: {reach}",
        f"  To do: {len(p['proven_links_without_picture'])} of {p['proven_links']} proven parent links have no picture of the record, {len(p['no_reading'])} pictures have no close reading, "
        f"{len(p['no_transcription'])} no transcription, {len(w['no_biography'])} people no biography, {len(w['stories_without_picture'])} stories no picture",
        "  All of it, with names: python3 tools/scorecard.py"])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--short", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if not os.path.isfile(B + "/site/data.js"):
        sys.exit("There is nothing to look at yet. Run python3 tools/build.py first.")
    r = score(*load())
    print(json.dumps(r, indent=1, ensure_ascii=False) if a.json else short(r) if a.short else full(r))


if __name__ == "__main__":
    main()
