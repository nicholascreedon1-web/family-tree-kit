#!/usr/bin/env python3
"""Check a pull request that hands in a research packet. Used by .github/workflows/validate-packet.yml and by the maintainer.

  python3 tools/check_pr.py --files <list> --contribution <folder> [--comment <file to write>]

--files is one JSON object per line with "filename" and "status", as `gh api repos/.../pulls/N/files --jq '.[] | {filename, status}'`
prints it. --contribution is a checkout of the contributor's branch. It is only read: the validator, the index and the list of
existing packets all come from the project this script sits in. Exits 1 if anything has to be fixed. Standard library only."""
import argparse, json, os, re, subprocess, sys
B = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
FOLDER = re.compile(r"packets/(\d{4}-\d\d-\d\d-[a-z0-9]+(?:-[a-z0-9]+)*)/([^/]+)")
PICTURE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*\.(jpe?g|png|webp)", re.I)
INDEX = B + "/data/tree-index-full.tsv"
MAX = 25_000_000


def look(files, root):
    """(problems, notes, output of the validator)"""
    bad, notes, folders, pictures, packets = [], [], set(), [], []
    for f in files:
        name = f["filename"]
        m = FOLDER.fullmatch(name)
        if not m:
            bad.append(f"{name} is outside a packet folder. A contribution may only add packets/<yyyy-mm-dd>-<surname>/packet.json and "
                       "pictures beside it. Take this file out of the branch.")
            continue
        folders.add(m.group(1))
        path = os.path.join(root, name)
        if f["status"] != "added":
            bad.append(f"{name} is {f['status']}, and only new files may be handed in. For more on the same line, use a new folder with a new date.")
        elif os.path.islink(path) or not os.path.isfile(path) or not os.path.realpath(path).startswith(os.path.realpath(root) + os.sep):
            bad.append(f"{name} is not an ordinary file")
        elif os.path.getsize(path) > MAX:
            bad.append(f"{name} is over {MAX // 1_000_000} MB")
        elif m.group(2) == "packet.json":
            packets.append(name)
        elif not PICTURE.fullmatch(m.group(2)):
            bad.append(f"{name}: only packet.json and pictures (jpg, png, webp, with plain letters in the name) may be handed in")
        elif re.match(r"fs-|check-only", m.group(2), re.I):
            bad.append(f"{name} was saved for checking only and may not be handed in")
        else:
            pictures.append(name)
    if len(folders) > 1:
        bad.append("More than one packet folder: " + ", ".join(sorted(folders)) + ". Use one pull request for each.")
    for d in sorted(folders):
        if os.path.exists(f"{B}/packets/{d}"):
            bad.append(f"packets/{d} is already on the main branch. Use a new folder name.")
        if f"packets/{d}/packet.json" not in {f["filename"] for f in files}:
            bad.append(f"packets/{d} has no packet.json")
    report = ""
    for name in packets:
        r = subprocess.run([sys.executable, "-I", f"{B}/guide/scripts/validate_packet.py", os.path.join(root, name), "--index", INDEX],
                           capture_output=True, text=True)
        report += f"{name}\n{r.stdout}{r.stderr[-1500:]}\n"
        if r.returncode:
            bad.append(f"{name}: the validator found errors, listed below")
            continue
        try:                                                    # the pictures handed in are the ones the packet says may be published
            with open(os.path.join(root, name), encoding="utf-8-sig") as f:
                listed = {m["file"]: m.get("may_publish") for m in json.load(f)["images"]}
        except (ValueError, KeyError, TypeError):
            bad.append(f"{name}: should be plain JSON, without code fences around it")
            continue
        have = {os.path.basename(p) for p in pictures if os.path.dirname(p) == os.path.dirname(name)}
        for p in sorted(have):
            if listed.get(p) is not True:
                bad.append(f"{p} is handed in, but packet.json does not list it under images with may_publish true. List it or take it out.")
        for p, may in listed.items():
            if may is True and p not in have:
                notes.append(f"images lists {p} as publishable, but the file is not in the folder")
    return bad, notes, report


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--files", required=True)
    ap.add_argument("--contribution", required=True)
    ap.add_argument("--comment")
    a = ap.parse_args()
    with open(a.files, encoding="utf-8") as f:
        files = [json.loads(x) for x in f if x.strip()]
    bad, notes, report = look(files, a.contribution)
    if not files:
        bad = ["The pull request changes no files"]
    text = ["**Automatic check: " + ("something has to be fixed**" if bad else "the form is fine**"), ""]
    text += ["Fix these on the same branch and push again. The check runs again by itself." if bad else
             "Nothing more to do. The maintainer rechecks every link against its record before anything goes on the tree.", ""]
    quote = lambda s: s.replace("~~~", "~ ~ ~")                  # what follows can hold the packet's own words
    text += ["~~~text", *("- " + quote(x) for x in bad), *("- note: " + quote(x) for x in notes), "", quote(report)[:55_000].rstrip(), "~~~"]
    out = "\n".join(text) + "\n"
    if a.comment:
        with open(a.comment, "w", encoding="utf-8") as f:
            f.write(out)
    print(out)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
