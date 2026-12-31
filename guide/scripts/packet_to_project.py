#!/usr/bin/env python3
"""Maintainer only. Turn an ACCEPTED packet into files in the project's own format.

  python3 packet_to_project.py <accepted packet> <output folder> --site <project>/site/data.js --name <short-name>

"Accepted" means: checked again, refused items taken out, grades set to what the second check found. The output folder
must be outside the project. Read what was written, then copy it in by hand. --name (for example lindqvist-1) goes into
file names and source ids, so that two contributors cannot clash.

Only the fields listed in PERSON, SOURCE and STORY below are written, because merge.py copies every field of a record
into the public data.js. Family knowledge, leads, notes and check rows are never written. Living adults are written by
name and family link only, with living set to true, which makes merge.py blank everything else as well.
"""
import argparse, json, os, pprint, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_index import index_text, load_site
from validate_packet import alike, check, plain, read_index, read_packet

PERSON = "id name sex born died father mother spouses bio status sources living".split()
SOURCE = "id title author year url kind".split()
STORY = "id year date title text people artifact place sources".split()

FIXES = '''"""Accepted changes from the packet {name}. Save as tools/fixes<N>.py with the next free number, starting at 1. tools/build.py runs
it after the other fixes scripts and before tools/merge.py. It is safe to run more than once."""
import glob, json, os
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/data'


def load(n):
    with open(f'{{D}}/{{n}}', encoding='utf-8') as f:
        return json.load(f)


def save(n, o):
    with open(f'{{D}}/{{n}}', 'w', encoding='utf-8') as f:
        json.dump(o, f, indent=1, ensure_ascii=False)


# (person, field, new value); sources and spouses are added to what is there
CHANGES = {changes}
SOURCES = {sources}
SPOUSES = {spouses}
STORIES = {stories}

BASE = {{}}
for path in [f'{{D}}/people.json'] + sorted(glob.glob(f'{{D}}/people-*.json')):
    for p in load(os.path.basename(path)):
        BASE.setdefault(p['id'], p)
O = {{o['id']: o['set'] for o in load('overrides.json')}}


def cur(pid, key):
    return O.get(pid, {{}}).get(key, BASE[pid].get(key))


for pid, field, value in CHANGES:
    key, _, part = field.partition('.')
    if part:
        value = dict(cur(pid, key) or {{'date': '', 'place': ''}}, **{{part: value}})
    O.setdefault(pid, {{}})[key] = value
for pid, new in SOURCES.items():
    have = list(cur(pid, 'sources') or [])
    O.setdefault(pid, {{}})['sources'] = have + [s for s in new if s not in have]
for pid, new in SPOUSES.items():
    ids = {{s['id'] for s in new}}
    O.setdefault(pid, {{}})['spouses'] = [s for s in cur(pid, 'spouses') or [] if s.get('id') not in ids] + new
save('overrides.json', [{{'id': k, 'set': v}} for k, v in O.items()])
ids = {{s['id'] for s in STORIES}}
save('stories.json', [s for s in load('stories.json') if s['id'] not in ids] + STORIES)
print('fixes for {name} ok:', len(CHANGES), 'changes,', len(STORIES), 'stories')
'''


def site_address(site):
    """The address of the site, from the project's family.config.json."""
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(site))), "family.config.json")
    if os.path.isfile(path):
        with open(path, encoding="utf-8") as f:
            return (json.load(f).get("site_address") or "").rstrip("/") or "<the site's address>"
    return "<the site's address>"


def slug(text, words=3):
    return "-".join(plain(text)[:words]) or "untitled"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("packet")
    ap.add_argument("out")
    ap.add_argument("--site", required=True, help="the project's built site/data.js")
    ap.add_argument("--name", required=True, help="short name for this packet, like lindqvist-1")
    a = ap.parse_args()
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", a.name):
        sys.exit("--name should be lower case letters, numbers and hyphens")
    out = here = os.path.realpath(a.out)
    while True:
        if os.path.exists(os.path.join(here, "tools", "merge.py")):
            sys.exit(f"{out} is inside the project at {here}. Choose a folder outside it, look over the files, then copy them in.")
        if os.path.dirname(here) == here:
            break
        here = os.path.dirname(here)
    os.makedirs(out, exist_ok=True)

    site = load_site(a.site)
    index = os.path.join(out, "fresh-index.tsv")
    with open(index, "w", encoding="utf-8") as f:
        f.write(index_text(site, full=True)[0])
    p = read_packet(a.packet)
    tree, _, _ = read_index(index)
    errors, warns = check(p, tree)
    if errors:
        sys.exit("Not converted. Fix these first, or take the items out:\n- " + "\n- ".join(errors))

    # Sources: reuse one the site already has, otherwise give it an id nobody else can have
    ids = {}
    have = {(s["url"], s["title"]): s["id"] for s in site["sources"] if s["url"]}
    near = {s["url"]: s["id"] for s in site["sources"] if s["url"]}
    notes = []
    for s in p["sources"]:
        ids[s["id"]] = have.get((s["url"], s["title"])) or f"{a.name}-{s['id']}"
        if ids[s["id"]] not in have.values() and s["url"] in near:
            notes.append(f"source {ids[s['id']]} has the same address as {near[s['url']]} on the site. If it is the same record, use that id.")
    row_sources = {}
    for c in p["check"]["claims"]:
        if c["verdict"] in ("confirmed", "corrected") and c["link"] in ("father", "mother", "spouse", "death"):
            row_sources.setdefault(c["about"], []).extend(c["sources"])
    cite = lambda group: list(dict.fromkeys(ids[s] for s in group))

    # Living people: use the record the site already has for the same name
    swap, on_site = {}, {q["id"]: q for q in site["people"]}
    flat = lambda x: {"name": x["name"], "born": ""}
    for v in p["living_links"]:
        same = [q["id"] for q in site["people"] if q["living"] and alike(flat(v), flat(q))]
        if same:
            swap[v["id"]] = same[0]
            notes.append(f"living person {v['id']} taken to be {same[0]}, who is already on the site. Check that it is the same person.")
        elif v["id"] in on_site:                                    # also caught by the validator
            sys.exit(f"living_links: the id {v['id']} belongs to somebody else on the site. Change it in the packet.")
    for x in p["people"]:
        for side in ("father", "mother"):
            x[side] = swap.get(x[side], x[side])
        for q in x["spouses"]:
            q["id"] = swap.get(q["id"], q["id"])

    new = {x["id"] for x in p["people"]}
    people, spouses, sources_for, changes = [], {}, {}, []
    for x in p["people"]:
        mates = [{"id": s["id"], "date": s["date"], "place": s["place"]} for s in x["spouses"]]
        rec = dict(x, status="confirmed" if x["grade"] == "PROVEN" else "open", father=x["father"] or None, mother=x["mother"] or None,
                   born={k: x["born"][k] for k in ("date", "place")}, died={k: x["died"][k] for k in ("date", "place")},
                   spouses=mates, sources=cite(x["sources"] + row_sources.get(x["id"], []) + x["death_evidence"]), living=False)
        people.append({k: rec[k] for k in PERSON})
        for s in mates:                                      # the tree lists a marriage on both people
            if s["id"] not in new:
                spouses.setdefault(s["id"], []).append({"id": x["id"], "date": s["date"], "place": s["place"]})
    blank = {"date": "", "place": ""}
    for v in p["living_links"]:
        parents = {side: swap.get(v[side], v[side]) or None for side in ("father", "mother")}
        if v["id"] in swap:
            for side, q in parents.items():
                if q and not on_site[swap[v["id"]]][side]:
                    changes.append((swap[v["id"]], side, q))
            continue
        rec = dict(id=v["id"], name=v["name"], sex=v["sex"], born=dict(blank), died=dict(blank), **parents, spouses=[], bio="", status="confirmed",
                   sources=[], living=True)
        people.append(dict({k: rec[k] for k in PERSON}, adult=True))        # adult is for tools/gates.py. merge.py takes it out.
    for c in p["changes"]:
        t = c["tree_id"]
        if c["field"] == "spouse":
            if all(s["id"] != c["proposed"] for s in spouses.get(t, [])):
                spouses.setdefault(t, []).append({"id": c["proposed"], "date": "", "place": ""})
        else:
            changes.append((t, c["field"], c["proposed"]))
        sources_for[t] = list(dict.fromkeys(sources_for.get(t, []) + cite(c["sources"])))
    stories, taken = [], {s["id"] for s in site["stories"]}
    for s in p["stories"]:
        year = s["year"] if isinstance(s["year"], int) else 0
        sid = f"s-{year}-{slug(s['title'])}"
        if sid in taken:
            sid += f"-{a.name}"
        taken.add(sid)
        rec = dict(s, id=sid, year=year, artifact=None, place=None, sources=cite(s["sources"]))
        stories.append({k: rec[k] for k in STORY})
    used = {s for r in people + stories for s in r["sources"]} | {s for v in sources_for.values() for s in v}
    pictures, handed = [], []
    for m in p["images"]:
        name = f"{a.name}-{slug(m['title'], 5)}"                # every picture comes along, whatever site it is from
        if any(q["id"] == name for q in pictures):
            name += f"-{len(pictures) + 1}"
        source = {"id": "", "page": "", "title": m["holder"] or m["title"], "url": m["source_url"], "licence": m["licence"]}
        pictures.append({"id": name, "file": f"img/{name}.jpg", "title": m["title"], "date": "",
                         "kind": "record", "source": {k: v for k, v in source.items() if v or k in ("id", "page")}, "people": m["people"], "place": None,
                         "caption": "", "reading": [], "transcription": ""})
        handed.append(f"{m['file'] or '(no file name)'} becomes site/img/{name}.jpg" + (". The contributor marked it as not to be shown, so ask the owner" if m.get("may_publish") is False else ""))
    kept = [dict({k: s.get(k) for k in SOURCE}, id=ids[s["id"]]) for s in p["sources"]
            if ids[s["id"]] in used and ids[s["id"]] not in have.values()]

    # The check rows that data/checks.json needs: parent links, marriages and recent deaths, also those that came in as a change
    checks, on = [], {f"change {n}": c for n, c in enumerate(p["changes"], 1)}
    for c in p["check"]["claims"]:
        link, about, to = c["link"], swap.get(c["about"], c["about"]), swap.get(c["to"], c["to"])
        if link == "change" and on[about]["field"] in ("father", "mother"):
            link, about, to = on[about]["field"], on[about]["tree_id"], on[about]["proposed"]
        if link in ("father", "mother", "death", "spouse") and c["verdict"] != "wrong" and c["grade_after"] != "LEAD":
            checks.append({"about": about, "link": link, "to": "" if link == "death" else to, "sources": [ids[s] for s in c["sources"]],
                           **{k: c[k] for k in ("seen_as", "read", "ties", "against", "verdict", "grade_after")}, "checked_by": p["check"]["mode"], "date": p["date"]})

    def write(name, recs):
        if recs:
            with open(os.path.join(out, name), "w", encoding="utf-8") as f:
                json.dump(recs, f, indent=1, ensure_ascii=False) if name.endswith("json") else f.write(recs)
            print(f"  {name}")
    print(f"Written to {out}:\n  fresh-index.tsv")
    write(f"people-{a.name}.json", people)
    write(f"sources-{a.name}.json", kept)
    write(f"checks-{a.name}.json", checks)
    write(f"TODO-artifacts-{a.name}.json", pictures)
    if changes or sources_for or spouses or stories:
        show = lambda o: pprint.pformat(o, width=130, sort_dicts=False)
        write(f"fixes-{a.name}.py", FIXES.format(name=a.name, changes=show(changes), sources=show(sources_for), spouses=show(spouses),
                                                  stories=show(stories)))

    named = {q["name"] for q in site["places"]}
    places = {r[k]["place"] for r in people for k in ("born", "died")} | {s["place"] for r in people for s in r["spouses"]}
    places |= {v for _, f, v in changes if f.endswith(".place")}
    lost = sorted(q for q in places if q and q not in named)
    print("\nPlaces not yet on the map. Use the site's own wording if it has the place under another name, or add id, name, lat, lon and "
          f"region in places-{a.name}.json:")
    print("\n".join("  - " + q for q in lost) or "  none")
    if pictures:
        print("\nPictures: fill in date, source id and page, caption, reading and transcription, turn the file into a jpg, cover the names of "
              "living people, then drop TODO- from the file name. Or put each one in with python3 tools/add_picture.py instead.")
        print("\n".join("  - " + x for x in handed))
    address = site_address(a.site)
    views = [swap.get(v["id"], v["id"]) for v in p["living_links"] if v["own_view"] == "yes"]
    for v in views:
        print(f"\nOwn view to send the contributor after publishing: {address}/?me={v}#tree")
    for n in notes + warns:
        print("Look at: " + n)
    print("""
Left out on purpose: contributor, family_knowledge, leads, rejected, notes, check rows, quotes and access notes.
Next:
  1. Read every file. Copy the people, sources, checks, places and artifacts files into <project>/data/.
  2. Save fixes-*.py as <project>/tools/fixes<N>.py with the next free number. Nothing else has to be edited.
  3. Run python3 tools/build.py. It runs every step in order, stops at the first gate that fails, and tests the site.
     See references/maintainer.md.""")


if __name__ == "__main__":
    main()
