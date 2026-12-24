#!/usr/bin/env python3
"""Copy the contributor guide into a clone of a second, public repository, for relatives who have no access to this one.

  python3 tools/sync_public.py <path to the clone>

It copies guide/ (GUIDE.md, references, assets, scripts) with PUBLIC-README.md as README.md, filled in from family.config.json,
and writes the index in its public form from the built site/data.js. Nothing else in the clone is touched, and nothing is
committed or pushed. It stops, with the clone unchanged, if a living person's name or id would become public. Rows of
in-progress.md that name someone living are left out. The same input always gives the same files."""
import os, re, shutil, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, B + "/guide/scripts")
import config
from gates import PRIVATE_NAMES, flat as plain, lines
from make_index import index_text, load_site
GUIDE = B + "/guide"
PARTS = ("references", "assets", "scripts")
KEEP = re.compile(r"\.(md|py|json|tsv)$")


def gather(F):
    """{path in the public repository: bytes}"""
    out = {"README.md": "PUBLIC-README.md", "GUIDE.md": "GUIDE.md"}
    for part in PARTS:
        for folder, dirs, names in os.walk(f"{GUIDE}/{part}"):
            dirs[:] = sorted(d for d in dirs if d != "__pycache__")
            for n in sorted(names):
                rel = os.path.relpath(os.path.join(folder, n), GUIDE).replace(os.sep, "/")
                if not KEEP.search(n) or "full" in n:
                    print(f"left out: {rel}")
                    continue
                out[rel] = rel
    files = {}
    for to, src in out.items():
        with open(f"{GUIDE}/{src}", encoding="utf-8") as f:
            files[to] = f.read()
    files["assets/tree-index.tsv"] = index_text(F)[0]
    c = config.load()
    if not (c.get("guide") or "").startswith("https://github.com/") or not c["site_address"]:
        sys.exit("STOPPED: family.config.json needs 'site_address', and 'guide' set to the public repository (https://github.com/owner/name)")
    facts = {"TITLE": c["title"], "OWNER": c["owner"], "SITE": c["site_address"], "GUIDE": c["guide"].rstrip("/"), "REPOSITORY": c.get("repository") or "not open to relatives",
             "RAW": c["guide"].rstrip("/").replace("https://github.com/", "https://raw.githubusercontent.com/") + "/main"}
    for k, v in facts.items():
        files["README.md"] = files["README.md"].replace("{{" + k + "}}", v)
    return files


def private(text, names, ids, dead):
    """Names and ids of living people in a text. A dead person's name that holds a living one's (Anna Lena Berg, when Lena Berg is living) is no match."""
    low = " ".join(text.lower().split())
    found = [i for i in ids if re.search(rf"(?<![a-z0-9-]){re.escape(i)}(?![a-z0-9-])", low)]
    for d in dead:
        low = low.replace(d, " ")
    return found + [n for n in names if re.search(rf"\b{re.escape(n)}\b", low)]


def main():
    if len(sys.argv) != 2 or sys.argv[1].startswith("-"):
        sys.exit(__doc__)
    to = os.path.realpath(sys.argv[1])
    if not os.path.isdir(to) or to == B or to.startswith(B + os.sep) or os.path.exists(to + "/tools/merge.py"):
        sys.exit(f"{to} should be the folder of a clone of the public repository, outside this one")
    F = load_site(B + "/site/data.js")
    flat = lambda n: " ".join(n.lower().split())
    living = [p for p in F["people"] if p["living"]]
    names, ids = {flat(p["name"]) for p in living}, [p["id"] for p in living]
    dead = sorted({flat(p["name"]) for p in F["people"] if not p["living"]}, key=len, reverse=True)
    files = gather(F)
    rows, page = [], "references/in-progress.md"
    for line in files[page].splitlines(keepends=True):
        if line.startswith("|") and private(line, names, ids, dead):
            print("left out of in-progress.md: a row that names someone living")
        else:
            rows.append(line)
    files[page] = "".join(rows)
    trouble = [f"{n}: {', '.join(hit)}" for n, t in files.items() if (hit := private(t, names, ids, dead))]
    trouble += [f"{n}: {x}, from research/do-not-publish.txt" for n, t in files.items() for x in lines(PRIVATE_NAMES) if plain(x).strip() and plain(x) in plain(t)]
    trouble += [f"{n}: a gap marked {{{{...}}}} was never filled in" for n, t in files.items() if n.endswith(".md") and re.search(r"\{\{[A-Z_]+\}\}", t)]
    if trouble:
        sys.exit("STOPPED, nothing was copied. Take these out of guide/ first:\n  " + "\n  ".join(trouble))

    for part in PARTS:
        shutil.rmtree(f"{to}/{part}", ignore_errors=True)
    for n, t in files.items():
        os.makedirs(os.path.dirname(f"{to}/{n}"), exist_ok=True)
        with open(f"{to}/{n}", "w", encoding="utf-8") as f:
            f.write(t)
    print(f"Copied {len(files)} files to {to}. No living person's name or id is in them "
          f"({len(living)} checked). Index: {files['assets/tree-index.tsv'].count(chr(10)) - 2} people.")


if __name__ == "__main__":
    main()
