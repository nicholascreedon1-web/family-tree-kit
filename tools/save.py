#!/usr/bin/env python3
"""Keep the family's work between sittings, in one file.

  python3 tools/save.py                             write family-tree-save.zip in the project folder
  python3 tools/save.py --restore <zip>             unpack one into a fresh copy of the kit, in place of the demo
  python3 tools/save.py --restore <zip> --force     the same over a project that is not the demo. What was there is first kept in
                                                    scratch/before-restore.zip

The save holds everything that belongs to this family: family.config.json, data/, research/, site/img/, packets/, tools/fixes*.py,
and family-tree.html if there is one. It holds private notes, so it is for the person who keeps the tree and not for passing round.

Restoring replaces all of those as a whole, so nothing of the demo is left, and clears public/, which held the demo's pages. The
kit's own tools, guide and README files stay as they are. Afterwards run python3 tools/build.py --publish."""
import argparse, json, os, re, shutil, stat, sys, zipfile
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAVE, HTML, CONFIG = B + "/family-tree-save.zip", "family-tree.html", "family.config.json"
FOLDERS = ("data", "research", "site/img", "packets")
KIT_OWN = ("research/README.md", "packets/README.md", "data/packets/README.md")       # instructions that belong to the kit, not to the family
FIXES = re.compile(r"tools/fixes\d*\.py")
JUNK = re.compile(r"(^|/)(__MACOSX|__pycache__|\.DS_Store|Thumbs\.db|desktop\.ini)(/|$)|\.pyc$|(^|/)\._")


def ours(name):
    return name not in KIT_OWN and (name in (CONFIG, HTML) or bool(FIXES.fullmatch(name)) or name.startswith(tuple(d + "/" for d in FOLDERS)))


def listing():
    """Every file here that belongs to the family."""
    found = [n for n in (CONFIG, HTML) if os.path.isfile(f"{B}/{n}")] + [f"tools/{n}" for n in os.listdir(B + "/tools")]
    for d in FOLDERS:
        for folder, _, names in os.walk(f"{B}/{d}"):
            found += [os.path.relpath(os.path.join(folder, n), B).replace(os.sep, "/") for n in names]
    return sorted(n for n in found if ours(n) and not JUNK.search(n) and not os.path.islink(f"{B}/{n}"))


def write(out):
    names = listing()
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with zipfile.ZipFile(out + ".part", "w", zipfile.ZIP_DEFLATED, strict_timestamps=False) as z:
        for n in names:
            z.write(f"{B}/{n}", n)
    os.replace(out + ".part", out)
    return names


def config_of(text, where):
    try:
        c = json.loads(text)
    except ValueError as e:
        sys.exit(f"STOPPED: {where} cannot be read: {e}")
    if not isinstance(c, dict):
        sys.exit(f"STOPPED: {where} should hold the settings of a tree")
    return c


def contents(z):
    """({name in the project: entry}, names passed over). Stops on anything that could land outside the project."""
    files = {}
    for i in z.infolist():
        n = i.filename
        if n.startswith("/") or "\\" in n or ":" in n.split("/")[0] or ".." in n.split("/") or stat.S_ISLNK(i.external_attr >> 16):
            sys.exit(f"STOPPED, nothing was changed: the file holds an entry with an unsafe path: {n!r}")
        if not i.is_dir() and not JUNK.search(n):
            files[n] = i
    if CONFIG not in files:                                  # some computers wrap everything in one folder when a file is packed again
        tops = {n.split("/")[0] for n in files}
        top = tops.pop() + "/" if len(tops) == 1 else ""
        if top + CONFIG not in files:
            sys.exit(f"STOPPED, nothing was changed: this is not a save file, because there is no {CONFIG} in it.")
        files = {n[len(top):]: i for n, i in files.items()}
    return {n: i for n, i in files.items() if ours(n)}, sorted(n for n in files if not ours(n) and n not in KIT_OWN)


def restore(path, force):
    if not os.path.isfile(path):
        sys.exit(f"There is no file {path}")
    if os.path.isfile(f"{B}/{CONFIG}"):
        with open(f"{B}/{CONFIG}", encoding="utf-8") as f:
            text = f.read()
        if not force and not config_of(text, CONFIG).get("demo"):
            sys.exit("STOPPED, nothing was changed: this folder already holds a family's tree, not the demo. Restore into a fresh copy of the kit, "
                     "or add --force to replace what is here.")
    new = B + "/scratch/restore"
    shutil.rmtree(new, ignore_errors=True)
    try:                                                     # everything is unpacked and looked at before anything here is touched
        with zipfile.ZipFile(path) as z:
            files, passed = contents(z)
            for n, i in files.items():
                os.makedirs(os.path.dirname(f"{new}/{n}"), exist_ok=True)
                with z.open(i) as src, open(f"{new}/{n}", "wb") as dst:
                    shutil.copyfileobj(src, dst)
    except (zipfile.BadZipFile, EOFError, OSError, RuntimeError, ValueError) as e:
        sys.exit(f"STOPPED, nothing was changed: the save file cannot be read: {e}")
    with open(f"{new}/{CONFIG}", encoding="utf-8") as f:
        cfg = config_of(f.read(), CONFIG + " in the save file")
    if not any(re.fullmatch(r"data/people(-.*)?\.json", n) for n in files):
        sys.exit("STOPPED, nothing was changed: there are no people in the save file.")
    if force:
        write(B + "/scratch/before-restore.zip")
    kit = {}
    for n in KIT_OWN:
        if os.path.isfile(f"{B}/{n}"):
            with open(f"{B}/{n}", "rb") as f:
                kit[n] = f.read()
    for d in (*FOLDERS, "public"):
        shutil.rmtree(f"{B}/{d}", ignore_errors=True)
    for n in listing():                                      # what is left of the old project: settings, fixes scripts and the finished file
        os.remove(f"{B}/{n}")
    for d in FOLDERS:
        os.makedirs(f"{B}/{d}")
    for n in files:
        os.makedirs(os.path.dirname(f"{B}/{n}"), exist_ok=True)
        shutil.move(f"{new}/{n}", f"{B}/{n}")
    for n, text in kit.items():
        os.makedirs(os.path.dirname(f"{B}/{n}"), exist_ok=True)
        with open(f"{B}/{n}", "wb") as f:
            f.write(text)
    if not os.path.isfile(B + "/research/do-not-publish.txt"):         # the gates want it, also when it lists nobody
        with open(B + "/research/do-not-publish.txt", "w", encoding="utf-8") as f:
            f.write("# Names that must never appear on the site, one on each line.\n")
    shutil.rmtree(new, ignore_errors=True)
    print(f"Restored {len(files)} files: {cfg.get('title') or 'a tree with no title'}.")
    if passed:
        print("Passed over, because they are not part of a save: " + ", ".join(passed[:12]) + (" and more" if len(passed) > 12 else ""))
    scripts = [n for n in files if FIXES.fullmatch(n)]
    if scripts:
        print("The build will run these scripts from the save file, so read them first: " + ", ".join(sorted(scripts)))
    if force:
        print("What was here before is in scratch/before-restore.zip")
    print("Next: python3 tools/build.py --publish. Then read research/status.md, which says where the last sitting stopped.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--restore", metavar="ZIP")
    ap.add_argument("--force", action="store_true", help="with --restore: replace a project that is not the demo")
    a = ap.parse_args()
    if a.restore:
        return restore(os.path.abspath(a.restore), a.force)
    if a.force:
        sys.exit("--force goes with --restore")
    names = write(SAVE)
    print(f"{SAVE}: {os.path.getsize(SAVE) / 1e6:.1f} MB, {len(names)} files" + ("" if HTML in names else f". There is no {HTML} yet: python3 tools/build.py --publish makes it"))
    print("It holds the private notes too, so give it to the person who keeps the tree and to nobody else. To carry on in a fresh copy of the kit: "
          "python3 tools/save.py --restore family-tree-save.zip")
    with open(f"{B}/{CONFIG}", encoding="utf-8") as f:
        if json.load(f).get("demo"):
            print("This is still the invented demo family, so there is nothing of your own in it yet.")


if __name__ == "__main__":
    main()
