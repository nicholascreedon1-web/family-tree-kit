"""Reads family.config.json, the one file that says whose tree this is. docs/data-format.md explains every setting."""
import json, os, re, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILE = B + "/family.config.json"
KNOWN = "title centre centre_called owner site_address repository guide share_form family_starts map demo".split()


def load():
    try:
        with open(FILE, encoding="utf-8") as f:
            c = json.load(f)
    except (OSError, ValueError) as e:
        sys.exit(f"family.config.json cannot be read: {e}")
    bad = [f"'{k}' is missing" for k in ("title", "centre", "owner") if not str(c.get(k) or "").strip()]
    bad += [f"'{k}' is not a setting" for k in c if k not in KNOWN]
    for k in ("site_address", "guide"):
        if c.get(k) and not re.match(r"https?://\S+$", c[k]):
            bad.append(f"'{k}' should start with https:// or be empty")
    if c.get("repository") and not re.fullmatch(r"[\w.-]+/[\w.-]+", c["repository"]):
        bad.append("'repository' should look like owner/name or be empty")
    if c.get("share_form", "netlify") not in ("netlify", "copy"):
        bad.append("'share_form' should be netlify or copy")
    if bad:
        sys.exit("family.config.json: " + "; ".join(bad))
    c["site_address"] = (c.get("site_address") or "").rstrip("/")
    return c


def public(c):
    """The settings the site itself needs. The repository address stays out of it."""
    m = c.get("map") or {}
    return {"title": c["title"], "owner": c["owner"], "centre_called": c.get("centre_called") or "", "guide": c.get("guide") or "",
            "share_form": c.get("share_form") or "netlify", "demo": bool(c.get("demo")), "family_starts": c.get("family_starts") or [],
            "tiles": m.get("tiles") or "", "tiles_credit": m.get("credit") or "", "tiles_credit_url": m.get("credit_url") or "",
            "max_zoom": m.get("max_zoom") or 16}
