#!/usr/bin/env python3
"""Clear the invented demo family and start a real, empty tree with one person at the centre.

  python3 tools/start_fresh.py --name "Full Name" --called "First name" --sex F --title "The ... family tree" [--owner "Name"]

The person at the centre is a living adult, so only the name goes in. It removes the demo's people, sources, places, pictures and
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
    a = ap.parse_args()
    cfg = config.load()
    if not cfg.get("demo"):
        sys.exit("STOPPED: this is not the demo any more, so nothing was cleared.")
    plain = "".join(c for c in unicodedata.normalize("NFKD", a.name.lower()) if not unicodedata.combining(c))
    words = re.findall(r"[a-z]+", plain.replace("'", "").replace("\u2019", ""))
    pid = "-".join([words[-1], *words[:1]]) if len(words) > 1 else "centre-" + (words[0] if words else "person")
    for f in glob.glob(B + "/data/*.json"):
        os.remove(f)
    for folder in ("site/img", "public", "scratch"):         # scratch/ holds screenshots of the demo
        shutil.rmtree(f"{B}/{folder}", ignore_errors=True)
    if os.path.exists(B + "/family-tree.html"):              # the demo's
        os.remove(B + "/family-tree.html")
    os.makedirs(B + "/site/img")
    open(B + "/site/img/.gitkeep", "w").close()
    blank = {"date": "", "place": ""}
    save("data/people.json", [{"id": pid, "name": a.name.strip(), "sex": a.sex, "born": blank, "died": blank, "father": None, "mother": None, "spouses": [],
                               "bio": "", "status": "confirmed", "sources": [], "living": True, "adult": True}])
    for n in ("sources", "places", "artifacts", "stories", "highlights", "checks", "overrides"):
        save(f"data/{n}.json", [])
    save("data/summary.json", {"title": a.title, "intro": "", "sections": [], "notes": []})
    called = a.called.strip() or a.name.split()[0]
    save("family.config.json", {k: v for k, v in dict(cfg, title=a.title, centre=pid, centre_called=called, owner=a.owner.strip() or called, site_address="",
                                repository="", guide="", share_form="copy", family_starts=[], demo=False).items()})
    print(f"The demo is gone. {a.name} is at the centre, as {pid}. Next: python3 tools/build.py --publish, which writes family-tree.html")


if __name__ == "__main__":
    main()
