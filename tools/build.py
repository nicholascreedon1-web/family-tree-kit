#!/usr/bin/env python3
"""Build the site. This is the only command needed, and the only right order.

  python3 tools/build.py                      every step: corrections, merge, gates, indexes, browser test
  python3 tools/build.py --publish            the same, and then public/ and family-tree.html are replaced, but only if every step passed
  python3 tools/build.py --removal "reason"   allow fewer records than the last build, for a deliberate removal
  python3 tools/build.py --no-browser         leave the browser test out, for a quick look while you work
  python3 tools/build.py --publish --no-browser-because "reason"
                                              finish without the browser test, and say why

family-tree.html is the whole tree in one file, and public/ is the same thing as a folder for a web host. If Playwright or a browser
is missing, the browser test is skipped with a line that says so, and the build goes on. Then open family-tree.html and look at every
view yourself. To try that out, set the environment variable FAMILY_TREE_NO_BROWSER to any text.

Stops with exit code 1 at the first step that fails, and then public/ and family-tree.html are as they were. The gates always run. A new tree has no corrections, and none are
needed. If there are any, they are scripts named tools/fixes1.py, tools/fixes2.py and so on, found by themselves and run in number
order before merge.py. The browser test takes about five minutes, so allow ten. What merge.py printed is kept in scratch/merge-output.txt."""
import argparse, glob, importlib.util, json, os, re, subprocess, sys, time
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX, OVERRIDES = "guide/scripts/make_index.py", B + "/data/overrides.json"
KEPT = "public/ and family-tree.html are as they were before."
ENV = dict(os.environ, PYTHONUTF8="1")                     # so that Windows reads and prints every alphabet


def fixes():
    """fixes1.py, fixes2.py ... fixes10.py in number order. A name that would be passed over is an error."""
    found = []
    for n in os.listdir(B + "/tools"):
        if n.startswith("fixes") and n.endswith(".py"):
            m = re.fullmatch(r"fixes(\d*)\.py", n)
            if not m:
                sys.exit(f"BUILD FAILED: tools/{n} would never run. Name it fixes<N>.py with the next free number.")
            found.append((int(m.group(1) or 1), n))
    if len({n for n, _ in found}) != len(found):
        sys.exit("BUILD FAILED: two fixes scripts have the same number")
    return [n for _, n in sorted(found)]


def run(name, *args, quiet=False):
    start = time.time()
    print(f"\n== {name} {' '.join(args)}", flush=True)
    r = subprocess.run([sys.executable, f"{B}/{name}", *args], cwd=B, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", env=ENV)
    out = r.stdout.rstrip()
    if out and (not quiet or r.returncode):
        print(out)
    if r.returncode:
        sys.exit(f"\nBUILD FAILED at {name} (exit code {r.returncode}). Nothing after it was run. {KEPT}")
    print(f"   ok, {time.time() - start:.0f} s", flush=True)
    return r.stdout


def browser(*args):
    out = run("tools/check_app.py", *args)
    if not re.search(r"^Problems: 0$", out, re.M):
        sys.exit("\nBUILD FAILED: the browser test did not end with 'Problems: 0'. " + KEPT)


def no_browser():
    """Why the browser test cannot run here, or nothing if it can."""
    if os.environ.get("FAMILY_TREE_NO_BROWSER"):
        return "FAMILY_TREE_NO_BROWSER is set"
    if importlib.util.find_spec("playwright") is None:
        return "Playwright is not installed (python3 -m pip install playwright)"
    try:
        r = subprocess.run([sys.executable, B + "/tools/check_app.py", "--probe"], cwd=B, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=ENV, timeout=90)
        return "" if r.returncode == 0 else "no browser could be started (python3 -m playwright install chromium)"
    except subprocess.TimeoutExpired:
        return "the browser did not start"


def scorecard():
    """How far the tree has come. Only a help for the next sitting, so nothing that goes wrong here can fail a build."""
    r = subprocess.run([sys.executable, B + "/tools/scorecard.py", "--short"], cwd=B, capture_output=True, text=True, encoding="utf-8", env=ENV)
    print("\n" + (r.stdout.rstrip() if r.returncode == 0 else "The scorecard could not be made. The build itself is fine."), flush=True)


def has_pictures():
    for path in glob.glob(B + "/data/artifacts*.json"):
        with open(path, encoding="utf-8") as f:
            if json.load(f):
                return True
    return False


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--publish", action="store_true")
    ap.add_argument("--removal", default="")
    ap.add_argument("--no-browser", action="store_true")
    ap.add_argument("--no-browser-because", default="", metavar="REASON")
    a = ap.parse_args()
    if a.publish and a.no_browser:
        sys.exit("--publish runs the browser test, and skips it by itself when there is no browser. To leave it out for another reason, use --no-browser-because and say why.")
    if importlib.util.find_spec("PIL") is None and has_pictures():
        sys.exit("BUILD FAILED: the tree has pictures, and the library that makes them smaller, Pillow, is missing. Run: python3 -m pip install pillow")
    why = a.no_browser_because.strip() or ("--no-browser was given" if a.no_browser else no_browser())
    blind = bool(why)
    if blind:
        print(f"The browser test is skipped: {why}.", flush=True)
    os.makedirs(B + "/scratch", exist_ok=True)
    order = fixes()
    if not order and os.path.exists(OVERRIDES):
        with open(OVERRIDES, encoding="utf-8") as f:
            if json.load(f):
                sys.exit("BUILD FAILED: data/overrides.json holds changes, but there is no tools/fixes<N>.py that made them. The build writes that "
                         "file. Put changes in the people files, or in a fixes script.")
    with open(OVERRIDES, "w", encoding="utf-8") as f:           # every fixes script adds to it again, in order
        f.write("[]")
    for n in order:
        run("tools/" + n)
    log = run("tools/merge.py")
    with open(B + "/scratch/merge-output.txt", "w", encoding="utf-8") as f:
        f.write(log)
    run("tools/gates.py", *(["--removal", a.removal] if a.removal else []))
    run(INDEX, "site/data.js", "guide/assets/tree-index.tsv")
    run(INDEX, "site/data.js", "data/tree-index-full.tsv", "--full")
    if a.publish:                                    # the same app and data with the pictures as published, so one test covers both
        run("tools/make_public.py")                  # into scratch/public-new. public/ stays as it was until everything has passed
        if not blind:
            browser("scratch/public-new")
        run("tools/make_public.py", "--swap")
        run("tools/single_file.py")
    elif not blind:
        browser()
    scorecard()
    if a.publish and blind:
        print(f"\nBUILD OK. family-tree.html and public/ are ready. The browser test was skipped ({why}), so open family-tree.html and look at every "
              "view, in a wide window and a narrow one.")
    else:
        print("\nBUILD OK" + (", and family-tree.html and public/ are ready" if a.publish else ". The browser test was skipped" if blind else ""))


if __name__ == "__main__":
    main()
