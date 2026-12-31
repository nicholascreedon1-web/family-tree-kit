#!/usr/bin/env python3
"""Build the index of the tree from a built data.js.

  python3 make_index.py <path to site/data.js> <output .tsv>            the public form, for assets/tree-index.tsv
  python3 make_index.py <path to site/data.js> <output .tsv> --full     the private form, for data/tree-index-full.tsv

The public form sits on a page that anyone can read, so nobody living goes in it. People marked living are left out, and
so is anyone with no recorded death who may have been born in the last 110 years. The second group is printed, so that the
maintainer can look for their deaths or mark them living. For anyone who died after 1975, or was born after 1900 with no
date of death, it gives years only, with no day, month or place.

The full form has everybody, with full dates and a last column that says "yes" for someone living and "unknown" for the
second group. It never leaves the private repository. Standard library only.
"""
import argparse, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from validate_packet import THIS_YEAR, YEARS, children_of, latest_birth, years

HEADER = "id\tname\tborn\tdied\tfather\tmother\tstatus"
DIED_AFTER, BORN_AFTER = 1975, 1900          # more recent than this: years only in the public form


def load_site(path):
    s = open(path, encoding="utf-8").read()
    return json.loads(s[s.index("{"):s.rindex("}") + 1])


def year_only(date):
    """'bapt 1903-02-01' -> 'bapt 1903'"""
    return re.sub(r"\b(\d{4})-\d\d(-\d\d)?\b", r"\1", date)


def index_text(data, full=False):
    """(text of the index, ids marked living, ids that may be living)"""
    people = data["people"]
    P = {p["id"]: {"born": p["born"]["date"], "died": p["died"]["date"], "father": p["father"], "mother": p["mother"], "sex": p.get("sex") or "",
                   "parent_kinds": p.get("parent_kinds"), "other_parents": p.get("other_parents"),
                   "married": [years(s.get("date"))[1] for s in p["spouses"]]} for p in people}
    kids, keep, living, maybe = children_of(P), [], [], []
    for p in people:
        latest = latest_birth(p["id"], P, kids)
        if p["living"]:
            living.append(p["id"])
        elif not p["died"]["date"] and (latest is None or latest >= THIS_YEAR - YEARS):
            maybe.append(p["id"])
        elif not full:
            keep.append(p)
        if full:
            keep.append(p)
    ids = {p["id"] for p in keep}
    clean = lambda t: " ".join(str(t or "").split())
    rows = []
    for p in keep:
        born, died = (dict(p[k]) for k in ("born", "died"))
        latest = latest_birth(p["id"], P, kids)
        recent = (years(died["date"])[1] or years(died["date"])[0] or 0) > DIED_AFTER if died["date"] else (latest or 9999) > BORN_AFTER
        if died["date"] and years(died["date"])[1] is None:             # "aft 1969" can mean any later year
            recent = True
        if recent and not full:
            born, died = ({"date": year_only(x["date"]), "place": ""} for x in (born, died))
        row = [p["id"], p["name"], f"{born['date']} {born['place']}", f"{died['date']} {died['place']}",
               *(p[s] if p[s] in ids else "" for s in ("father", "mother")), p["status"]]
        if full:
            row.append("yes" if p["living"] else "unknown" if p["id"] in maybe else "")
        rows.append(row)
    end = f"# end, {len(rows)} people, {data['meta']['updated']}"       # the date of the build, so the same tree gives the same file
    head = HEADER + ("\tliving" if full else "")
    return "\n".join([head, *("\t".join(map(clean, r)) for r in rows), end]) + "\n", living, maybe


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("site", help="the built site/data.js")
    ap.add_argument("out")
    ap.add_argument("--full", action="store_true", help="the private form, with living people marked")
    a = ap.parse_args()
    text, living, maybe = index_text(load_site(a.site), a.full)
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"Wrote {a.out}: {len(text.splitlines()) - 2} people. {len(living)} marked living, " + ("included." if a.full else "left out."))
    if maybe:
        print(("Marked unknown" if a.full else "Also left out") + ", because no death is recorded and nothing shows they were born over 110 "
              "years ago: " + ", ".join(maybe))


if __name__ == "__main__":
    main()
