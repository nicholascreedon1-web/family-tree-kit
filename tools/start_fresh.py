#!/usr/bin/env python3
"""Clear the invented demo family and start a real, empty tree with one person at the centre.

  python3 tools/start_fresh.py --name "Full Name" --called "First name" --sex F --title "The ... family tree" [--owner "Name"]
  python3 tools/start_fresh.py --name "Full Name" --sex M --title "..." --died [--born 1872]     for a tree about someone who has died

The person at the centre is usually a living adult, so only the name goes in. With --died they go in as someone who has died, and
then they need their dates and a record like everyone else who has died, which the build will ask for. It removes the demo's people, sources, places, pictures and
stories, the built site and its screenshots, and fills in family.config.json, with "Share what you know" set to copy the words, which works without any host. It works once: when the demo is gone it refuses to run."""
import argparse, glob, json, os, re, shutil, sys, unicodedata
import config
B = config.B


def save(path, o):
    with open(f"{B}/{path}", "w", encoding="utf-8") as f:
        json.dump(o, f, indent=1, ensure_ascii=False)
        f.write("\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--name", required=True)
    ap.add_argument("--called", default="", help="what the family calls them")
    ap.add_argument("--sex", required=True, choices=("M", "F"))
    ap.add_argument("--title", required=True, help="the title of the site")
    ap.add_argument("--owner", default="", help="who keeps the tree, as relatives know them. The person at the centre if left out")
    ap.add_argument("--died", action="store_true", help="the person at the centre has died")
    ap.add_argument("--born", default="", metavar="YEAR", help="with --died: the year of birth, which goes into the id")
    a = ap.parse_args()
    cfg = config.load()
    if not cfg.get("demo"):
        sys.exit("STOPPED: this is not the demo any more, so nothing was cleared.")
    plain = "".join(c for c in unicodedata.normalize("NFKD", a.name.lower()) if not unicodedata.combining(c))
    words = re.findall(r"[a-z]+", plain.replace("'", "").replace("\u2019", ""))
    pid = "-".join([words[-1], *words[:1]]) if len(words) > 1 else "centre-" + (words[0] if words else "person")
    if a.born and not (a.died and re.fullmatch(r"\d{4}", a.born)):
        sys.exit("STOPPED: --born is a year of four figures and goes with --died. Nothing was cleared.")
    if a.died:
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
    if not a.died:
        person["adult"] = True
    save("data/people.json", [person])
    for n in ("sources", "places", "artifacts", "stories", "highlights", "checks", "overrides"):
        save(f"data/{n}.json", [])
    save("data/summary.json", {"title": a.title, "intro": "", "sections": [], "notes": []})
    called = a.called.strip() or a.name.split()[0]
    save("family.config.json", {k: v for k, v in dict(cfg, title=a.title, centre=pid, centre_called=called, owner=a.owner.strip() or called, site_address="",
                                repository="", guide="", share_form="copy", family_starts=[], demo=False).items()})
    print(f"The demo is gone. {a.name} is at the centre, as {pid}. Next: python3 tools/build.py --publish, which writes family-tree.html")
    if a.died:
        print("They are in as someone who has died. Give them their dates and at least one record in data/people.json and data/sources.json "
              "before the first build, or the build will stop and ask for them.")


if __name__ == "__main__":
    main()
