#!/usr/bin/env python3
"""Put the finished site into one HTML file that opens with a double click, travels as an attachment and needs no host.

  python3 tools/single_file.py                 read public/ and write family-tree.html in the project folder
  python3 tools/single_file.py --out <path>    write it somewhere else

tools/build.py --publish runs it by itself. The styles, the programs, the data and every picture are inside the file. Only the web
font and the map background come from the internet, and the page works without them. "Share what you know" copies the words here,
whatever family.config.json says, because a file has no host to send them to. If anything goes wrong the earlier file is kept."""
import argparse, base64, json, mimetypes, os, re, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUBLIC, OUT = B + "/public", B + "/family-tree.html"
KINDS = {".webp": "image/webp", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".svg": "image/svg+xml"}


def read(name):
    try:
        with open(f"{PUBLIC}/{name}", encoding="utf-8") as f:
            return f.read()
    except OSError:
        sys.exit(f"public/{name} is missing. Run python3 tools/build.py --publish first.")


def data_uri(path):
    kind = KINDS.get(os.path.splitext(path)[1].lower()) or mimetypes.guess_type(path)[0] or "application/octet-stream"
    with open(path, "rb") as f:
        return f"data:{kind};base64," + base64.b64encode(f.read()).decode()


def with_pictures(o, used):
    """The data with every path of a picture in public/img/ replaced by the picture itself."""
    if isinstance(o, dict):
        return {k: with_pictures(v, used) for k, v in o.items()}
    if isinstance(o, list):
        return [with_pictures(v, used) for v in o]
    if isinstance(o, str) and o.startswith("img/"):
        path = os.path.realpath(f"{PUBLIC}/{o}")
        if path.startswith(os.path.realpath(PUBLIC) + os.sep) and os.path.isfile(path):
            used.add(o)
            return data_uri(path)
    return o


def script(code):
    """Nothing inside a script may look like the end of it, or like the start of an HTML comment."""
    return "<script>\n" + re.sub(r"</(script)", r"<\\/\1", code, flags=re.I).replace("<!--", "<\\!--") + "\n</script>"


def bundle():
    page, raw = read("index.html"), read("data.js")
    F = json.loads(raw[raw.index("{"):raw.rindex("}") + 1])
    F.setdefault("config", {})["share_form"] = "copy"
    used = set()
    F = with_pictures(F, used)
    lost = [a["id"] for a in F.get("artifacts", []) for k in ("file", "thumb") if a.get(k) and not a[k].startswith("data:")]
    if lost:
        sys.exit("These pictures are not in public/, so they cannot go into the file: " + ", ".join(sorted(set(lost))))
    data = "window.FAMILY = " + json.dumps(F, ensure_ascii=False).replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029") + ";"
    css = re.sub(r"</(style)", r"<\\/\1", read("styles.css"), flags=re.I)
    page = re.sub(r"<!-- Netlify Forms.*?-->\s*", "", page, flags=re.S)
    page = re.sub(r'<form name="family-contribution".*?</form>\s*', "", page, flags=re.S)
    for tag, text in (('<link rel="stylesheet" href="styles.css">', "<style>\n" + css + "\n</style>"),
                      ('<script src="vendor/d3.min.js"></script>', script(read("vendor/d3.min.js"))),
                      ('<script src="data.js"></script>', script(data)),
                      ('<script src="app.js"></script>', script(read("app.js")))):
        if page.count(tag) != 1:
            sys.exit(f"public/index.html should hold this exactly once: {tag}")
        page = page.replace(tag, text)
    return page, len(used)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=OUT)
    out = os.path.abspath(ap.parse_args().out)
    page, pictures = bundle()
    with open(out + ".part", "w", encoding="utf-8", newline="\n") as f:
        f.write(page)
    os.replace(out + ".part", out)
    print(f"{out}: {os.path.getsize(out) / 1e6:.1f} MB, one file with {pictures} picture files inside")


if __name__ == "__main__":
    main()
