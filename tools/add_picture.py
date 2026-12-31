#!/usr/bin/env python3
"""Put a picture on the tree: a screenshot, a scan, a record image from any site, or a family photograph.

  python3 tools/add_picture.py <picture> --title "Census of 1900, the Berg household" --from "<where it came from>" \\
          --people berg-anna-1850 berg-olaf-1848 [--caption "One sentence."] [--look "Line 12: Gideon, son"] [--date 1900-06] [--kind record]

--from    the id of a source in data/sources*.json, a web address, or plain words such as "Family photograph, from Aunt May's album"
--people  the ids of the people it is about, as they stand in data/people*.json
--look    what to look at and what it proves, as "Label: note". Give it two to four times
--kind    record, newspaper, "book page", photograph, portrait, postcard or map
--page, --place (an id from data/places*.json), --transcription and --id can be given too
--replace put a better picture in place of the one with the same id, and keep every other part of its entry that is not given again

It turns the picture upright, saves it as a jpg in site/img/ without hidden data such as where a photo was taken, and adds the entry to
data/artifacts.json. The size and the small copy are made by the build. Afterwards run python3 tools/build.py --publish.
Cover or crop out living people first."""
import argparse, glob, json, os, re, sys, unicodedata
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILE, KINDS = B + "/data/artifacts.json", ("record", "newspaper", "book page", "photograph", "portrait", "postcard", "map")


def records(kind):
    """{id: (file, record)} from data/<kind>.json and data/<kind>-*.json"""
    out = {}
    for path in sorted(glob.glob(f"{B}/data/{kind}.json") + glob.glob(f"{B}/data/{kind}-*.json")):
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
        for r in d if isinstance(d, list) else d.get(kind, []):
            out.setdefault(r.get("id"), (path, r))
    return out


def slug(text):
    t = "".join(c for c in unicodedata.normalize("NFKD", text.lower()) if not unicodedata.combining(c))
    return "-".join(re.findall(r"[a-z0-9]+", t)[:6]) or "picture"


def note(text):
    """'Line 12: Gideon, son' becomes a label and its text."""
    label, colon, rest = text.partition(": ")
    return {"label": label.strip(), "text": rest.strip()} if colon and rest.strip() and len(label) <= 50 else {"label": "", "text": text.strip()}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("picture")
    ap.add_argument("--title", default="")
    ap.add_argument("--from", dest="origin", default="", metavar="SOURCE")
    ap.add_argument("--people", nargs="*", default=None, metavar="ID")
    ap.add_argument("--caption")
    ap.add_argument("--look", action="append")
    ap.add_argument("--date")
    ap.add_argument("--kind", choices=KINDS)
    ap.add_argument("--page", default="")
    ap.add_argument("--place")
    ap.add_argument("--transcription")
    ap.add_argument("--id", default="")
    ap.add_argument("--replace", action="store_true")
    a = ap.parse_args()
    try:
        from PIL import Image, ImageOps
    except ImportError:
        sys.exit("Pillow is missing. Run: python3 -m pip install pillow")
    people, sources, places, have = (records(k) for k in ("people", "sources", "places", "artifacts"))
    pid = a.id or "a-" + slug(a.title)
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", pid):
        sys.exit("--id should be lower case letters, numbers and hyphens")
    old = have.get(pid, (FILE, {}))[1] if a.replace else {}
    if a.replace and not old:
        sys.exit(f"STOPPED: there is no picture with the id {pid} to replace. Ids: {', '.join(have) or 'none yet'}")
    if pid in have and not a.replace:
        sys.exit(f"STOPPED: there is already a picture with the id {pid}. Give this one another --id, or --replace that one.")
    who, wrong = old.get("people", []) if a.people is None else list(dict.fromkeys(a.people)), []
    if not a.title.strip() and not old:
        wrong.append("--title is needed")
    for i in who:
        if i not in people:
            near = [q for q in people if q.split("-")[0] == i.split("-")[0]]
            wrong.append(f"there is no person {i} in data/." + (f" Did you mean {', '.join(near[:6])}?" if near else ""))
        elif people[i][1].get("living"):
            wrong.append(f"{i} is living. Living people are shown by name in the tree and are not listed on pictures.")
    if a.place and a.place not in places:
        wrong.append(f"there is no place {a.place} in data/places.json")
    if wrong:
        sys.exit("STOPPED, nothing was added:\n  " + "\n  ".join(wrong))
    said = a.origin.strip()
    if said in sources:
        source = {"id": said}
    else:
        m = re.search(r"https?://\S+", said)
        words = (said.replace(m.group(0), "") if m else said).strip(" ,;:()")
        source = {k: v for k, v in (("title", words or (a.title or old.get("title", "") if m else "")), ("url", m.group(0).rstrip(".,;)") if m else "")) if v}
    if a.page and source:
        source["page"] = a.page
    file = old.get("file") or f"img/{pid}.jpg"
    if not re.search(r"\.jpe?g$", file, re.I) or not old and os.path.exists(f"{B}/site/{file}"):
        if not old:
            sys.exit(f"STOPPED: site/{file} is already there. Give this one another --id.")
        file = f"img/{pid}.jpg"
    try:
        with Image.open(a.picture) as im:
            im = ImageOps.exif_transpose(im)
            if im.mode in ("RGBA", "LA", "PA") or "transparency" in im.info:           # white behind anything see-through
                im = im.convert("RGBA")
                white = Image.new("RGBA", im.size, "white")
                im = Image.alpha_composite(white, im)
            im = im.convert("RGB")
    except (OSError, ValueError) as e:
        sys.exit(f"STOPPED, nothing was added: the picture cannot be read: {e}. A jpg, png or webp works.")
    rec = {**{"id": pid, "file": file, "title": "", "date": "", "kind": "record", "source": {}, "people": who, "place": None, "caption": "", "reading": [], "transcription": ""}, **old}
    rec.update(file=file, people=who)
    for k, v in (("title", a.title.strip()), ("date", a.date), ("kind", a.kind), ("source", source), ("place", a.place), ("caption", a.caption),
                 ("reading", [note(t) for t in a.look] if a.look else None), ("transcription", a.transcription)):
        if v:
            rec[k] = v
    path = have[pid][0] if old else FILE                       # the entry stays in the file it came from
    recs = []
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            whole = json.load(f)
        recs = whole if isinstance(whole, list) else whole.get("artifacts", [])
    else:
        whole = recs
    if old:
        recs[next(n for n, r in enumerate(recs) if r.get("id") == pid)] = rec
    else:
        recs.append(rec)
    os.makedirs(B + "/site/img", exist_ok=True)
    im.save(f"{B}/site/{file}", "JPEG", quality=90)            # a new picture carries no hidden data
    with open(path + ".part", "w", encoding="utf-8") as f:
        json.dump(whole, f, indent=1, ensure_ascii=False)
        f.write("\n")
    os.replace(path + ".part", path)
    print(f"{'Replaced' if old else 'Added'} {pid}: site/{file}, {im.width} x {im.height}, about {', '.join(who) or 'nobody yet'}")
    if not rec["source"]:
        print("WARNING: there is no note of where it came from. Give it with --from, and --replace.")
    print("Next: python3 tools/build.py --publish")


if __name__ == "__main__":
    main()
