#!/usr/bin/env python3
"""Open the app at phone and desktop size, light and dark, visit every view and several panels, and report problems.

  python3 tools/check_app.py [folder or .html file]     default: site
  python3 tools/check_app.py --probe                    only try whether a browser starts. Exits 0 if it does

The checks go by whatever people, stories, pictures and places the data holds, so an almost empty tree passes too. Nothing outside
the folder is contacted: map tiles are answered by the test itself, once with a picture and once with a failure. Screenshots go to
scratch/app-check/. Exits with 1 if anything is wrong. Needs Chrome, or Chromium from `python3 -m playwright install chromium`. If
Chrome sits in an unusual place, name it in the environment variable CHROME."""
import base64, functools, http.server, math, os, pathlib, shutil, struct, sys, threading, urllib.parse, zlib
from playwright.sync_api import sync_playwright
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
target = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else B + "/site"
PAGE = target if target.endswith(".html") else os.path.join(target, "index.html")
URL = pathlib.Path(PAGE).as_uri()
PROBE = sys.argv[1:] == ["--probe"]
OUT = B + "/scratch/app-check"
if not PROBE: shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)      # never leave pictures of an earlier site
problems = []
sys.excepthook = lambda *e: (sys.__excepthook__(*e), print("The test itself stopped here. Problems found before that:", problems or "none"))
VIEWS = ["tree", "highlights", "family", "artifacts", "timeline", "places", "summary"]
def chrome():
    """Launch options for the browser on this computer, or none for the one Playwright brings."""
    names = [os.environ.get("CHROME"), "/usr/bin/google-chrome", "/usr/bin/google-chrome-stable", "/usr/bin/chromium", "/usr/bin/chromium-browser",
             "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", r"C:\Program Files\Google\Chrome\Application\chrome.exe",
             r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe", shutil.which("google-chrome"), shutil.which("chromium")]
    found = next((n for n in names if n and os.path.isfile(n)), None)
    return {"args": ["--no-sandbox"], **({"executable_path": found} if found else {})}

if PROBE:
    with sync_playwright() as p: p.chromium.launch(**chrome()).close()
    sys.exit(0)

def png():
    """A plain grey 256 x 256 picture with a darker edge, to stand in for a map tile."""
    rows = b"".join(b"\0" + bytes(150 if x in (0, 255) or y in (0, 255) else 222 for x in range(256)) for y in range(256))
    part = lambda k, d: struct.pack(">I", len(d)) + k + d + struct.pack(">I", zlib.crc32(k + d))
    return b"\x89PNG\r\n\x1a\n" + part(b"IHDR", struct.pack(">IIBBBBB", 256, 256, 8, 0, 0, 0, 0)) + part(b"IDAT", zlib.compress(rows)) + part(b"IEND", b"")
TILE = png()

def context(br, tiles=True, config=None, **kw):
    """A browser window in which the map tiles and the web font never touch the network. config changes settings in FAMILY.config."""
    c = br.new_context(**kw); c.asked = []
    def outside(route):
        u = route.request.url
        if u.startswith(("file:", "http://127.0.0.1", "data:", "blob:")): return route.fallback()
        if route.request.resource_type == "image": c.asked.append(u); return route.fulfill(body=TILE, content_type="image/png") if tiles else route.abort()
        return route.abort()
    c.route("**/*", outside)
    if config:
        import json
        c.add_init_script("let f; Object.defineProperty(window, 'FAMILY', { get: () => f, set(v) { Object.assign(v.config, %s); f = v; } })" % json.dumps(config))
    return c
remote = lambda m: not (m.location or {}).get("url", "").startswith(("file:", "http://127.0.0.1"))      # a failure outside the folder is expected here

AUDIT = """() => {
  const out = [], seen = e => { const r = e.getBoundingClientRect(); return r.width && r.height && r.bottom > 0 && r.top < innerHeight && r.right > 0 && r.left < innerWidth; };
  if (document.documentElement.scrollWidth > innerWidth) out.push('page is wider than the screen');
  for (const v of document.querySelectorAll('.view:not([hidden]), #panel:not([hidden]) .pbody, #share:not([hidden]) .shbody')) if (v.scrollWidth > v.clientWidth + 1) out.push('sideways overflow in ' + (v.id || v.className));
  for (const b of document.querySelectorAll('button, select, .tabs a, input')) {
    if (!seen(b) || b.classList.contains('ref') || b.closest('label.check')) continue;       // the whole labelled row is the target
    const r = b.getBoundingClientRect();
    if (r.height < 39.5 && !b.closest('.kinbox') && !b.classList.contains('grab')) out.push('small target ' + Math.round(r.width) + 'x' + Math.round(r.height) + ': ' + (b.ariaLabel || b.textContent).slice(0, 40));
  }
  for (const e of document.querySelectorAll('.tabs span, .treebar .btn, .chips .btn, .unit b')) if (e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).display !== 'inline') out.push('clipped text: ' + e.textContent);
  if (/undefined|NaN|\\bnull\\b/.test(document.body.innerText)) out.push('undefined, NaN or null in the text');
  if (/\\u2014/.test(document.body.innerText)) out.push('em dash in the text');
  return out;
}"""

TABS = """() => { const out = [], n = document.querySelector('#tabs').getBoundingClientRect(); let end = n.left;
  for (const a of document.querySelectorAll('#tabs a')) { const r = a.getBoundingClientRect(), s = a.querySelector('span'), t = s.getBoundingClientRect();
    if (t.left < r.left - .5 || t.right > r.right + .5 || r.left < end - .5 || r.right > n.right + .5 || r.right > innerWidth + .5) out.push('tab does not fit: ' + s.textContent);
    if (s.getClientRects().length > 1 || t.height > 24) out.push('tab label wraps: ' + s.textContent); end = r.right; }
  return out; }"""
PILL = """() => { const a = document.querySelector('.hlpill').getBoundingClientRect(), out = [];
  if (a.left < 0 || a.right > innerWidth) out.push('highlight line is off the screen');
  for (const e of document.querySelectorAll('.top, #view-tree .whose, #view-tree .treebar .seg, #view-tree .fan, #view-tree .legend, #view-tree .zoomer')) { const b = e.getBoundingClientRect();
    if (a.left < b.right - .5 && a.right > b.left + .5 && a.top < b.bottom - .5 && a.bottom > b.top + .5) out.push('highlight line covers ' + e.className); }
  return out; }"""

def highlights(pg, tag, shot):
    """The Highlights view and the line on the Tree view that leads to it."""
    def check(ok, what):
        if not ok: problems.append(f"{tag} highlights: {what}")
    problems.extend(f"{tag}: {x}" for x in pg.evaluate(TABS))
    pg.click("#tabs a[data-view=tree]"); problems.extend(f"{tag}: {x}" for x in pg.evaluate(PILL))
    want = pg.evaluate("FAMILY.stories.filter(s => s.feature).sort((a, b) => a.feature - b.feature).map(s => s.id)")
    cards, inview = pg.locator(".hl:visible"), "e => { const r = e.getBoundingClientRect(); return r.top < innerHeight - 60 && r.bottom > 60; }"
    hook = pg.inner_text(".hlpill span"); pg.click(".hlpill"); pg.wait_for_timeout(1200)
    card = pg.locator(".hl", has=pg.get_by_text(hook, exact=True))
    check(pg.is_visible("#view-highlights") and card.evaluate(inview), "the line on the tree does not lead to its card"); shot("highlights-from-tree")
    check(cards.evaluate_all("c => c.map(x => x.dataset.id)") == want, "cards are missing or out of order")
    over = """() => { const c = [...document.querySelectorAll('.hl')].filter(x => !x.hidden).map(x => x.getBoundingClientRect());
      return c.some((a, i) => c.some((b, j) => i < j && a.left < b.right && b.left < a.right && a.top < b.bottom - 1 && b.top < a.bottom - 1)); }"""
    check(not pg.evaluate(over), "cards overlap")
    first = pg.evaluate("FAMILY.stories.find(s => s.feature === 1).tag"); chip = pg.locator(f"#view-highlights .viewhead .chip[data-tag='{first}']")
    if first and chip.count():                              # there are filters as soon as there are two kinds of story
      chip.click(); check(0 < cards.count() < len(want) and all(t == first for t in pg.locator(".hl:visible .tag").all_inner_texts()), "the tag filter does not narrow the cards")
      check(not pg.evaluate(over), "cards overlap when filtered"); shot("highlights-filter")
      pg.reload(wait_until="domcontentloaded"); pg.wait_for_timeout(700)      # the address and the chosen filter are remembered
      check(pg.is_visible("#view-highlights") and chip.get_attribute("aria-pressed") == "true", "the filter or the address is not remembered after a reload")
      pg.click("#view-highlights .viewhead .chip >> nth=0"); check(cards.count() == len(want), "All does not bring every card back")
    pg.click("text=Surprise me"); pg.wait_for_timeout(2000)    # long smooth scrolls take more than a second
    check(pg.locator(".hl.flash").count() == 1 and pg.locator(".hl.flash").evaluate(inview), "Surprise me does not show a card"); shot("highlights-surprise")
    who = pg.locator(".hl .chip").first
    if who.count(): name = who.inner_text(); who.click(); check(pg.inner_text("#panel h2") == name, "a person chip opens the wrong panel"); shot("highlights-person"); pg.keyboard.press("Escape")
    doc = pg.locator(".hl button:has-text('Open the document')").first
    if doc.count():
      art = doc.evaluate("b => FAMILY.artifacts.find(a => a.id === FAMILY.stories.find(s => s.id === b.closest('.hl').dataset.id).artifact).title")
      doc.click(); check(pg.is_visible("#viewer") and pg.inner_text("#viewer h2") == art, "the document button opens the wrong document"); pg.keyboard.press("Escape"); check(not pg.is_visible("#viewer") and pg.is_visible("#view-highlights"), "closing the document does not come back")
    pg.locator(".hl a:has-text('Show on the timeline')").first.click(); pg.wait_for_timeout(300)
    check(pg.is_visible("#view-timeline") and pg.locator(f"#view-timeline li.lit[data-id='{want[0]}']").evaluate(inview), "the timeline link does not show the story")
    pg.go_back(); pg.wait_for_timeout(300); check(pg.is_visible("#view-highlights"), "the back button does not return to the highlights")
    for n in range(0, len(want), 4): cards.nth(n).scroll_into_view_if_needed(); pg.wait_for_timeout(150)   # load the pictures
    bad = pg.evaluate("[...document.querySelectorAll('.hl img')].filter(i => i.complete && !i.naturalWidth).length"); check(not bad, f"{bad} pictures do not load")

def find(pg, name, pid, opened=False):
    """Look someone up in the search. By id, because two people in a family often have the same name."""
    if not opened: pg.click("#searchBtn")
    pg.fill("#search input", name); pg.locator(f"#search .rows button[data-id='{pid}']").click()

def run(br, tag, dark, tiles=True, **kw):
    c = context(br, tiles, color_scheme="dark" if dark else "light", **kw); pg = c.new_page(); pg.set_default_timeout(8000)
    pg.on("pageerror", lambda e: problems.append(f"{tag}: page error {e}"))
    pg.on("console", lambda m: problems.append(f"{tag}: console {m.text}") if m.type == "error" and not remote(m) else None)
    pg.on("requestfailed", lambda q: problems.append(f"{tag}: failed to load {q.url[-90:]}") if q.url.startswith("file:") else None)
    pg.goto(URL, wait_until="domcontentloaded"); pg.wait_for_timeout(900)
    def shot(name):
        pg.wait_for_timeout(500); pg.screenshot(path=f"{OUT}/{tag}-{name}.png")
        problems.extend(f"{tag} {name}: {x}" for x in pg.evaluate(AUDIT))
    def person(pid):
        find(pg, pg.evaluate("i => FAMILY.people.find(p => p.id === i).name", pid), pid)
    for v in VIEWS:
        if v == "highlights" and not pg.evaluate("FAMILY.stories.some(s => s.feature)"): continue
        pg.click(f"#tabs a[data-view={v}]"); assert pg.is_visible(f"#view-{v}"); shot(v)
    if pg.locator(".hlpill").count(): highlights(pg, tag, shot)
    # living people: a name and "Living", nothing else
    living = pg.evaluate("FAMILY.people.filter(p => p.living).map(p => ({id: p.id, name: p.name}))")
    pg.click("#tabs a[data-view=timeline]"); pg.click("#view-timeline .seg button >> nth=2"); shot("life")
    rows, dead = pg.locator("#view-timeline .rows b").all_inner_texts(), pg.evaluate("FAMILY.people.filter(p => !p.living).map(p => p.name)")
    for p in living:
        if p["name"] not in dead and any(p["name"] == r.strip() for r in rows): problems.append(f"{tag}: {p['name']} is living but listed in life events")
        person(p["id"]); t = pg.inner_text("#panel .pbody")
        if "Living" not in t or pg.locator("#panel .facts").count(): problems.append(f"{tag}: panel of {p['name']} is not name only")
        pg.keyboard.press("Escape")
    d = pg.evaluate("""() => { const F = FAMILY, dead = F.people.filter(p => !p.living), kids = {}, up = {}; F.people.forEach(p => [p.father, p.mother].forEach(x => { if (x) (kids[x] = kids[x] || []).push(p.id); }));
      const line = [F.root]; for (const i of line) { const p = F.people.find(x => x.id === i); [p.father, p.mother].forEach(x => { if (x && !line.includes(x)) line.push(x); }); }
      const sibs = dead.map(p => [p.id, new Set([...(kids[p.father] || []), ...(kids[p.mother] || [])]).size - 1]).filter(x => x[1] > 0).sort((a, b) => b[1] - a[1]);
      const arts = i => F.artifacts.filter(a => a.people.includes(i)).length, rich = dead.map(p => p.id).sort((a, b) => arts(b) - arts(a));
      const parent = [...dead, ...F.people.filter(p => p.living)].map(p => p.id).filter(i => kids[i]), first = line.filter(i => parent.includes(i));
      return { sib: (sibs[0] || [null])[0], shown: [...new Set([...rich.slice(0, 2), ...rich.slice(-1), (sibs[0] || [])[0]])].filter(Boolean), oldest: first[first.length - 1] || null,
        parent: parent[0] || null, other: line.slice(1).reverse().find(i => { const p = F.people.find(x => x.id === i); return p.father || p.mother; }) || null, grown: line.length > 1, names: Object.fromEntries(F.people.map(p => [p.id, p.name])) }; }""")
    pg.click("#tabs a[data-view=tree]")
    for pid in d["shown"]:
        person(pid); shot("panel-" + pid)
        s = pg.locator("#panel h3", has_text="Brothers and sisters")
        if pid == d["sib"] and not s.count(): problems.append(f"{tag}: no brothers and sisters on the panel of {pid}")
        if s.count(): s.scroll_into_view_if_needed(); shot("siblings-" + pid)
        pg.keyboard.press("Escape")
    # panel to family chart and back
    if d["sib"]:
        person(d["sib"]); pg.click("#panel button:has-text('View family')"); assert pg.is_visible("#view-family"); shot("family-from-panel")
        pg.click("#view-family .unit button >> nth=0"); assert pg.is_visible("#panel"); shot("family-panel"); pg.keyboard.press("Escape")
    if d["oldest"]:
        pg.click("#tabs a[data-view=family]")
        for n, o in enumerate(pg.locator("#view-family .pick option").evaluate_all("o => o.map(x => x.value).filter(v => v !== '?')")):
            if pg.locator(f"#view-family .pick option[value='{o}']").count(): pg.select_option("#view-family .pick select", o); shot(f"family-start{n}")
        person(d["oldest"]); pg.click("#panel button:has-text('Show descendants')"); shot("family-deep")
        pg.click("#view-family [aria-label='Fit the whole chart']"); pg.wait_for_timeout(500); n = pg.locator("#view-family .unit").count()
        if pg.locator("#view-family .more[aria-expanded=false]").count():
            at = pg.evaluate("""() => { for (const b of document.querySelectorAll('#view-family .more[aria-expanded=false]')) { const r = b.getBoundingClientRect(), x = r.x + r.width / 2, y = r.y + r.height / 2;
              if (b.contains(document.elementFromPoint(x, y))) return [x, y]; } return null; }""")           # one that no other control lies on top of
            if at: (pg.touchscreen.tap if kw.get("has_touch") else pg.mouse.click)(*at)
            else: pg.locator("#view-family .more[aria-expanded=false]").first.evaluate("b => b.click()")
            shot("family-deep-open"); assert pg.locator("#view-family .unit").count() > n
            closed, everything = pg.locator("#view-family .more[aria-expanded=false]"), pg.locator("#view-family .treebar .btn")
            if everything.is_visible(): everything.click(); pg.wait_for_timeout(300)                         # "Open all" is there only while a branch is still closed
            elif closed.count(): problems.append(f"{tag}: branches are closed, but there is no Open all")
            if closed.count(): problems.append(f"{tag}: Open all leaves a branch closed")
            shot("family-deep-all"); pg.click("#view-family [aria-label='Fit the whole chart']"); shot("family-deep-fit")
        was = pg.evaluate("document.querySelector('.kinbox').style.transform")          # drag to pan
        pg.mouse.move(150, 300); pg.mouse.down(); pg.mouse.move(90, 380, steps=5); pg.mouse.up(); assert pg.evaluate("document.querySelector('.kinbox').style.transform") != was
        pg.select_option("#view-family .pick select", "?"); pg.fill("#search input", d["names"][d["parent"]]); shot("family-choose"); find(pg, d["names"][d["parent"]], d["parent"], True); shot("family-chosen")
    # fan chart
    pg.click("#tabs a[data-view=tree]"); shot("tree-home")
    if d["grown"]:
        pg.click("#view-tree .treebar .seg button:has-text('All')"); shot("tree-home-all")
        for _ in range(3): pg.click("#view-tree [aria-label='Zoom in']"); pg.wait_for_timeout(300)
        shot("tree-marks"); toggle = pg.locator("#view-tree .zoomer .toggle")
        for _ in range(8):                                  # in a large tree the marks, and the button for them, come only further in
            if not pg.locator("#view-tree .sib").count() or toggle.is_visible(): break
            pg.click("#view-tree [aria-label='Zoom in']"); pg.wait_for_timeout(300)
        if pg.locator("#view-tree .sib").count(): toggle.click(); assert not pg.locator("#view-tree .sib").count(); toggle.click()
        if d["other"]:
            pg.click("#view-tree .change"); find(pg, d["names"][d["other"]], d["other"], True); shot("tree-other")
            pg.click("#view-tree .whose .backhome")
    elif not pg.is_visible("#view-tree .noanc") or pg.is_visible("#view-tree .fan>svg"): problems.append(f"{tag}: a tree with nobody but the centre has no friendly line")
    # document viewer
    pg.click("#tabs a[data-view=artifacts]")
    if pg.locator(".card").count(): pg.click(".card >> nth=0"); shot("viewer"); pg.keyboard.press("Escape")
    # places: pins, the background, the choice of region, a place panel
    pg.click("#tabs a[data-view=places]"); pg.wait_for_timeout(700)
    if pg.locator("#view-places .map").count():
        INSIDE = "[...document.querySelectorAll('.pin')].filter(p => p.style.display !== 'none').every(p => { const r = p.getBoundingClientRect(), m = document.querySelector('.map').getBoundingClientRect(); return r.right > m.left && r.left < m.right && r.bottom > m.top && r.top < m.bottom; })"
        COUNT = "[...document.querySelectorAll('.pin i')].reduce((n, e) => n + +e.textContent, 0)"
        total = pg.evaluate(COUNT)
        if not pg.locator(".pin").count() or not pg.evaluate(INSIDE): problems.append(f"{tag}: the pins are not all on the map")
        if not pg.locator(".grid text").count(): problems.append(f"{tag}: no lines of latitude and longitude")
        if pg.evaluate("!!FAMILY.config.tiles"):
            good = pg.evaluate("[...document.querySelectorAll('.tiles img')].filter(i => i.naturalWidth && i.style.visibility !== 'hidden').length")
            if (good > 0) != tiles: problems.append(f"{tag}: {good} map tiles drawn")
            if not c.asked or any("{" in u for u in c.asked): problems.append(f"{tag}: wrong tile addresses {c.asked[:2]}")
            if pg.evaluate("FAMILY.config.tiles_credit") not in pg.inner_text("#view-places .attr"): problems.append(f"{tag}: the map has no credit line")
        opts = pg.locator("#view-places select option")
        if opts.count():
            pg.select_option("#view-places select", index=1); pg.wait_for_timeout(700); shot("places-region")
            pg.select_option("#view-places select", index=0); pg.wait_for_timeout(700)
        if tiles and pg.evaluate("!!FAMILY.config.tiles"):      # under each single pin lies the tile that the usual formula gives for its place
            for pl in pg.evaluate("[...document.querySelectorAll('.pin:not(.cl)')].filter(b => b.style.display !== 'none').map(b => FAMILY.places.find(p => b.ariaLabel.replace(/, \\d+ entr(y|ies)$/, '') === p.name)).filter(Boolean)"):
                got = pg.evaluate("""n => { const b = [...document.querySelectorAll('.pin')].find(x => x.ariaLabel.replace(/, \\d+ entr(y|ies)$/, '') === n).getBoundingClientRect(), x = b.x + b.width / 2, y = b.y + b.height / 2;
                  return [...document.querySelectorAll('.tiles img')].filter(i => { const r = i.getBoundingClientRect(); return x >= r.left && x < r.right && y >= r.top && y < r.bottom; }).map(i => i.src); }""", pl["name"])
                url, fx, fy = pg.evaluate("FAMILY.config.tiles"), (pl["lon"] + 180) / 360, (1 - math.asinh(math.tan(math.radians(pl["lat"]))) / math.pi) / 2
                near = lambda v, z: {int(v * 2 ** z - .01), int(v * 2 ** z + .01)}       # a place on the edge of two tiles, such as Greenwich, may stand on either
                right = {url.replace("{z}", str(z)).replace("{x}", str(x)).replace("{y}", str(y)) for z in range(20) for x in near(fx, z) for y in near(fy, z)}
                for u in got:
                    if u not in right: problems.append(f"{tag}: {pl['name']} is not on its own map tile but on {u}")
                if not got: problems.append(f"{tag}: no map tile under {pl['name']}")
        if pg.evaluate(COUNT) != total: problems.append(f"{tag}: pins are lost after changing the region")
        for _ in range(12):                                 # a group opens, a single place shows its panel
            if pg.locator(".pin:not(.cl):visible").count(): break
            pg.locator(".pin.cl:visible").first.click(); pg.wait_for_timeout(700)
            if pg.is_visible("#panel"): break
        else: problems.append(f"{tag}: a group of pins never opens")
        if not pg.is_visible("#panel"): pg.locator(".pin:not(.cl):visible").last.evaluate("e => e.click()")
        pg.wait_for_timeout(300)
        if not pg.is_visible("#panel"): problems.append(f"{tag}: a pin does not open its place")
        shot("place"); pg.keyboard.press("Escape"); pg.click(".mapbar .btn"); shot("all-places")
        pg.locator("#panel .rows button").first.click(); pg.wait_for_timeout(200); pg.keyboard.press("Escape")
    # a link that rests on the family's word is said to do so, and drawn as uncertain when it leads to someone who has died
    for x in pg.evaluate("""FAMILY.people.flatMap(p => (p.told || []).map(s => ({ kid: p.id, parent: p[s] || s, dead: !FAMILY.people.find(q => q.id === (p[s] || s)).living })))""")[:6]:
        person(x["kid"]); t = pg.inner_text("#panel .pbody")
        if "on the family's word" not in t or ("shown as uncertain" in t) != any(y["dead"] for y in pg.evaluate("""i => { const p = FAMILY.people.find(q => q.id === i); return p.told.map(s => ({ dead: !FAMILY.people.find(q => q.id === (p[s] || s)).living })); }""", x["kid"])):
            problems.append(f"{tag}: the panel of {x['kid']} does not say that a link rests on the family's word")
        shot("family-word"); pg.keyboard.press("Escape")
    # someone told by the family says so, another name is on the panel and finds the person, and the panel shows a parent beyond the two on the chart
    for x in pg.evaluate("FAMILY.people.filter(p => p.status === 'told').map(p => p.id)")[:3]:
        person(x); t = pg.inner_text("#panel .pbody"); pg.keyboard.press("Escape")
        if "Told by the family" not in t or "Confirmed" in t: problems.append(f"{tag}: the panel of {x} does not say that it is told by the family")
    for x in pg.evaluate("FAMILY.people.filter(p => (p.other_names || []).length).map(p => ({ id: p.id, n: p.other_names[0].name }))")[:3]:
        find(pg, x["n"], x["id"]); t = pg.inner_text("#panel .pbody"); pg.keyboard.press("Escape")
        if x["n"] not in t: problems.append(f"{tag}: the panel of {x['id']} does not show the other name {x['n']}")
    for x in pg.evaluate("FAMILY.people.filter(p => (p.other_parents || []).length).map(p => ({ id: p.id, n: FAMILY.people.find(q => q.id === p.other_parents[0].id).name }))")[:3]:
        person(x["id"]); t = pg.inner_text("#panel .pbody"); shot("other-parents"); pg.keyboard.press("Escape")
        if x["n"] not in t: problems.append(f"{tag}: the panel of {x['id']} does not show the other parent {x['n']}")
    pg.click("#tabs a[data-view=tree]")
    if pg.evaluate("(r => ['father', 'mother'].some(a => { const p = FAMILY.people.find(q => q.id === r[a]); return p && ((r.told || []).includes(a) && !p.living || (p.told || []).some(s => p[s] && !FAMILY.people.find(q => q.id === p[s]).living)); }))(FAMILY.people.find(p => p.id === FAMILY.root))") \
            and not pg.locator("#view-tree .dash").count(): problems.append(f"{tag}: a link on the family's word is not drawn as uncertain")
    c.close()

GUIDE = "https://example.org/guide"          # "Add your side" is tested with this address, whether or not the tree has one of its own yet
FIELDS = ["form-name", "bot-field", "about", "message", "your-name", "relationship", "contact", "credit", "page", "photo1", "photo2", "photo3"]

def sharing(br, base, tag, dark, **kw):
    """The "Share what you know" form, served over http so that its POST can be caught."""
    def check(ok, what):
        if not ok: problems.append(f"{tag} share: {what}")
    c = context(br, config={"share_form": "netlify", "guide": GUIDE}, color_scheme="dark" if dark else "light", **kw); pg = c.new_page(); pg.set_default_timeout(8000)
    pg.on("pageerror", lambda e: problems.append(f"{tag} share: page error {e}"))
    posts, answer = [], [200]
    def handle(route):
        q = route.request
        if q.method != "POST": return route.continue_()
        posts.append((q.headers.get("content-type", ""), q.post_data_buffer or b"")); route.fulfill(status=answer[0], body="ok")
    pg.route(base + "/", handle)
    def shot(name):
        pg.wait_for_timeout(300); pg.screenshot(path=f"{OUT}/{tag}-share-{name}.png")
        problems.extend(f"{tag} share {name}: {x}" for x in pg.evaluate(AUDIT))
        check(pg.evaluate("(() => { const b = document.querySelector('#share .shbody'), r = document.querySelector('.shbox').getBoundingClientRect(); return b.scrollWidth <= b.clientWidth + 1 && r.left >= 0 && r.right <= innerWidth; })()"), f"{name}: does not fit the width")
    def sent(): return urllib.parse.parse_qs(posts[-1][1].decode(), keep_blank_values=True)
    pg.goto(base + "/index.html", wait_until="domcontentloaded"); pg.wait_for_timeout(900)
    names = pg.evaluate("""[...document.querySelectorAll('form[name=family-contribution][data-netlify=true][netlify-honeypot=bot-field][hidden] [name]')].map(e => e.name)""")
    check(NATIVE != "netlify" or sorted(names) == sorted(FIELDS), f"the hidden form has the wrong fields: {names}")
    check(pg.locator("[required]").count() == 0, "a field is marked required")
    # from a person
    who, wid = pg.evaluate("(p => [p.name, p.id])(FAMILY.people.find(p => !p.living) || FAMILY.people[0])"); find(pg, who, wid)
    pg.click("#panel .know >> nth=0"); about = pg.input_value("#share-about")
    check(pg.is_visible("#share") and about.startswith(who), f"the person panel does not fill in about: {about!r}"); shot("person")
    pg.keyboard.press("Escape"); check(not pg.is_visible("#share") and pg.is_visible("#panel"), "Escape does not close only the dialog")
    check(pg.evaluate("document.activeElement.classList.contains('know')"), "focus does not return to the button"); pg.keyboard.press("Escape")
    # from a document
    pg.click("#tabs a[data-view=artifacts]")
    if pg.locator(".card").count():
        pg.click(".card >> nth=0"); doc = pg.inner_text("#viewer h2")
        pg.click("#viewer .textbtn"); check(pg.input_value("#share-about") == doc, "the document link does not fill in about"); shot("document")
        pg.keyboard.press("Escape"); check(pg.is_visible("#viewer"), "closing the dialog also closed the document"); pg.keyboard.press("Escape")
    # from Highlights and Summary
    if pg.locator("#tabs a[data-view=highlights]").count(): pg.click("#tabs a[data-view=highlights]"); pg.click("#view-highlights .headbtns button:has-text('Share what you know')"); check(pg.is_visible("#share"), "the Highlights button does not open it"); pg.keyboard.press("Escape")
    pg.click("#tabs a[data-view=summary]"); pg.click("#view-summary .sharebtn"); check(pg.is_visible("#share"), "the Summary button does not open it")
    pg.fill("#share-about", ""); shot("empty")
    pg.click("#share button[type=submit]"); pg.wait_for_timeout(300)
    check("few words or a photo" in pg.inner_text("#share") and not posts, "Send with nothing does not show the gentle line, or sends"); shot("nothing")
    # a failure keeps the words
    answer[0] = 404; pg.fill("#share-about", "Grandma"); pg.fill("#share-message", "She kept bees."); pg.click("#share button[type=submit]")
    pg.wait_for_selector("#share .failed:visible")
    check("This could not be sent just now" in pg.inner_text("#share") and pg.input_value("#share-message") == "She kept bees.", "a failed send loses the words or shows no retry line"); shot("failed")
    pg.reload(wait_until="domcontentloaded"); pg.wait_for_timeout(700); pg.evaluate("location.hash = 'share'"); pg.wait_for_timeout(200)
    check(pg.is_visible("#share") and pg.input_value("#share-message") == "She kept bees.", "the draft is not restored after a reload")
    # success, words only
    answer[0] = 200; posts.clear(); pg.click("#share button[type=submit]"); pg.wait_for_selector("#share .thanks:visible")
    check(len(posts) == 1 and posts[0][0].startswith("application/x-www-form-urlencoded"), "not exactly one urlencoded POST")
    if posts:
        d = sent()
        check(d.get("form-name") == ["family-contribution"] and d.get("message") == ["She kept bees."] and d.get("about") == ["Grandma"] and d.get("bot-field") == [""] and "credit" not in d and d.get("page") == ["#summary"], f"wrong body: {d}")
    check("Thank you. " + pg.evaluate("FAMILY.config.owner") + " will see this" in pg.inner_text("#share"), "no thank-you"); shot("thanks")
    pg.click("#share button:has-text('Share something else')"); check(pg.input_value("#share-message") == "", "the draft is not cleared")
    # photos: a large one is made smaller, an oversized file is left out, and one can be removed
    big = base64.b64decode(pg.evaluate("(() => { const c = document.createElement('canvas'); c.width = 3000; c.height = 1500; c.getContext('2d').fillRect(0, 0, 100, 100); return c.toDataURL('image/png').split(',')[1]; })()"))
    pick = "#share input[type=file]"
    pg.set_input_files(pick, [{"name": "a very long name for a photograph from the back of the old family album.png", "mimeType": "image/png", "buffer": big},
                              {"name": "huge.pdf", "mimeType": "application/pdf", "buffer": b"%PDF" + bytes(7 * 1024 * 1024 + 10)},
                              {"name": "letter.pdf", "mimeType": "application/pdf", "buffer": b"%PDF-1.4 test"}])
    pg.wait_for_function("document.querySelectorAll('#share .files li').length === 2")
    check("huge.pdf is too big" in pg.inner_text("#share"), "no kind word about the big file"); pg.locator("#share .files").scroll_into_view_if_needed(); shot("photos")
    check(pg.locator("#share .fname").first.evaluate("e => e.clientWidth") > 150, "the long file name is squeezed")
    pg.click("#share [aria-label='Remove letter.pdf']"); check(pg.locator("#share .files li").count() == 1, "remove does not work")
    pg.check("#share input[name=credit]"); posts.clear(); pg.click("#share button[type=submit]"); pg.wait_for_selector("#share .thanks:visible")
    if len(posts) == 1:
        kind, raw = posts[0]
        check(kind.startswith("multipart/form-data") and b'name="photo1"; filename=' in raw and b'.jpg"' in raw and b'name="photo2"' not in raw and b'name="credit"\r\n\r\nyes' in raw, f"wrong multipart body: {kind}")
        i = raw.find(b"\xff\xc0"); check(i > 0 and int.from_bytes(raw[i + 7:i + 9], "big") == 2000, "the photo was not made 2000 pixels wide")
    else: check(False, f"{len(posts)} POSTs with a photo")
    pg.click("#share .thanks button:has-text('Close')"); check(not pg.is_visible("#share"), "Close does not close")
    # the direct link
    pg.goto("about:blank"); pg.goto(base + "/index.html#share", wait_until="domcontentloaded"); pg.wait_for_timeout(700)
    check(pg.is_visible("#share") and pg.is_visible("#view-summary"), "#share does not open over the current view"); shot("link")
    pg.keyboard.press("Escape"); check(pg.evaluate("location.hash") == "#summary", "closing does not leave #share")
    c.close()

# the centre person ("whose tree?") and "Add your side of the family"
STEP3 = "Your assistant sends its findings in to be checked and added. If it tells you it cannot, it will give you a file, and you can send that with Share what you know."
FIND = r"""() => { const F = FAMILY, P = new Map(F.people.map(p => [p.id, p])), up = i => { const p = P.get(i); return [p.father, p.mother].filter(x => P.has(x)); };
  const root = F.root, line = new Set([root]); for (const i of line) up(i).forEach(x => line.add(x));
  const at = n => { let l = [root]; while (n--) l = l.flatMap(up); return l.find(i => up(i).length); }, great = at(3) || at(2) || at(1);      // the furthest back who has parents too
  const dead = F.people.filter(p => !p.living), yr = d => (String(d || '').match(/\b1\d{3}\b|\b20\d{2}\b/) || [])[0];
  return { root, great, parent: up(root)[0], title: F.config.title, owner: F.config.owner, called: F.config.centre_called || P.get(root).name.split(" ")[0], full: P.get(root).name,
    orphan: (dead.find(p => !up(p.id).length && line.has(p.id)) || {}).id,
    years: ['both', 'born', 'died', 'none'].map(kind => { const p = dead.find(p => kind === (yr(p.born.date) && yr(p.died.date) ? 'both' : yr(p.born.date) ? 'born' : yr(p.died.date) ? 'died' : 'none'));
      if (!p) return null; const b = yr(p.born.date), d = yr(p.died.date);
      return { id: p.id, name: p.name, span: b && d ? ` (${b} to ${d})` : b ? ` (born ${b})` : d ? ` (died ${d})` : '' }; }).filter(Boolean),
    people: Object.fromEntries(F.people.map(p => [p.id, p.name])) }; }"""
SELECTED = "e => e.selectionStart === 0 && e.selectionEnd === e.value.length && document.activeElement === e"

def centre(br, base, tag, dark, **kw):
    def check(ok, what):
        if not ok: problems.append(f"{tag} centre: {what}")
    c = context(br, config={"guide": GUIDE}, color_scheme="dark" if dark else "light", **kw); pg = c.new_page(); pg.set_default_timeout(8000)
    pg.on("pageerror", lambda e: problems.append(f"{tag} centre: page error {e}"))
    c.grant_permissions(["clipboard-read", "clipboard-write"], origin=base)
    def shot(name):
        pg.wait_for_timeout(500); pg.screenshot(path=f"{OUT}/{tag}-{name}.png")
        problems.extend(f"{tag} {name}: {x}" for x in pg.evaluate(AUDIT))
    def go(query="", h="tree"):
        pg.goto("about:blank"); pg.goto(f"{base}/index.html{query}#{h}", wait_until="domcontentloaded"); pg.wait_for_timeout(900)
    def centred(): return pg.locator("#view-tree .fan path.rootc").get_attribute("aria-label").split(",")[0]
    def whose(): return pg.inner_text("#view-tree .whoname")
    def me(): return urllib.parse.parse_qs(urllib.parse.urlsplit(pg.url).query).get("me", [None])[0]
    def rel(): return pg.inner_text("#panel .rel") if pg.locator("#panel .rel").count() else ""
    def person(pid):
        find(pg, d["people"][pid], pid)
    def close(): pg.keyboard.press("Escape")
    go(); d = pg.evaluate(FIND); root, great = d["root"], d["great"]; name = d["people"]
    called = d["called"]; ASK = f"Read {GUIDE} and follow it to help me add my side of the family to " + (d["title"] if "tree" in d["title"].lower() else d["title"] + ", our family tree") + "."
    home = whose(); check(home.startswith("Tree of " + called) and not pg.locator(".backhome").count() and me() is None, f"the default tree is wrong: {home!r}")
    shot("tree-default")
    if great:                                             # the tree has somebody besides the centre with parents of their own
        # a link to a great-grandparent
        go(f"?me={great}"); check(centred() == name[great] and whose() == "Tree of " + name[great], f"?me= does not re-centre: {whose()!r}")
        check(f"Back to {called}'s tree" in pg.inner_text("#view-tree .whose"), "no way back"); shot("tree-centred")
        check(pg.evaluate("(() => { const a = document.querySelector('.whose').getBoundingClientRect(), b = document.querySelector('#view-tree .fan').getBoundingClientRect(); return a.bottom <= b.top + .5; })()"), "the control covers the chart")
        for v in ("family", "summary", "places", "timeline", "tree"):
            pg.click(f"#tabs a[data-view={v}]"); check(me() == great and pg.evaluate("location.hash") == "#" + v, f"?me= is lost on {v}: {pg.url}")
            if v == "family": shot("family-centred")
        pg.go_back(); pg.wait_for_timeout(200); check(me() == great, "?me= is lost on going back")
        go(); check(whose() == "Tree of " + name[great] and me() == great, "the choice is not remembered")
        go(f"?me={d['parent']}"); check(centred() == name[d["parent"]], "the address does not win over the remembered person")
        go(f"?me={great}")
        # wording is relative to the centre, and nothing is claimed for people with no link
        person(root); words = rel(); check(words.endswith(("son", "daughter", "child")) and (name[great].split()[0] == called or not words.startswith(called + "'s")), f"the home person seen from an ancestor reads {words!r}"); close()
        person(great); check(rel() == "The starting point of this tree" and not pg.locator("#panel .seetree").count(), "the centre's own panel offers its own tree"); close()
        pg.click("#tabs a[data-view=summary]")                 # the line with the count comes with the written summary
        if pg.locator("#view-summary .stamp").count(): check("in the tree of " + name[great] in pg.inner_text("#view-summary .stamp"), "the generation count still counts from the root")
        pg.click("#tabs a[data-view=tree]")
        # back, by keyboard
        pg.focus("#view-tree .whose .backhome"); pg.keyboard.press("Enter"); pg.wait_for_timeout(500)
        check(centred() == name[root] and whose() == home and me() == root, "Back to does not restore the default")
        person(great); check(rel().startswith(called + "'s "), f"default wording changed: {rel()!r}")
        check(pg.inner_text("#panel .seetree").startswith("See "), "no button to see their tree"); pg.locator("#panel .seetree").scroll_into_view_if_needed(); shot("panel-seetree"); close()
        pg.click("#tabs a[data-view=summary]"); person(great); pg.click("#panel .seetree"); pg.wait_for_timeout(500)
        check(pg.is_visible("#view-tree") and centred() == name[great] and me() == great and not pg.is_visible("#panel"), "the panel button does not re-centre")
        if d["orphan"]: person(d["orphan"]); check(not pg.locator("#panel .seetree").count(), "someone without parents has a tree button"); close()
        if d["orphan"]:
            # Change, by keyboard
            pg.focus("#view-tree .change"); pg.keyboard.press("Enter"); check(pg.is_visible("#search"), "Change does not open the search")
            pg.fill("#search input", name[d["orphan"]])
            if pg.locator("#search .rows button").first.get_attribute("data-id") == d["orphan"]: pg.keyboard.press("Enter")
            else: find(pg, name[d["orphan"]], d["orphan"], True)                                              # someone else's name begins the same way
            pg.wait_for_timeout(300)
            check(pg.is_visible("#view-tree .noanc") and not pg.is_visible("#view-tree .fan>svg") and pg.locator("#view-tree .noanc .backhome").count() == 1, "no friendly line for someone with no ancestors"); shot("tree-no-ancestors")
            pg.click("#view-tree .noanc .backhome"); pg.wait_for_timeout(500); check(centred() == name[root] and pg.is_visible("#view-tree .fan>svg") and not pg.is_visible("#view-tree .noanc"), "the chart does not come back")
    # unknown id
    go("?me=nobody-at-all"); check(whose() == home and centred() == name[root], "an unknown id does not fall back")
    # copy the link
    great = great or root; go(f"?me={great}", "summary"); pg.click("#tabs a[data-view=tree]"); pg.wait_for_timeout(300)
    want = f"{base}/index.html?me={great}#tree"
    pg.click("#view-tree .copylink"); pg.wait_for_selector("#view-tree .copied:has-text('Link copied')")
    check(pg.evaluate("navigator.clipboard.readText()") == want, "the copied link is wrong"); shot("tree-link-copied")
    pg.evaluate("Object.defineProperty(navigator, 'clipboard', { value: undefined, configurable: true })")
    pg.click("#view-tree .copylink"); box = pg.locator("#view-tree .linkbox")
    check(box.is_visible() and box.input_value() == want and box.evaluate(SELECTED) and box.bounding_box()["height"] < 60, "no tidy selected link when the clipboard is missing"); shot("tree-link-box")
    # Add your side: every way in
    go(f"?me={root}")
    def panel_is(message, starting, what):
        check(pg.is_visible("#addside") and pg.input_value("#addside .addmsg") == message and pg.locator("#addside .starting").is_visible() == starting, f"{what}: wrong panel: {pg.input_value('#addside .addmsg')!r}")
    def fits(what):
        check(pg.evaluate("(() => { const b = document.querySelector('#addside .shbody'), r = document.querySelector('#addside .shbox').getBoundingClientRect(); return b.scrollWidth <= b.clientWidth + 1 && r.left >= 0 && r.right <= innerWidth; })()"), what + ": does not fit the width")
    pg.click("#view-tree .addlink"); panel_is(ASK, False, "tree link"); fits("add"); shot("add-from-tree")
    steps = pg.locator("#addside .steps li").all_inner_texts()
    check(len(steps) == 3 and steps[2] == STEP3, f"wrong third step: {steps}")
    check(pg.locator("#addside .toshare").evaluate("b => b.classList.contains('textbtn') && !b.classList.contains('btn') && b.previousElementSibling.classList.contains('steps')"), "Share what you know is not a quiet link under the steps")
    close(); check(not pg.is_visible("#addside") and pg.evaluate("document.activeElement.classList.contains('addlink')"), "Escape does not close and return focus")
    pg.click("#tabs a[data-view=summary]"); written = pg.locator("#view-summary .addbtn").count() > 0      # the button comes with the written summary
    if not written: pg.evaluate("location.hash = 'add'"); pg.wait_for_timeout(200)
    else: pg.click("#view-summary .addbtn")
    panel_is(ASK, False, "summary button"); shot("add-from-summary")
    pg.click("#addside .copymsg"); pg.wait_for_selector("#addside .note:has-text('Message copied')"); check(pg.evaluate("navigator.clipboard.readText()") == ASK, "the copied message is wrong")
    pg.click("#addside .toshare"); check(pg.is_visible("#share") and not pg.is_visible("#addside"), "the share link does not open the share dialog")
    pg.locator("#share .ownside button").scroll_into_view_if_needed(); shot("share-with-own-side")
    pg.click("#share .ownside button"); panel_is(ASK, False, "share link"); check(not pg.is_visible("#share"), "the share dialog stays open")
    pg.click("#addside [aria-label=Close]"); check(not pg.is_visible("#addside") and not pg.evaluate("document.querySelector('#app').inert"), "closing leaves the page locked")
    for n, p in enumerate(d["years"]):
        person(p["id"]); pg.click("#panel .addown")
        full = f"{ASK} I am descended from {p['name']}{p['span']}, tree id {p['id']}."
        panel_is(full, True, "person " + p["id"]); check(pg.locator("#addside .addmsg").evaluate("e => e.scrollHeight <= e.clientHeight + 1"), "the message is cut off"); check(pg.inner_text("#addside .starting span") == "Starting from " + p["name"], "no Starting from line"); fits("add with a person")
        pg.click("#addside .copymsg"); pg.wait_for_selector("#addside .note:has-text('Message copied')"); check(pg.evaluate("navigator.clipboard.readText()") == full, "the copied message with a person is wrong")
        if not n:
            shot("add-from-person")
            pg.click("#addside .starting button"); panel_is(ASK, False, "cleared")
        close(); check(pg.is_visible("#panel"), "closing the add panel also closed the person"); close()
    for pid in pg.evaluate("FAMILY.people.filter(p => p.living).map(p => p.id)"):
        person(pid); check(not pg.locator("#panel .addown").count(), f"{pid} is living but can be a starting point"); close()
    pg.evaluate("Object.defineProperty(navigator, 'clipboard', { value: undefined, configurable: true })")
    pg.click("#tabs a[data-view=tree]"); pg.click("#view-tree .addlink"); pg.click("#addside .copymsg"); pg.wait_for_timeout(200)
    check(pg.locator("#addside .addmsg").evaluate(SELECTED), "the message is not selected when the clipboard is missing"); shot("add-no-clipboard")
    # the direct link
    go("", "add"); panel_is(ASK, False, "#add"); fits("#add"); shot("add-link")
    close(); check(pg.evaluate("location.hash") != "#add", "closing does not leave #add")
    pg.evaluate("location.hash = 'add'"); pg.wait_for_timeout(200); check(pg.is_visible("#addside"), "#add does not open from inside the app")
    c.close()

with sync_playwright() as p:
    br = p.chromium.launch(**chrome())
    phone = dict(viewport=dict(width=390, height=844), device_scale_factor=2, has_touch=True, is_mobile=True)
    desk = dict(viewport=dict(width=1280, height=900))
    for tag, dark, kw in (("phone", 0, phone), ("desk", 0, desk), ("phone-dark", 1, phone), ("desk-dark", 1, desk)):
        run(br, tag, dark, tiles=tag != "desk-dark", **kw)       # one of the four with no map tiles, as without a network
    # the narrowest phone in common use: every tab fits
    small = dict(viewport=dict(width=360, height=740), device_scale_factor=2, has_touch=True, is_mobile=True)
    c = context(br, **small); pg = c.new_page(); pg.set_default_timeout(8000); pg.goto(URL, wait_until="domcontentloaded"); pg.wait_for_timeout(900)
    if pg.locator(".hlpill").count():
        if pg.locator("#tabs a").count() != 7: problems.append("small: there are not seven tabs")
        for v in ("tree", "highlights"):
            pg.click(f"#tabs a[data-view={v}]"); pg.wait_for_timeout(500); pg.screenshot(path=f"{OUT}/small-{v}.png")
            problems.extend(f"small {v}: {x}" for x in pg.evaluate(TABS) + pg.evaluate(AUDIT) + (pg.evaluate(PILL) if v == "tree" else []))
    c.close()
    # the site as it is set up: the title, and "Add your side" only when there is a guide to send relatives to
    c = context(br, **small); pg = c.new_page(); pg.set_default_timeout(8000); pg.goto(URL + "#tree", wait_until="domcontentloaded"); pg.wait_for_timeout(700)
    cfg = pg.evaluate("FAMILY.config"); NATIVE = cfg["share_form"]
    if pg.title() != cfg["title"] or pg.inner_text(".brand").strip() != cfg["title"]: problems.append("the title is not the one in family.config.json")
    if (pg.locator(".addlink").count() > 0) != bool(cfg["guide"]): problems.append("Add your side shows without a guide address, or is missing with one")
    if (pg.locator(".demo").count() > 0) != cfg["demo"]: problems.append("the note on the invented family is wrong")
    c.close()
    # the form for a host without Netlify: the words are copied, nothing is sent
    c = context(br, config={"share_form": "copy"}, **small); pg = c.new_page(); pg.set_default_timeout(8000); pg.on("pageerror", lambda e: problems.append(f"copy form: page error {e}"))
    pg.goto(URL + "#share", wait_until="domcontentloaded"); pg.wait_for_timeout(700); pg.fill("#share-message", "She kept bees."); pg.click("#share button[type=submit]"); pg.wait_for_timeout(400)
    if pg.locator("#share input[type=file]").count() or "Copied" not in pg.inner_text("#share") and "She kept bees." not in pg.locator("#share textarea[readonly]").input_value(): problems.append("copy form: the words are not copied")
    pg.screenshot(path=f"{OUT}/small-copy-form.png"); c.close()
    # no featured stories: no tab, no line on the tree, and the address falls back to the tree
    c = context(br, **small); pg = c.new_page(); pg.set_default_timeout(8000); pg.on("pageerror", lambda e: problems.append(f"no highlights: page error {e}"))
    pg.add_init_script("let f; Object.defineProperty(window, 'FAMILY', { get: () => f, set(v) { v.stories.forEach(s => { delete s.feature; }); f = v; } })")
    pg.goto(URL + "#highlights", wait_until="domcontentloaded"); pg.wait_for_timeout(700)
    if pg.locator("#tabs a[data-view=highlights], .hlpill").count() or not pg.is_visible("#view-tree"): problems.append("no highlights: the tab or the line is still there")
    c.close()
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=os.path.dirname(PAGE)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    if os.path.basename(PAGE) == "index.html":
        base = f"http://127.0.0.1:{srv.server_port}"
        for tag, dark, kw in (("phone", 0, phone), ("desk", 0, desk), ("phone-dark", 1, phone), ("small", 0, small)):
            sharing(br, base, tag, dark, **kw)
        for tag, dark, kw in (("phone", 0, phone), ("desk", 0, desk), ("phone-dark", 1, phone), ("desk-dark", 1, desk), ("small", 0, small)):
            centre(br, base, tag, dark, **kw)
    # the app inside a sandboxed frame, where localStorage throws
    pg = br.new_page(viewport=dict(width=390, height=844)); pg.set_default_timeout(8000); pg.on("pageerror", lambda e: problems.append(f"sandbox: page error {e}"))
    pg.set_content(f'<iframe sandbox="allow-scripts" style="position:fixed;inset:0;width:100%;height:100%;border:0" src="http://127.0.0.1:{srv.server_port}/{urllib.parse.quote(os.path.basename(PAGE))}"></iframe>')
    pg.wait_for_timeout(1500); fr = pg.frames[-1]
    fr.click("#tabs a[data-view=family]"); fr.wait_for_selector("#view-family .unit, #view-family .empty")
    pg.wait_for_timeout(400); pg.screenshot(path=f"{OUT}/sandbox.png"); br.close(); srv.shutdown()
problems = list(dict.fromkeys(problems))
print("Checked", URL); print("Problems:", len(problems)); print("\n".join("  " + x for x in problems))
sys.exit(bool(problems))
