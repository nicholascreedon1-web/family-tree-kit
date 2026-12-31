#!/usr/bin/env python3
"""Make the finished site exactly as it is published: one plain folder that any web host can serve.

  python3 tools/make_public.py            write it to scratch/public-new, where it is tested. public/ is not touched
  python3 tools/make_public.py --swap     make public/ the same as scratch/public-new

tools/build.py --publish runs both, the second only when the gates and the browser test have passed.

Search engines are asked to stay out, pictures become WebP at a sensible size, and files no longer needed are removed. Pictures
that have not changed are left alone, so an unchanged build changes no file."""
import html, io, json, os, re, shutil, sys
import config, stamps
try:
    from PIL import Image, ImageOps
    Image.MAX_IMAGE_PIXELS = None
except ImportError:
    Image = None                                           # only needed when there are pictures
ROOT = config.B
SITE, PUBLIC, NEW, PENDING = ROOT + "/site", ROOT + "/public", ROOT + "/scratch/public-new", ROOT + "/scratch/public-stamps.json"
PICTURE = r"\.(?:jpe?g|png|webp|gif|bmp|tiff?)"               # what may lie in site/img/. All of it is published as WebP
LONG, TALL, QUALITY, THUMB = 1600, 2600, 72, 480           # full pictures: at most LONG wide and TALL high, so tall pages stay readable


def app_files(cfg):
    with open(SITE + "/index.html", encoding="utf-8") as f:
        page = f.read()
    assert 'content="noindex, nofollow"' in page, "index.html must ask search engines to stay out"
    page = page.replace("<title>Family tree</title>", f"<title>{html.escape(cfg['title'])}</title>", 1)
    if cfg.get("share_form", "netlify") == "netlify":
        assert 'name="family-contribution"' in page and 'data-netlify="true"' in page, "the hidden form is gone from index.html"
    else:
        page = re.sub(r"<!-- Netlify Forms.*?</form>\n", "", page, flags=re.S)
    out = {"index.html": page.encode(), "robots.txt": b"User-agent: *\nDisallow: /\n",
           # Netlify and Cloudflare Pages read _headers. The second line sends OpenStreetMap the site's address, which its tile rules ask for.
           "_headers": b"/*\n  X-Robots-Tag: noindex, nofollow\n  Referrer-Policy: strict-origin-when-cross-origin\n"}
    for n in ("app.js", "styles.css", *("vendor/" + v for v in sorted(os.listdir(SITE + "/vendor")))):
        with open(f"{SITE}/{n}", "rb") as f:
            out[n] = f.read()
    return out


def main():
    with open(SITE + "/data.js", encoding="utf-8") as f:
        data = f.read()
    F = json.loads(data[data.index("{"):data.rindex("}") + 1])
    local = sorted({n for a in F["artifacts"] for n in (a["file"], a["thumb"])})
    odd = [n for n in local if not re.search(PICTURE + "$", n, re.I)]
    if odd:
        sys.exit("Not a kind of picture this tool can read. Save it as jpg or png first: " + ", ".join(odd))
    if local and not Image:
        sys.exit("Pillow is missing, and the pictures need it. Run: python3 -m pip install pillow")
    webname = lambda n: re.sub(PICTURE + "$", ".webp", n, flags=re.I)
    if len({webname(n) for n in local}) != len(local):
        sys.exit("Two pictures would get the same name")
    shutil.rmtree(NEW, ignore_errors=True)
    parts, pending = app_files(config.load()), {}
    parts["data.js"] = re.sub(rf'"(img/[^"]+?){PICTURE}"', r'"\1.webp"', data, flags=re.I).encode()
    def put(n, c):
        os.makedirs(os.path.dirname(f"{NEW}/{n}"), exist_ok=True)
        with open(f"{NEW}/{n}", "wb") as f:
            f.write(c)
    for n, c in parts.items():
        put(n, c)
    for n in local:
        src, out = f"{SITE}/{n}", f"{PUBLIC}/{webname(n)}"
        wide, tall = (THUMB, 10 ** 6) if n.startswith("img/thumb/") else (LONG, TALL)
        if stamps.fresh(out, [src], [wide, tall, QUALITY]):            # unchanged since it was last published
            with open(out, "rb") as f:
                put(webname(n), f.read())
            continue
        with Image.open(src) as im:
            im = ImageOps.exif_transpose(im).convert("RGB")
            k = min(1, wide / im.width, tall / im.height)
            if k < 1:
                im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
            b = io.BytesIO()
            im.save(b, "WEBP", quality=QUALITY, method=6)
        put(webname(n), b.getvalue())
        pending["public/" + webname(n)] = stamps.stamp([src], [wide, tall, QUALITY])
    with open(PENDING, "w", encoding="utf-8") as f:
        json.dump(pending, f)
    size = sum(os.path.getsize(f"{NEW}/{n}") for n in listing(NEW))
    print(f"scratch/public-new: {len(listing(NEW))} files, {size / 1e6:.1f} MB, {len(local)} pictures. public/ is not changed yet.")


def listing(folder):
    return {os.path.relpath(os.path.join(d, n), folder).replace(os.sep, "/") for d, _, names in os.walk(folder) for n in names}


def swap():
    if not os.path.isfile(PENDING) or "index.html" not in listing(NEW):
        sys.exit("There is no finished site in scratch/public-new")
    made, want, gone = 0, listing(NEW), 0
    for n in sorted(want):
        with open(f"{NEW}/{n}", "rb") as f:
            c = f.read()
        out = f"{PUBLIC}/{n}"
        if os.path.exists(out):
            with open(out, "rb") as f:
                if f.read() == c:
                    continue
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "wb") as f:
            f.write(c)
        made += 1
    for n in listing(PUBLIC) - want:
        os.remove(f"{PUBLIC}/{n}")
        gone += 1
    with open(PENDING, encoding="utf-8") as f:
        stamps.S.update(json.load(f))
    stamps.save()
    os.remove(PENDING)
    shutil.rmtree(NEW)
    print(f"public/: {len(want)} files. {made} written, {gone} removed.")


if __name__ == "__main__":
    swap() if sys.argv[1:] == ["--swap"] else main()
