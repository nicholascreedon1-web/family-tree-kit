#!/usr/bin/env python3
"""Clear the invented demo family and start a real, empty tree with one person at the centre.

  python3 tools/start_fresh.py --name "Full Name" --family-name "Name" --called "First name" --title "The ... family tree" [--owner "Name"]
  python3 tools/start_fresh.py --name "Full Name" --title "..." --died [--born 1872]     for a tree about someone who has died

--name is the name as the family says it, in any script. --family-name is the part that names the line, wherever it stands. An id has plain
letters only, so a name with no Latin letters needs --id, for example --id chen-wei. --sex F or M is optional.

The person at the centre is usually a living adult, so only the name goes in. With --died they go in as someone who has died, and
then they need their dates and a record like everyone else who has died, which the build will ask for. It removes the demo's people, sources, places, pictures and
stories, the built site and its screenshots, and fills in family.config.json, with "Share what you know" set to copy the words, which works without any host. It works once: when the demo is gone it refuses to run."""
import argparse, glob, json, os, re, shutil, sys
import config
B = config.B
sys.path.insert(0, B + "/guide/scripts")
from validate_packet import ID, latin


def save(path, o):
    with open(f"{B}/{path}", "w", encoding="utf-8") as f:
        json.dump(o, f, indent=1, ensure_ascii=False)
        f.write("\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--name", required=True)
    ap.add_argument("--called", default="", help="what the family calls them")
    ap.add_argument("--family-name", default="", help="the family name, as the family gives it. Never guessed when it is given")
    ap.add_argument("--id", default="", help="the id, in plain letters, when the name has none or another id is better")
    ap.add_argument("--sex", default="", choices=("M", "F", ""), help="optional")
    ap.add_argument("--title", required=True, help="the title of the site")
    ap.add_argument("--owner", default="", help="who keeps the tree, as relatives know them. The person at the centre if left out")
    ap.add_argument("--died", action="store_true", help="the person at the centre has died")
    ap.add_argument("--born", default="", metavar="YEAR", help="with --died: the year of birth, which goes into the id")
    a = ap.parse_args()
    cfg = config.load()
    if not cfg.get("demo"):
        sys.exit("STOPPED: this is not the demo any more, so nothing was cleared.")
    plain = lambda t: re.findall(r"[a-z]+", latin(t).lower().replace("'", "").replace("\u2019", ""))
    words, family = plain(a.name), plain(a.family_name)
    if a.family_name.strip() and a.family_name.strip() not in a.name:
        sys.exit(f"STOPPED: the family name '{a.family_name}' should be a part of --name, written the same way. Nothing was cleared.")
    given = [w for w in words if w not in family] if family else words[:1]
    if a.id and (not ID.match(a.id) or not a.died and re.search(r"\d", a.id)):
        sys.exit("STOPPED: --id is lower case plain letters with hyphens, like chen-wei, and has no number for someone living. Nothing was cleared.")
    if not a.id and any(c.isalpha() and not c.isascii() for c in latin(a.name)):
        sys.exit("STOPPED: the name has letters that have no plain Latin form here. Add --id with the id to use, like --id chen-wei. Nothing was cleared.")
    pid = a.id or ("-".join([*(family or words[-1:]), *given[:1]]) if len(words) > 1 else "centre-" + (words[0] if words else "person"))
    if a.born and not (a.died and re.fullmatch(r"\d{4}", a.born)):
        sys.exit("STOPPED: --born is a year of four figures and goes with --died. Nothing was cleared.")
    if a.died and not a.id:
        pid += "-" + (a.born or "u")
    for f in glob.glob(B + "/data/*.json"):
        os.remove(f)
    for folder in ("site/img", "public", "scratch"):         # scratch/ holds screenshots of the demo
        shutil.rmtree(f"{B}/{folder}", ignore_errors=True)
    if os.path.exists(B + "/family-tree.html"):              # the demo's
        os.remove(B + "/family-tree.html")
    os.makedirs(B + "/site/img")
    open(B + "/site/img/.gitkeep", "w").close()
    blank = {"date": "", "place": ""}
    person = {"id": pid, "name": a.name.strip(), "sex": a.sex, "born": {"date": a.born, "place": ""} if a.died else blank, "died": blank, "father": None,
              "mother": None, "spouses": [], "bio": "", "status": "confirmed", "sources": [], "living": not a.died}
    if a.family_name.strip():
        person["family_name"] = a.family_name.strip()
    if not a.died:
        person["adult"] = True
    save("data/people.json", [person])
    for n in ("sources", "places", "artifacts", "stories", "highlights", "checks", "overrides"):
        save(f"data/{n}.json", [])
    save("data/summary.json", {"title": a.title, "intro": "", "sections": [], "notes": []})
    rest = [w for w in a.name.split() if w not in a.family_name.split()]
    called = a.called.strip() or (rest or a.name.split())[0]
    save("family.config.json", {k: v for k, v in dict(cfg, title=a.title, centre=pid, centre_called=called, owner=a.owner.strip() or called, site_address="",
                                repository="", guide="", share_form="copy", family_starts=[], demo=False).items()})
    print(f"The demo is gone. {a.name} is at the centre, as {pid}. Next: python3 tools/build.py --publish, which writes family-tree.html")
    if a.died:
        print("They are in as someone who has died. Give them their dates and at least one record in data/people.json and data/sources.json "
              "before the first build, or the build will stop and ask for them.")


if __name__ == "__main__":
    main()
