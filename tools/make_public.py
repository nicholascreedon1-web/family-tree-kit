#!/usr/bin/env python3
"""Write public/, the finished site exactly as it is published: one plain folder that any web host can serve.

  python3 tools/make_public.py        run by tools/build.py --publish

Search engines are asked to stay out, pictures become WebP at a sensible size, and files no longer needed are removed. Pictures
that have not changed are left alone, so an unchanged build changes no file."""
import html, io, json, os, re, sys
from PIL import Image, ImageOps
import config, stamps
ROOT = config.B
SITE, PUBLIC = ROOT + "/site", ROOT + "/public"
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
    odd = [n for n in local if not re.search(r"\.jpe?g$", n, re.I)]
    if odd:
        sys.exit("Not a jpg, convert it first: " + ", ".join(odd))
    webname = lambda n: re.sub(r"\.jpe?g$", ".webp", n, flags=re.I)
    if len({webname(n) for n in local}) != len(local):
        sys.exit("Two pictures would get the same name")
    parts = app_files(config.load())
    parts["data.js"] = re.sub(r'"(img/[^"]+?)\.jpe?g"', r'"\1.webp"', data, flags=re.I).encode()
    made = 0
    for n, c in parts.items():
        out = f"{PUBLIC}/{n}"
        if os.path.exists(out):
            with open(out, "rb") as f:
                if f.read() == c:
                    continue
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "wb") as f:
            f.write(c)
        made += 1
    for n in local:
        src, out = f"{SITE}/{n}", f"{PUBLIC}/{webname(n)}"
        wide, tall = (THUMB, 10 ** 6) if n.startswith("img/thumb/") else (LONG, TALL)
        if stamps.fresh(out, [src], [wide, tall, QUALITY]):
            continue
        with Image.open(src) as im:
            im = ImageOps.exif_transpose(im).convert("RGB")
            k = min(1, wide / im.width, tall / im.height)
            if k < 1:
                im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
            b = io.BytesIO()
            im.save(b, "WEBP", quality=QUALITY, method=6)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "wb") as f:
            f.write(b.getvalue())
        stamps.done(out, [src], [wide, tall, QUALITY])
        made += 1
    want, gone = {*parts, *map(webname, local)}, 0
    for folder, _, names in os.walk(PUBLIC):
        for n in names:
            path = os.path.join(folder, n)
            if os.path.relpath(path, PUBLIC).replace(os.sep, "/") not in want:
                os.remove(path)
                gone += 1
    stamps.save()
    size = sum(os.path.getsize(f"{PUBLIC}/{n}") for n in want)
    print(f"public/: {len(want)} files, {size / 1e6:.1f} MB, {len(local)} pictures. {made} written, {gone} removed.")


if __name__ == "__main__":
    main()
