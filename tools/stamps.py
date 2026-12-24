"""Remembers what each generated picture was made from, in data/build-stamps.json.

A git clone gives every file a new date, so file dates cannot say whether a picture is up to date. A stamp is a hash of the
source files and of the settings used. A picture whose stamp still matches is left alone, so an unchanged build changes no file,
even on another machine with another version of the picture library."""
import hashlib, json, os
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILE = B + '/data/build-stamps.json'


def _load():
    if not os.path.exists(FILE):
        return {}
    with open(FILE, encoding='utf-8') as f:
        return json.load(f)


S = _load()


def rel(path):
    return os.path.relpath(os.path.realpath(path), os.path.realpath(B)).replace(os.sep, '/')


def stamp(sources, settings):
    h = hashlib.sha256(json.dumps(settings, sort_keys=True).encode())
    for s in sources:
        with open(s, 'rb') as f:
            h.update(hashlib.sha256(f.read()).digest())
    return h.hexdigest()[:20]


def fresh(out, sources, settings):
    return os.path.exists(out) and S.get(rel(out)) == stamp(sources, settings)


def done(out, sources, settings):
    S[rel(out)] = stamp(sources, settings)


def save():
    """Write the stamps, without those of pictures that no longer exist."""
    keep = {k: v for k, v in sorted(S.items()) if os.path.exists(os.path.join(B, k))}
    with open(FILE, 'w', encoding='utf-8') as f:
        json.dump(keep, f, indent=0)
        f.write('\n')
