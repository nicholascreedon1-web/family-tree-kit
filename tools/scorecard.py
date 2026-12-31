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
              **{k: status[k] for k in ("confirmed", "open", "compiled", "told")}, "sources": len(S), "places": len(F["places"]), "pictures": len(pics),
              "pictures_by_kind": dict(collections.Counter(a.get("kind") or "other" for a in pics).most_common()),
              "stories": len(stories), "featured": sum(1 for s in stories if s.get("feature"))}
    lines = []
    fits = lambda i, side: P[i].get("sex") == {"father": "M", "mother": "F"}[side]
    for a, b, label in SIDES:
        parent = P[F["root"]][a]
        if parent and not fits(parent, a) or parent and P[parent][b] and not fits(P[parent][b], b):      # a slot can hold any parent
            label = f"{P[parent]['name']}'s side, " + ("first parent" if b == "father" else "second parent")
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
                        "stories_without_picture": ids(s for s in stories if not s.get("artifact"))}}


def some(names):
    return ", ".join(names[:CAP]) + (f" and {len(names) - CAP} more" if len(names) > CAP else "")


def lack(e):
    who = e["name"]
    return f"{who} (generation {e['generation']}), " + ("both parents missing" if len(e["missing"]) == 2 else f"{e['missing'][0]} missing" if e["missing"] else "both parents known")


def helps(r):
    """What would help most, the nearest gap first. Nothing here is a mark to reach."""
    t, p, w = r["totals"], r["pictures"], r["writing"]
    gaps = {}
    for g in r["grandparent_lines"]:
        if g["nearest_gap"] and g["nearest_gap"]["missing"]:
            gaps.setdefault(g["nearest_gap"]["id"], g["nearest_gap"])
    out = [f"the parents of {e['name']}" if len(e["missing"]) == 2 else f"the other parent of {e['name']}" for e in sorted(gaps.values(), key=lambda e: e["generation"])[:2]]
    n = len(p["proven_links_without_picture"])
    out += ["a record for the person told by the family" if t["told"] == 1 else f"records for the {t['told']} people told by the family"] if t["told"] else []
    out += [f"a picture of the record behind {n} proven parent {'link' if n == 1 else 'links'}"] if n else []
    n = len(w["no_biography"])
    out += [f"a biography for {n} {'person' if n == 1 else 'people'}"] if n else []
    for k, what in (("no_reading", "a close reading"), ("no_transcription", "a transcription")):
        if p[k]:
            out.append(f"{what} for {len(p[k])} {'picture' if len(p[k]) == 1 else 'pictures'}")
    return out


def full(r):
    t, p, w = r["totals"], r["pictures"], r["writing"]
    out = [f"HOW FAR THE TREE HAS COME: {r['title']}, centred on {r['centre']}", "", "Totals"]
    for label, k in (("People", "people"), ("Direct ancestors", "ancestors"), ("Generations on the deepest line, the centre person being 1", "generations"), ("Confirmed", "confirmed"),
                     ("Open, shown as uncertain", "open"), ("Compiled, from printed genealogies and lineage books", "compiled"), ("Told by the family, no record yet", "told"), ("Sources", "sources"), ("Places on the map", "places"),
                     ("Pictures", "pictures"), ("Stories", "stories"), ("Stories featured as highlights", "featured")):
        if k != "told" or t[k]:
            out.append(f"  {label}: {t[k]}")
    kinds = lambda d: ", ".join(f"{n} {k}" for k, n in d.items()) or "none yet"
    out += [f"  Pictures by kind: {kinds(t['pictures_by_kind'])}", "", "How far back from each grandparent of the centre person"]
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
            f"  People with at least one picture: {p['people_with_picture']} of {t['people']}",
            f"  With both a close reading and a transcription: {p['read_and_transcribed']} of {t['pictures']}"]
    for label, k in (("No close reading", "no_reading"), ("No transcription", "no_transcription")):
        if p[k]:
            out.append(f"  {label}, {len(p[k])}: {some(p[k])}")
    bare = p["proven_links_without_picture"]
    if bare:
        out.append(f"  Proven links that still have no picture, {len(bare)}, nearest to the centre first:")
        out += [f"    {b['child_name']}, {b['link']} {b['parent_name']}. Look in: {'; '.join(b['sources']) or 'no source named'}" for b in bare[:CAP]]
        if len(bare) > CAP:
            out.append(f"    and {len(bare) - CAP} more")
    out += ["", "Writing", f"  People with a biography: {w['people_with_biography']} of {t['people']}. Living people have none on purpose"]
    for label, k in (("People who have died and have no biography", "no_biography"), ("Stories with no picture", "stories_without_picture")):
        out.append(f"  {label}: {len(w[k])}" + (f": {some(w[k])}" if w[k] else ""))
    out += ["", "What would help most", *("  " + x[0].upper() + x[1:] for x in helps(r))]
    return "\n".join(out)


def short(r):
    t = r["totals"]
    reach = ", ".join(f"{(g['grandparent'] or g['line'] + ' (not known yet)')} {g['generations']}" for g in r["grandparent_lines"])
    told = f", {t['told']} told by the family" if t["told"] else ""
    return "\n".join([
        "How far the tree has come:",
        f"  {t['people']} people, {t['ancestors']} direct ancestors, {t['generations']} generations, {t['sources']} sources, {t['pictures']} pictures, {t['stories']} stories",
        f"  {t['confirmed']} confirmed, {t['open']} open, {t['compiled']} compiled{told}. Generation reached from each grandparent: {reach}",
        "  What would help most: " + ("; ".join(helps(r)[:4]) or "nothing stands out"),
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
