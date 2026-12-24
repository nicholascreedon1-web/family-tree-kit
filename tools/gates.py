#!/usr/bin/env python3
"""The gates: rules the built data must meet before anything is published. Run by tools/build.py after merge.py.

  python3 tools/gates.py [--removal "why there are fewer records than before"]

It holds the rules on living people, on pictures, on private fields, and on checking every parent link before it goes in.
Exits 1 and says why if any rule is broken. Nothing here is a matter of taste, so do not weaken a rule to get a build
through. Accepted exceptions go in data/gates-allow.txt, and accepted merge warnings in data/known-warnings.txt, each with a
comment that says why. On success the counts are written to data/build-counts.json."""
import argparse, collections, json, os, re, subprocess, sys, unicodedata
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, B + "/guide/scripts")
import config
from make_index import index_text, load_site
from validate_packet import CONTACT, THIS_YEAR, YEARS, children_of, latest_birth, split_fact, years
MERGE_LOG, COUNTS, PRIVATE_NAMES = B + "/scratch/merge-output.txt", B + "/data/build-counts.json", B + "/research/do-not-publish.txt"
COUNTED = ("people", "sources", "artifacts", "stories")

# Every field each kind of record may have in the public data. A new field has to be added here on purpose.
ALLOWED = {
    "people": "id name nickname sex born died father mother spouses events bio status sources living told",
    "sources": "id title author year url kind",
    "places": "id name lat lon region",
    "artifacts": "id file width height title date kind source people place caption reading transcription thumb",
    "stories": "id year date title text people artifact place sources feature hook tag"}
# Fields that belong in a packet or in private notes. None of them may appear anywhere, at any depth.
PRIVATE = set("""grade checker checked_by check claims verdict seen_as grade_after ties against link_evidence access accessed quote contributor
contributed_by family_knowledge said_by words notes_for_maintainer notes_private death_evidence possible_match match_note living_links
adult own_view may_publish holder access_requests leads rejected generation_table line_ends searched_without_success next_steps
email phone contact""".split())
CLOSED_HOST = re.compile(r"\b(familysearch|ancestry[a-z]*|findmypast|myheritage|newspapers|fold3|genealogybank|geneanet|thegenealogist|newspaperarchive)\.(com|org|co|net|ca|de|it|fr|se|mx|ie|no|dk|fi|com\.au|co\.nz)\b", re.I)
NEVER = ("living", "under-18", "maybe-living", "recent-death", "picture", "private", "unchecked", "no-record", "do-not-publish")      # rules with no exceptions, whatever the allow file says
NOT_PUBLIC_FILE = re.compile(r"^(fs-|check-only)", re.I)


# What gives a living person away when it stands in the same sentence as the name. A recent year or a place on the map counts too.
GIVEAWAY = re.compile(r"\b(born|birthday|aged?|years? old|liv(es?|ing)|resid(es?|ing|ent)|home|address|works?|working|employed|retired|marri(es|ed)|engaged|wedding|"
                      r"schools?|college|university|student|studies|graduated|moved|pregnant|ill|illness|toddler|baby|teenage[rd]?|child|children|kids?)\b", re.I)
LIVING_WORDS = re.compile(r"\((still )?living\)|\b((still|now|currently) (lives|living|alive|resides|works)|is (still )?(living|alive)|(he|she|they) (lives|live|works|work) (in|at|near|for)|"
                          r"survived by (?!(his |her |their )?family\b)|survivors (include|are|were))", re.I)
BORN = re.compile(r"\b(?:born|birthday|date of birth|b\.)[^.;]{0,40}?\b(1[89]\d\d|20\d\d)\b", re.I)


def flat(text):
    """Lower case letters and digits only, without accents, so that spelling marks and hyphens hide nothing."""
    t = unicodedata.normalize("NFKD", str(text).lower())
    return " " + " ".join(re.findall(r"\w+", "".join(c for c in t if not unicodedata.combining(c)).replace("'", "").replace("\u2019", ""))) + " "


def strings(o):
    if isinstance(o, str):
        yield o
    elif isinstance(o, (dict, list)):
        for v in o.values() if isinstance(o, dict) else o:
            yield from strings(v)


def texts(F):
    """(kind, id, ids of people it is about, text) for everything people can read on the site, apart from names in the tree itself."""
    for p in F["people"]:
        said = [p["bio"], p["born"]["place"], p["died"]["place"], *(s.get(k) or "" for s in p["spouses"] for k in ("place", "name")),
                *(e.get(k) or "" for e in p.get("events") or [] for k in ("what", "place"))]
        yield from (("person", p["id"], [p["id"]], t) for t in said if t)
    for kind, group, skip in (("source", "sources", ("id", "kind", "url")), ("place", "places", ("id",)), ("picture", "artifacts", ("id", "kind", "file", "thumb", "people", "place")),
                              ("story", "stories", ("id", "people", "artifact", "place", "sources"))):
        for r in F[group]:
            body = {k: v for k, v in r.items() if k not in skip}
            if isinstance(body.get("source"), dict):
                body["source"] = {k: v for k, v in body["source"].items() if k not in ("id", "url")}
            yield from ((kind, r["id"], r.get("people") or [], t) for t in strings(body))
    yield from (("summary", "summary", [], t) for k, v in F["summary"].items() for t in strings([{**n, "url": ""} for n in v] if k == "notes" else v))


def scan(F, private, fail, notes):
    """Free text: names of living people, details that give someone away, and the names nobody may publish."""
    dead, living = ([p for p in F["people"] if p["living"] == x] for x in (False, True))

    def forms(p):
        w = flat(p["name"]).split()
        called = [p.get("nickname")] + ([F["config"].get("centre_called")] if p["id"] == F["root"] else [])
        last = flat(p["name"].split()[-1]).split()               # a double surname is kept whole
        return {" ".join(w)} | ({" ".join([w[0], *last])} | {" ".join(flat(c).split() + last) for c in called if c} if len(w) > 1 else set())
    gone, shared = {f for p in dead for f in forms(p)}, {flat(p["name"].split()[0]).strip() for p in dead}
    unsure = collections.defaultdict(list)
    longer = sorted((flat(p["name"]) for p in dead), key=len, reverse=True)
    towns = {flat(x["name"].split(",")[0]).strip() for x in F["places"]} - {""}
    # the first name by itself, and not with somebody else's surname after it
    alone = lambda f, s: re.search(rf"(?<!\w){re.escape(f)}(?!\w)(?!\s+(?:[A-Z]\.\s*)*[A-Z]\w)", s)
    recent = lambda t: any(int(y) >= THIS_YEAR - YEARS for y in re.findall(r"\b(1[89]\d\d|20\d\d)\b", t))
    for kind, rid, about, text in texts(F):
        key = f"{kind} {rid}"
        low = flat(text)
        for d in longer:
            low = low.replace(d, " | ")
        for p in living:
            i, named = p["id"], [f for f in forms(p) if len(f.split()) > 1 and f not in gone]
            hit = [f for f in named if f" {f} " in low]
            if hit and kind != "summary":
                fail("living", i, f"{key} names {p['name']}, who is living. Living people are named in the tree and nowhere else. Take the name out.")
                continue
            firsts = {x for x in (p["name"].split()[0], p.get("nickname"), F["config"].get("centre_called") if i == F["root"] else "") if x and len(x) > 1}
            for s in re.split(r"(?<=[.!?;])(?<!\b[A-Z]\.)\s+|\n", text):
                here = flat(s)
                for d in longer:
                    here = here.replace(d, " | ")
                tell = GIVEAWAY.search(s) or recent(s) or any(f" {t} " in here for t in towns)
                if tell and any(f" {f} " in here for f in named):
                    fail("living", i, f"{key} gives a date, a place or another detail in the same sentence as {p['name']}, who is living. Take the detail or the name out: {s.strip()[:120]}")
                elif tell and any(alone(f, s) and f" {flat(f).strip()} " in here for f in firsts):
                    if any(flat(f).strip() in shared for f in firsts):    # somebody who has died has that first name too, so a person has to read it
                        unsure[p["name"]].append(key)
                        continue
                    fail("first-name", f"{rid} {i}", f"{key} has the first name of {p['name']}, who is living, beside a date, a place or another detail. Reword it, or if it is "
                         f"about somebody else, say so in data/gates-allow.txt: {s.strip()[:120]}")
        m = LIVING_WORDS.search(text)
        if m:
            fail("living-words", rid, f"{key} speaks of someone as living ('{m.group(0)}'). Take it out, or write 'survived by family'")
        for m in BORN.finditer(text):
            y = int(m.group(1))
            known = any(p["born"]["date"] and str(y) in p["born"]["date"] and (p["id"] in about or f" {flat(p['name'].split()[0]).strip()} " in flat(text)) for p in dead)
            if y >= THIS_YEAR - YEARS and not known:
                fail("recent-birth", f"{rid} {y}", f"{key} gives a birth in {y}, and nobody named there is on the tree as born that year and dead since. If it is someone living, take it out")
        if CONTACT.search(text):
            fail("contact", rid, f"{key} holds an email address or a phone number")
    for n, where in unsure.items():
        notes.append(f"the first name of {n}, who is living, stands beside a date, a place or a detail in {len(where)} texts. Someone who has died shares that name. "
                     f"Read them: {', '.join(sorted(set(where))[:12])}")
    everything = " | ".join(flat(t) for t in strings(F))
    for n in private:
        if flat(n).strip() and flat(n) in everything:
            fail("do-not-publish", n, f"'{n}' is in research/do-not-publish.txt and is in the public data. Take it out of data/.")


def lines(path):
    """Lines of a text file without comments (from ' # ' to the end, or a whole line starting with #) and blanks."""
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return [t for t in (x.split(" # ")[0].strip() for x in f if not x.startswith("#")) if t]


def read_merge_log(path):
    """The warnings and unapplied links in what merge.py printed, with the numbers it claimed as a cross-check."""
    with open(path, encoding="utf-8") as f:
        text = f.read()
    found = []
    for title in ("Warnings",):
        m = re.search(rf"^{title} \((\d+)\):\n((?:  .*\n?)*)", text, re.M)
        if m:
            got = [x.strip() for x in m.group(2).splitlines() if x.strip()]
            if len(got) != int(m.group(1)):
                raise ValueError(f"merge.py said {title} ({m.group(1)}) but {len(got)} could be read")
            found += got
    if "Wrote " not in text:
        raise ValueError("merge.py did not say that it wrote the data")
    return found


def gate(F, warnings, known, allowed, before, removal, raw_people, checks, private=()):
    """Returns (problems, exceptions used, notes)."""
    bad, used, notes = [], [], []

    def fail(rule, key, msg):
        if f"{rule} {key}" in allowed and rule not in NEVER:
            used.append(f"{rule} {key}")
        else:
            bad.append(f"[{rule}] {msg}" + ("" if rule in NEVER else f"   (key: {rule} {key})"))
    P, S, L, A = ({x["id"]: x for x in F[k]} for k in ("people", "sources", "places", "artifacts"))

    # 1. Living people: id, name, sex, family links and the flag. The rest of the record must be there but empty.
    for p in F["people"]:
        if not p["living"]:
            continue
        i = p["id"]
        extra = [k for k in ("born", "died") if any(p[k].values())] + [k for k in ("bio", "sources") if p[k]]
        extra += [k for k in p if k not in ALLOWED["people"].split()] + (["status"] if p["status"] != "confirmed" else [])
        extra += [f"spouses.{k}" for s in p["spouses"] for k, v in s.items() if k != "id" and v]
        if extra:
            fail("living", i, f"{i} is living and carries more than a name and family links: {', '.join(extra)}")
        for q in F["people"]:
            if any(s.get("id") == i and (s.get("date") or s.get("place")) for s in q["spouses"]):
                fail("living", i, f"{q['id']} gives a date or place for a marriage to {i}, who is living")
        if re.search(r"\d", p["name"]):
            fail("living", i, f"{i} is living and has a number in the name")
    adult = {}
    for name, r in raw_people:
        dates = [k for k in ("born", "died", "events", "bio", "sources") if (any(r[k].values()) if isinstance(r.get(k), dict) else r.get(k))]
        if P.get(r.get("id"), {}).get("living") and dates:      # merge.py blanks these, but they should not be in the data at all
            fail("living", r["id"], f"{r['id']} is living, and {name} holds more than a name and family links: {', '.join(dates)}")
        if "adult" in r:
            adult[r.get("id")] = r["adult"]
            if r["adult"] not in (True, "yes"):
                fail("under-18", r.get("id"), f"{r.get('id')} in {name} is marked as under 18 or not known to be an adult. Leave them out entirely.")
    for i, p in P.items():
        if p["living"] and i not in adult:
            fail("under-18", i, f"{i} is living, and the data does not say \"adult\": true. Say it if it is so. If not, leave them out entirely.")
    for kind, recs in (("story", F["stories"]), ("picture", F["artifacts"])):
        for r in recs:
            for i in r.get("people") or []:
                if P.get(i, {}).get("living"):
                    fail("living", i, f"{kind} {r['id']} lists {i}, who is living. Living people are shown by name in the tree and nowhere else.")

    # 2. Pictures ------------------------------------------------------------------------------------------------
    for a in F["artifacts"]:
        src = a.get("source") or {}
        for f in (a["file"], a.get("thumb") or ""):
            if NOT_PUBLIC_FILE.match(os.path.basename(f)):
                fail("picture", a["id"], f"{a['id']}: {f} was saved for checking only")
        where = " ".join(str(v) for v in [*src.values(), S.get(src.get("id"), {}).get("url", "")])
        if not where.strip():
            fail("picture", a["id"], f"{a['id']}: the picture has no source. Say where it comes from, or 'family photograph' as the title of the source.")
        m = CLOSED_HOST.search(where)
        if m:
            fail("picture", a["id"], f"{a['id']}: the picture comes from {m.group(0)}, which does not allow republishing")

    scan(F, private, fail, notes)

    # 3. Fields that must not be public ----------------------------------------------------------------------------
    for kind, names in ALLOWED.items():
        for r in F[kind]:
            for k in r:
                if k not in names.split() and k not in PRIVATE:
                    fail("field", f"{kind}.{k}", f"{kind} {r['id']}: the field '{k}' is not one the site uses. If it should be public, add it to tools/gates.py")

    def walk(o, where):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in PRIVATE:
                    fail("private", k, f"{where}: the private field '{k}' is in the public data")
                walk(v, where)
        elif isinstance(o, list):
            for v in o:
                walk(v, where)
    for kind in ALLOWED:
        for r in F[kind]:
            walk(r, f"{kind} {r['id']}")
    walk([F["summary"], F["config"], F["meta"]], "summary, config or meta")

    # 4. Merge warnings ----------------------------------------------------------------------------------------------
    for w, n in (collections.Counter(warnings) - collections.Counter(known)).items():
        bad.append(f"[warning] merge.py printed a warning that is not in data/known-warnings.txt: {w}")
    gone = collections.Counter(known) - collections.Counter(warnings)
    if gone:
        notes.append("no longer printed, so it can come out of data/known-warnings.txt: " + " | ".join(gone))

    # 5. Counts ---------------------------------------------------------------------------------------------------------
    now = {k: len(F[k]) for k in COUNTED}
    for k in COUNTED:
        if now[k] < before.get(k, 0):
            if removal:
                notes.append(f"{k}: {before[k]} before, {now[k]} now, removed on purpose: {removal}")
            else:
                bad.append(f"[counts] {k}: {before[k]} in the last committed build, {now[k]} now. Something was lost. For a deliberate removal "
                           'run with --removal "the reason"')
        if len({x["id"] for x in F[k]}) != now[k]:
            bad.append(f"[counts] {k}: an id is used twice")

    # 6. References and ages ----------------------------------------------------------------------------------------------
    def ref(owner, what, i, pool):
        if i and i not in pool:
            fail("reference", f"{owner} {i}", f"{owner}: {what} {i} does not exist")
    sid = lambda s: s.get("id") if isinstance(s, dict) else s
    for p in F["people"]:
        for side in ("father", "mother"):
            ref(p["id"], side, p[side], P)
        for s in p["spouses"]:
            ref(p["id"], "spouse", s.get("id"), P)
            if not s.get("id"):
                fail("reference", f"{p['id']} spouse", f"{p['id']}: a spouse has no id. Give them a record of their own, or leave them out.")
        for s in p["sources"]:
            ref(p["id"], "source", sid(s), S)
    for a in F["artifacts"]:
        ref(a["id"], "source", (a.get("source") or {}).get("id"), S)
        ref(a["id"], "place", a.get("place"), L)
        for i in a["people"]:
            ref(a["id"], "person", i, P)
        for f in (a["file"], a["thumb"]):
            if not os.path.isfile(f"{B}/site/{f}"):
                fail("reference", f"{a['id']} {f}", f"{a['id']}: the file {f} does not exist")
    for s in F["stories"]:
        ref(s["id"], "place", s.get("place"), L)
        ref(s["id"], "artifact", s.get("artifact"), A)
        for i in s["people"]:
            ref(s["id"], "person", i, P)
        for i in s.get("sources") or []:
            ref(s["id"], "source", sid(i), S)

    def span(text):
        """(earliest, latest) year, also for a date in words."""
        got = years(split_fact(text)[0])
        if got == (None, None):
            m = re.search(r"\b(1\d{3}|20\d\d)\b", text or "")
            got = (int(m.group(1)),) * 2 if m else got
        return got
    for p in F["people"]:
        lo, hi = span(p["born"]["date"])
        for side in ("father", "mother"):
            q = P.get(p[side])
            if not q:
                continue
            qlo, qhi = span(q["born"]["date"])
            child, parent, key = lo or hi, qlo or qhi, f"{p['id']} {side}"
            if child and parent and not 13 <= child - parent <= 75:
                fail("age", key, f"{p['id']}, born {p['born']['date']}: the {side} {q['id']} was born {q['born']['date']}, so was {child - parent}")
            end = span(q["died"]["date"])[1]
            if lo and end and lo > end + 1:
                fail("age", key, f"{p['id']}, born {p['born']['date']}: the {side} {q['id']} had died {q['died']['date']}")
    stale = set(allowed) - set(used)
    if stale:
        notes.append("no longer needed in data/gates-allow.txt: " + ", ".join(sorted(stale)))
    if used:
        notes.append("accepted exceptions used: " + ", ".join(sorted(set(used))))
    maybe = index_text(F)[2]
    for i in maybe:
        fail("maybe-living", i, f"{i} has no death on record and nothing shows a birth over 110 years ago, so counts as living. Find the death, give a date that "
             "shows it ('bef 1900'), or mark them as living, by name only.")

    row = {(c.get("about"), c.get("link"), c.get("to") or ""): c for c in checks}
    flat = {i: {"born": p["born"]["date"], "died": p["died"]["date"], "father": p["father"], "mother": p["mother"]} for i, p in P.items()}
    kids = children_of(flat)
    for i, p in P.items():
        latest = latest_birth(i, flat, kids)
        if p["living"] or i in maybe or latest is None or latest < THIS_YEAR - YEARS:
            continue
        c = row.get((i, "death", ""), {})
        if not p["sources"] or c.get("verdict") not in ("confirmed", "corrected"):
            fail("recent-death", i, f"{i} may have been born as late as {latest}. To be shown as someone who has died, they need a source for the death and a row "
                 "with the link 'death' in data/checks.json. Otherwise mark them as living, by name only.")

    solid = lambda ids: any(S.get(sid(s), {}).get("kind") not in (None, "family", "tree") for s in ids)
    for i, p in P.items():
        if not p["living"] and not solid(p["sources"]):
            fail("no-record", i, f"{i} has no source that is a record. What the family remembers and other people's trees are leads: keep them in research/ until a record is found.")

    # 7. Nobody's parent goes on the tree unchecked. data/checks.json holds one row for each parent link between two people who have died.
    for p in F["people"]:
        for side in ("father", "mother"):
            q = P.get(p[side])
            if not q:
                continue
            c, key = row.get((p["id"], side, q["id"])), f"{p['id']} {side}"
            if c and c.get("grade_after") == "PROVEN" and not solid(c.get("sources") or []):
                fail("unchecked", key, f"{p['id']}: the link to the {side} is PROVEN, but its check row cites no source in the data that is a record")
            if q["living"] or p["living"]:                        # may rest on the family's word, and is then shown as such
                sure = bool(c) and c.get("grade_after") == "PROVEN" and c.get("verdict") in ("confirmed", "corrected")
                if (side in (p.get("told") or [])) == sure:
                    fail("unchecked", key, f"{p['id']}: the link to the {side} is not marked the way data/checks.json says")
                if c and c.get("verdict") == "wrong":
                    fail("unchecked", key, f"{p['id']}: the check of the {side} came back wrong. Take the link out.")
                if not c or not sure:
                    continue
            if not c:
                fail("unchecked", key, f"{p['id']}: the {side}, {q['id']}, has no row in data/checks.json. Have the link checked as guide/references/checker.md says.")
            elif c.get("verdict") not in ("confirmed", "corrected", "not confirmed", "not checked") or c.get("grade_after") not in ("PROVEN", "LIKELY"):
                fail("unchecked", key, f"{p['id']}: the check of the {side} came back '{c.get('verdict')}', graded '{c.get('grade_after')}'. Take the link out.")
            elif c["grade_after"] == "PROVEN" and (c["verdict"] not in ("confirmed", "corrected") or not str(c.get("read") or "").strip() or c.get("seen_as") not in ("image", "index", "snippet")):
                fail("unchecked", key, f"{p['id']}: the link to the {side} is PROVEN, but its check row does not show that a record was opened and read")
            elif c["grade_after"] == "LIKELY" and q["status"] == p["status"] == "confirmed":
                fail("unchecked", key, f"{p['id']}: the link to the {side} is only LIKELY, so {q['id']} should have the status open (or compiled)")
    for i, p in P.items():                                        # asked for by the process, and only reminded of here
        for m in p["spouses"]:
            q = P.get(m.get("id"))
            if q and not p["living"] and not q["living"] and (m.get("date") or m.get("place")) and not ((i, "spouse", m["id"]) in row or (m["id"], "spouse", i) in row):
                notes.append(f"the marriage of {i} and {m['id']} has a date or place and no row with the link 'spouse' in data/checks.json")
    return bad, notes, now


def committed_counts():
    """From the last commit if there is one, so that a trial build in between cannot move the mark."""
    r = subprocess.run(["git", "-C", B, "show", "HEAD:./data/build-counts.json"], capture_output=True, text=True)
    if r.returncode == 0:
        return json.loads(r.stdout)
    if os.path.exists(COUNTS):
        with open(COUNTS, encoding="utf-8") as f:
            return json.load(f)
    return {}


def raw_people():
    """Every person record as written in data/, before merge.py takes private fields out."""
    for n in sorted(os.listdir(B + "/data")):
        if re.fullmatch(r"people(-.*)?\.json", n):
            with open(f"{B}/data/{n}", encoding="utf-8") as f:
                d = json.load(f)
            for r in d if isinstance(d, list) else d.get("people", list(d.values())):
                if isinstance(r, dict):
                    yield n, r
    with open(B + "/data/overrides.json", encoding="utf-8") as f:
        for o in json.load(f):
            yield "overrides.json", dict(o.get("set", {}), id=o["id"])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--removal", default="", help="the reason, when records are being taken off on purpose")
    a = ap.parse_args()
    if not os.path.exists(MERGE_LOG) or os.path.getmtime(MERGE_LOG) < os.path.getmtime(B + "/site/data.js"):
        sys.exit("GATES: no record of what merge.py printed for this build. Run tools/build.py, which keeps it.")
    cfg, before = config.load(), committed_counts()
    if before.get("demo") and not cfg.get("demo"):           # the demo family has been cleared, so its numbers mean nothing here
        before = {}
    if not os.path.isfile(PRIVATE_NAMES):
        sys.exit("GATES: research/do-not-publish.txt is missing. It lists names that must never be published, and may hold only comments. Put it back.")
    private, checks = lines(PRIVATE_NAMES), []
    for n in sorted(os.listdir(B + "/data")):
        if re.fullmatch(r"checks(-.*)?\.json", n):
            with open(f"{B}/data/{n}", encoding="utf-8") as f:
                checks += json.load(f)
    bad, notes, now = gate(load_site(B + "/site/data.js"), read_merge_log(MERGE_LOG), lines(B + "/data/known-warnings.txt"),
                           lines(B + "/data/gates-allow.txt"), before, a.removal.strip(), list(raw_people()), checks, private)
    for n in notes:
        print("note: " + n)
    if bad:
        print(f"GATES: {len(bad)} failed")
        print("\n".join("  - " + x for x in bad))
        return 1
    with open(COUNTS, "w", encoding="utf-8") as f:
        json.dump(dict(now, demo=True) if cfg.get("demo") else now, f, indent=1)
        f.write("\n")
    print("GATES: all passed. " + ", ".join(f"{v} {k}" for k, v in now.items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
