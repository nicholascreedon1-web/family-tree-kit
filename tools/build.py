#!/usr/bin/env python3
"""Build the site. This is the only command needed, and the only right order.

  python3 tools/build.py                      every step: corrections, merge, gates, indexes, browser test
  python3 tools/build.py --publish            the same, and public/ is replaced by the new site, but only after every test has passed
  python3 tools/build.py --removal "reason"   allow fewer records than the last committed build, for a deliberate removal
  python3 tools/build.py --no-browser         leave the browser test out. For trying things only, never before publishing.
  python3 tools/build.py --publish --no-browser-because "reason"
                                              only where no browser can be installed. The gates still run. A person then has to open
                                              public/ and look at every view before it goes anywhere.

Stops with exit code 1 at the first step that fails. The gates can never be left out. A new tree has no corrections, and none are
needed. If there are any, they are scripts named tools/fixes1.py, tools/fixes2.py and so on, found by themselves and run in number
order before merge.py. The browser test takes about five minutes, so allow ten. What merge.py printed is kept in scratch/merge-output.txt."""
import argparse, json, os, re, subprocess, sys, time
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX, OVERRIDES = "guide/scripts/make_index.py", B + "/data/overrides.json"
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
        sys.exit(f"\nBUILD FAILED at {name} (exit code {r.returncode}). Nothing after it was run. public/ is as it was before, so there is nothing new to commit there.")
    print(f"   ok, {time.time() - start:.0f} s", flush=True)
    return r.stdout


def browser(*args):
    out = run("tools/check_app.py", *args)
    if not re.search(r"^Problems: 0$", out, re.M):
        sys.exit("\nBUILD FAILED: the browser test did not end with 'Problems: 0'. public/ is as it was before.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--publish", action="store_true")
    ap.add_argument("--removal", default="")
    ap.add_argument("--no-browser", action="store_true")
    ap.add_argument("--no-browser-because", default="", metavar="REASON")
    a = ap.parse_args()
    if a.publish and a.no_browser:
        sys.exit("--publish runs the browser test. If no browser can be installed here, use --no-browser-because and say why.")
    blind = a.no_browser or bool(a.no_browser_because.strip())
    missing = []
    for mod, pip in (("PIL", "pillow"), *(() if blind else (("playwright", "playwright"),))):
        try:
            __import__(mod)
        except ImportError:
            missing.append(pip)
    if missing:
        sys.exit(f"BUILD FAILED: missing {', '.join(missing)}. Run: python3 -m pip install -r requirements.txt")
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
    elif not blind:
        browser()
    if a.publish and blind:
        print(f"\nBUILD OK, but public/ has NOT been tested in a browser: {a.no_browser_because.strip()}\nOpen it with "
              "python3 tools/preview.py and look at every view, on a wide window and a narrow one, before it goes anywhere.")
    else:
        print("\nBUILD OK" + (" (without the browser test, so not to be published)" if blind else ", and public/ is ready" if a.publish else ""))


if __name__ == "__main__":
    main()
